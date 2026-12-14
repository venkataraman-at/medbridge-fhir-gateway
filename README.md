# MedBridge FHIR Gateway

A unified **HL7 FHIR R4 interoperability gateway** built with FastAPI, supporting **SMART on FHIR OAuth 2.0**, **CMS/ONC 21st Century Cures Act** non-blocking data exchange, **Model Context Protocol (MCP)** tool endpoints, and **public FDA medical device regulatory traceability (GUDID & Recalls)**.

---

## System Architecture & Data Flow

```text
+-----------------------+       SMART on FHIR (OAuth 2.0 / PKCE)       +---------------------------+

|   EHR / Payer FHIR    | <------------------------------------------> |  MedBridge FHIR Gateway   |
|  Sandboxes (R4 APIs)  |     .well-known/smart-configuration          |    (FastAPI + MCP)        |
+-----------------------+                                              +---------------------------+

            |                                                                     |
            |  1. Retrieve FHIR R4 Device Resource                                |  2. Extract UDI
            |     (Device.udiCarrier.deviceIdentifier)                            |     (e.g. 10809160086322)
            v                                                                     v
+-------------------------------------------------------------------+  +---------------------------+

|                 Standardized Clinical & MCP Layer                 |  |    openFDA Regulatory     |
|  * /api/fhir/{platform}/{resource} (Patient, Condition, Device)   |  |   Device Bridge (/api/fda)|
|  * /mcp (Streamable HTTP Agent Tools)                             |  |  * GUDID (/device/udi)    |
|  * Zero Persistent PHI + Encrypted Session Tokens                 |  |  * Recalls (/device/recall)|
+-------------------------------------------------------------------+  +---------------------------+
```

---

## Regulatory & Standards Alignment

* **HL7 FHIR R4 Resource Modeling:** Standardized REST routing and normalization across core clinical resources (`Patient`, `Condition`, `Observation`, `Coverage`, and `Device`) across multi-vendor EHR sandboxes and payer endpoints.
* **CMS / ONC & 21st Century Cures Act Compliance:** Implements `.well-known/smart-configuration` discovery and SMART on FHIR OAuth 2.0 with PKCE (`45 CFR § 170.315(g)(10)`) to enable standardized, non-blocking patient and clinician data access.
* **Public FDA Medical Device Traceability:** Bridges FHIR `Device.udiCarrier` Unique Device Identifiers directly to public **openFDA GUDID** (`/device/udi.json`) and **Device Recall** (`/device/recall.json`) endpoints with timestamped source links.
* **Zero Persistent PHI Architecture:** Streams clinical payloads in real time with encrypted, session-scoped OAuth tokens and structured non-PHI operational audit logging.

---

## Key Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Web dashboard with interoperability overview and MCP configuration |
| `GET` | `/docs` | Interactive OpenAPI / Swagger UI documentation |
| `GET` | `/platforms` | Registry of configured EHR sandboxes and payer FHIR endpoints |
| `GET` | `/auth/{platform_id}/login` | Initiates SMART on FHIR OAuth 2.0 authorization flow |
| `GET` | `/api/fhir/{platform_id}/{resource_type}` | Standardized HL7 FHIR R4 resource retrieval & search |
| `GET` | `/api/fda/device/{udi}` | Cross-references a device UDI against openFDA GUDID & Recall databases |
| `POST` | `/mcp` | Streamable HTTP Model Context Protocol (MCP) server endpoint |

---

## Sample FDA Regulatory Traceability Output

Querying `GET /api/fda/device/10809160086322` resolves a clinical UDI to its FDA GUDID record and recall history:

```json
{
  "queried_udi": "10809160086322",
  "gudid_match_found": true,
  "device_summary": {
    "brand_name": "AVID TruCustom",
    "manufacturer": "AVID MEDICAL, INC.",
    "version_or_model": "FBCH005-04_0005",
    "product_codes": ["OJH"],
    "is_single_use": "true"
  },
  "regulatory_recalls": {
    "count": 0,
    "records": []
  },
  "source_traceability": {
    "gudid_endpoint": "https://fda.gov:\"10809160086322\"",
    "standard_mapping": "HL7 FHIR R4 Device.udiCarrier -> FDA GUDID / openFDA"
  }
}
```

---

## Quick Start (Local Setup)

### 1. Clone & Configure Environment
```bash
git clone https://github.com/venkataraman-at/medbridge-fhir-gateway.git
cd medbridge-fhir-gateway
cp .env.example .env
```
*(Ensure `FHIR_GATEWAY_MASTER_KEY` is set in `.env`—generate one with `openssl rand -base64 32`.)*

### 2. Install & Run
```bash
pip install -e .
python -m uvicorn app.main:app --reload
```

* **Dashboard:** `http://127.0.0.1:8000`
* **Swagger API Docs:** `http://127.0.0.1:8000/docs`
* **Live FDA UDI Lookup:** `http://127.0.0.1:8000/api/fda/device/10809160086322`

---

## Attribution & License

Adapted and extended from [donutdaniel/fhir-gateway](https://github.com) under the **MIT License**, with clinical UI rebranding, dependency pinning (`mcp<2`), CSP configuration for OpenAPI docs, and openFDA UDI/Recall regulatory integration by **Athmavidya Venkataraman**.
