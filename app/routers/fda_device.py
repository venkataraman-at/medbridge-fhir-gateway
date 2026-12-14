"""
FDA Medical Device Regulatory Bridge.

Cross-references Unique Device Identifiers (UDIs) from HL7 FHIR R4 Device
resources against public FDA GUDID and Device Recall databases with source traceability.
"""

from datetime import datetime, timezone

import aiohttp
from fastapi import APIRouter, HTTPException, Query

from app.config.logging import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/api/fda", tags=["fda-regulatory"])

OPENFDA_UDI_URL = "https://fda.gov"
OPENFDA_RECALL_URL = "https://fda.gov"


async def _fetch_openfda(session: aiohttp.ClientSession, url: str, search_query: str, limit: int = 5) -> dict:
    """Query an openFDA endpoint safely and return structured JSON."""
    params = {"search": search_query, "limit": limit}
    async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=10)) as resp:
        if resp.status == 404:
            return {"results": [], "meta": {"results": {"total": 0}}}
        if resp.status != 200:
            detail = await resp.text()
            logger.warning("openFDA request returned non-200", status=resp.status, url=url)
            raise HTTPException(status_code=502, detail=f"Upstream openFDA error ({resp.status}): {detail[:200]}")
        return await resp.json()


@router.get("/device/{udi}")
async def lookup_device_by_udi(
    udi: str,
    include_recalls: bool = Query(default=True, description="Also check active/historical FDA recalls"),
) -> dict:
    """
    Look up an implanted or clinical medical device by its Unique Device Identifier (UDI).

    Bridges HL7 FHIR R4 `Device.udiCarrier.deviceIdentifier` records to public FDA
    regulatory databases (GUDID & Device Recalls) with full source traceability.
    """
    clean_udi = udi.strip()
    if not clean_udi:
        raise HTTPException(status_code=400, detail="UDI identifier cannot be empty.")

    udi_query = f'identifiers.id:"{clean_udi}"'

    async with aiohttp.ClientSession() as session:
        udi_data = await _fetch_openfda(session, OPENFDA_UDI_URL, udi_query, limit=1)
        udi_results = udi_data.get("results", [])

        device_record = udi_results[0] if udi_results else None
        brand_name = device_record.get("brand_name") if device_record else None
        company_name = device_record.get("company_name") if device_record else None
        product_codes = [
            pc.get("code") for pc in (device_record.get("product_codes") or []) if pc.get("code")
        ] if device_record else []

        recalls = []
        if include_recalls:
            recall_query = (
                f'product_code:"{product_codes[0]}"'
                if product_codes
                else f'product_description:"{clean_udi}"'
            )
            recall_data = await _fetch_openfda(session, OPENFDA_RECALL_URL, recall_query, limit=5)
            for item in recall_data.get("results", []):
                recalls.append(
                    {
                        "recall_number": item.get("recall_number"),
                        "recall_status": item.get("recall_status"),
                        "event_date_initiated": item.get("event_date_initiated"),
                        "recalling_firm": item.get("recalling_firm"),
                        "reason_for_recall": item.get("reason_for_recall"),
                        "product_code": item.get("product_code"),
                    }
                )

    return {
        "queried_udi": clean_udi,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "gudid_match_found": device_record is not None,
        "device_summary": {
            "brand_name": brand_name,
            "manufacturer": company_name,
            "version_or_model": device_record.get("version_or_model_number") if device_record else None,
            "device_description": device_record.get("device_description") if device_record else None,
            "product_codes": product_codes,
            "mri_safety": device_record.get("mri_safety") if device_record else None,
            "is_single_use": device_record.get("is_single_use") if device_record else None,
        }
        if device_record
        else None,
        "regulatory_recalls": {
            "count": len(recalls),
            "records": recalls,
        },
        "source_traceability": {
            "gudid_endpoint": f"{OPENFDA_UDI_URL}?search={udi_query}",
            "recall_endpoint": OPENFDA_RECALL_URL,
            "standard_mapping": "HL7 FHIR R4 Device.udiCarrier -> FDA GUDID / openFDA",
        },
    }
