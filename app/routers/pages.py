"""
Public pages - landing page, supported platforms, and compliance policies.
"""

import html

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

from app.config.settings import get_settings

router = APIRouter(tags=["pages"])


def _base_html(title: str, content: str, scripts: str = "") -> str:
    """Generate base HTML with clinical teal/navy styling."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(title)}</title>
    <style>
        :root {{
            --navy: #0f2942;
            --teal: #0d9488;
            --teal-light: #f0fdfa;
            --slate-bg: #f8fafc;
            --border: #e2e8f0;
            --text-main: #1e293b;
            --text-muted: #475569;
        }}
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.65;
            color: var(--text-main);
            background-color: var(--slate-bg);
            max-width: 820px;
            margin: 0 auto;
            padding: 2.5rem 1.25rem;
        }}
        .card {{
            background: #ffffff;
            border: 1px solid var(--border);
            border-radius: 10px;
            padding: 2rem;
            box-shadow: 0 1px 3px rgba(15, 41, 66, 0.06);
        }}
        .header-bar {{
            border-left: 4px solid var(--teal);
            padding-left: 1rem;
            margin-bottom: 1.5rem;
        }}
        h1 {{ font-size: 1.85rem; color: var(--navy); letter-spacing: -0.02em; }}
        h2 {{
            font-size: 1.2rem;
            color: var(--navy);
            margin: 2rem 0 0.75rem;
            border-bottom: 1px solid var(--border);
            padding-bottom: 0.35rem;
        }}
        h3 {{ font-size: 1rem; color: var(--navy); margin: 1.1rem 0 0.4rem; }}
        p {{ margin-bottom: 1rem; color: var(--text-muted); }}
        ul, ol {{ margin: 0.5rem 0 1rem 1.5rem; color: var(--text-muted); }}
        li {{ margin-bottom: 0.35rem; }}
        a {{ color: var(--teal); text-decoration: none; font-weight: 500; }}
        a:hover {{ text-decoration: underline; }}
        .badges {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin: 0.75rem 0 1.25rem;
        }}
        .badge {{
            background: var(--teal-light);
            color: var(--teal);
            border: 1px solid #99f6e4;
            font-size: 0.78rem;
            font-weight: 600;
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
        }}
        .nav-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
            gap: 0.75rem;
            margin: 1.25rem 0;
        }}
        .nav-box {{
            display: block;
            background: var(--slate-bg);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 0.9rem 1rem;
            transition: border-color 0.15s ease;
        }}
        .nav-box:hover {{
            border-color: var(--teal);
            text-decoration: none;
        }}
        .nav-box strong {{ display: block; color: var(--navy); font-size: 0.95rem; }}
        .nav-box span {{ font-size: 0.82rem; color: var(--text-muted); }}
        pre {{
            background: var(--navy);
            color: #f8fafc;
            border-radius: 8px;
            padding: 1rem;
            overflow-x: auto;
            font-size: 0.85rem;
            margin: 0.5rem 0 1rem;
        }}
        code {{ font-family: 'SF Mono', Consolas, monospace; }}
        .inline-code {{
            background: #e2e8f0;
            color: var(--navy);
            padding: 0.12rem 0.38rem;
            border-radius: 4px;
            font-size: 0.88rem;
        }}
        .subtitle {{ color: var(--text-muted); margin-top: 0.2rem; }}
        .platform {{ padding: 0.45rem 0; display: flex; align-items: center; gap: 0.6rem; }}
        .platform-name {{ font-weight: 500; color: var(--text-main); }}
        .status {{ display: inline-block; width: 9px; height: 9px; border-radius: 50%; flex-shrink: 0; }}
        .status-ready {{ background: #10b981; }}
        .status-pending {{ background: #cbd5e1; }}
        .group {{ margin-bottom: 1.75rem; }}
        .group-title {{
            font-size: 0.95rem;
            font-weight: 700;
            color: var(--navy);
            text-transform: uppercase;
            letter-spacing: 0.04em;
            margin-bottom: 0.5rem;
            padding-bottom: 0.3rem;
            border-bottom: 1px solid var(--border);
        }}
        footer {{
            margin-top: 2rem;
            padding-top: 1rem;
            border-top: 1px solid var(--border);
            font-size: 0.85rem;
            color: var(--text-muted);
            display: flex;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 0.5rem;
        }}
    </style>
</head>
<body>
    <div class="card">
        {content}
        <footer>
            <div>
                <a href="/">Home</a> &middot;
                <a href="/platforms">Platforms</a> &middot;
                <a href="/docs">API Docs</a> &middot;
                <a href="/privacy-policy">Privacy</a> &middot;
                <a href="/terms-conditions">Terms</a>
            </div>
            <div>
                Maintained by <a href="https://github.com">Athmavidya Venkataraman</a>
            </div>
        </footer>
    </div>
    {scripts}
</body>
</html>"""


@router.get("/", response_class=HTMLResponse)
async def landing_page() -> str:
    """Landing page with interoperability architecture and quick links."""
    settings = get_settings()
    public_url = settings.public_url.rstrip("/")
    mcp_url = f"{public_url}/mcp"

    content = f"""
    <div class="header-bar">
        <h1>MedBridge FHIR Gateway</h1>
        <p class="subtitle">
            Unified HL7 FHIR R4 Interoperability, SMART on FHIR OAuth 2.0, and FDA Device Regulatory Bridge
        </p>
    </div>

    <div class="badges">
        <span class="badge">HL7 FHIR R4</span>
        <span class="badge">SMART on FHIR OAuth 2.0</span>
        <span class="badge">ONC / 21st Century Cures Act</span>
        <span class="badge">FDA GUDID &amp; Recalls</span>
        <span class="badge">MCP Streamable HTTP</span>
    </div>

    <div class="nav-grid">
        <a class="nav-box" href="/docs">
            <strong>Interactive API Docs &rarr;</strong>
            <span>Test FHIR R4 &amp; FDA UDI endpoints via Swagger UI</span>
        </a>
        <a class="nav-box" href="/platforms">
            <strong>Supported Platforms &rarr;</strong>
            <span>Browse configured EHR sandboxes &amp; payer endpoints</span>
        </a>
        <a class="nav-box" href="/api/fda/device/10809160086322">

            <strong>FDA Device UDI Demo &rarr;</strong>
            <span>Sample live GUDID &amp; recall regulatory lookup</span>
        </a>
    </div>

    <h2>Regulatory &amp; Standards Coverage</h2>
    <ul>
        <li><strong>HL7 FHIR R4 &amp; Resource Modeling:</strong> Standardized REST routing across <code class="inline-code">Patient</code>, <code class="inline-code">Condition</code>, <code class="inline-code">Observation</code>, and <code class="inline-code">Device</code> resources.</li>
        <li><strong>CMS / ONC &amp; 21st Century Cures Act:</strong> Implements <code class="inline-code">.well-known/smart-configuration</code> discovery and PKCE OAuth 2.0 scopes to prevent technical information blocking.</li>
        <li><strong>Public FDA Device Traceability:</strong> Cross-references FHIR <code class="inline-code">Device.udiCarrier</code> records against openFDA GUDID and Recall endpoints with full source links.</li>
    </ul>

    <h2>Connect AI Agents via MCP</h2>
    <p>
        <strong>MCP Endpoint:</strong> <code class="inline-code">{html.escape(mcp_url)}</code>
    </p>
    <pre><code>{{
  "mcpServers": {{
    "medbridge-fhir-gateway": {{
      "command": "npx",
      "args": ["-y", "mcp-remote", "{html.escape(mcp_url)}"]
    }}
  }}
}}</code></pre>
    """

    return _base_html("MedBridge FHIR Gateway", content)


@router.get("/platforms", response_class=HTMLResponse)
async def platforms_page() -> str:
    """Platforms listing page."""
    from app.config.platform import get_all_platforms

    all_platforms = get_all_platforms()

    by_type: dict[str, list[dict]] = {}
    ready_count = 0

    for platform_id, platform in all_platforms.items():
        oauth_registered = bool(platform.oauth and platform.oauth.is_registered)
        if oauth_registered:
            ready_count += 1

        platform_type = platform.type or "other"
        if platform_type not in by_type:
            by_type[platform_type] = []

        by_type[platform_type].append(
            {
                "id": platform_id,
                "name": platform.display_name or platform.name,
                "ready": oauth_registered,
            }
        )

    for platforms in by_type.values():
        platforms.sort(key=lambda p: (not p["ready"], p["name"] or p["id"]))

    type_order = ["sandbox", "ehr", "payer", "other"]
    type_labels = {
        "sandbox": "Sandboxes (Ready for Testing)",
        "ehr": "EHR Systems",
        "payer": "Payers",
        "other": "Other Endpoints",
    }

    groups_html = []
    for ptype in type_order:
        if ptype not in by_type:
            continue
        platforms = by_type[ptype]
        rows = []
        for p in platforms:
            status_class = "status-ready" if p["ready"] else "status-pending"
            rows.append(
                f'<div class="platform">'
                f'<span class="status {status_class}"></span>'
                f'<span class="platform-name">{html.escape(p["name"] or p["id"])}</span>'
                f"</div>"
            )

        groups_html.append(
            f'<div class="group">'
            f'<div class="group-title">{type_labels.get(ptype, ptype.title())}</div>'
            f"{''.join(rows)}"
            f"</div>"
        )

    total = len(all_platforms)
    content = f"""
    <h1>Supported FHIR Platforms</h1>
    <p class="subtitle">{ready_count} pre-configured sandboxes ready &middot; {total} total definitions</p>
    {"".join(groups_html)}
    <p><a href="/">&larr; Back to Dashboard</a></p>
    """

    return _base_html("Platforms - MedBridge FHIR Gateway", content)


@router.get("/terms-conditions", response_class=HTMLResponse)
async def terms_conditions() -> str:
    """Terms and Conditions page."""
    content = """
    <h1>Terms &amp; Conditions</h1>
    <p class="subtitle">Last updated: December 2026</p>

    <h2>1. Acceptance of Terms</h2>
    <p>
        By accessing or using the MedBridge FHIR Gateway service ("Service"), you agree to be bound by these
        Terms and Conditions.
    </p>

    <h2>2. Description of Service</h2>
    <p>
        MedBridge FHIR Gateway is an interoperability API gateway that facilitates standardized connections to
        HL7 FHIR R4 endpoints and public FDA regulatory databases. The Service acts as a pass-through proxy
        and does not persistently store Protected Health Information (PHI).
    </p>

    <h2>3. Regulatory &amp; Clinical Disclaimer</h2>
    <ul>
        <li>Users must comply with HIPAA and applicable healthcare privacy regulations when connecting to non-sandbox endpoints.</li>
        <li>Regulatory device data retrieved from openFDA is provided with source traceability for informational and analysis workflows only.</li>
        <li>Retrieved clinical or regulatory data must not be used for direct clinical decision-making without independent verification.</li>
    </ul>
    """

    return _base_html("Terms & Conditions - MedBridge FHIR Gateway", content)


@router.get("/privacy-policy", response_class=HTMLResponse)
async def privacy_policy() -> str:
    """Privacy Policy page."""
    content = """
    <h1>Privacy Policy</h1>
    <p class="subtitle">Last updated: December 2026</p>

    <h2>1. Zero Persistent PHI Storage</h2>
    <p>
        MedBridge FHIR Gateway streams clinical FHIR resources in real time and does <strong>not</strong> store,
        cache, or persist any Protected Health Information (PHI) on disk or in databases.
    </p>

    <h2>2. Session &amp; Token Security</h2>
    <ul>
        <li><strong>Session Cookies:</strong> Random identifiers used strictly to isolate active OAuth sessions.</li>
        <li><strong>Encrypted OAuth Tokens:</strong> Access and refresh tokens are encrypted at rest and automatically purged upon expiration or logout.</li>
        <li><strong>Operational Audit Logs:</strong> Logs record timestamps, status codes, and endpoint routes without payload PHI.</li>
    </ul>
    """

    return _base_html("Privacy Policy - MedBridge FHIR Gateway", content)
