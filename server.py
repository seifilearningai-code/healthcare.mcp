"""Healthcare MCP server: ICD-10-CM, NDC, NPI, and DEA lookup tools.

Run locally over stdio (e.g. for Claude Code's .mcp.json):
    python server.py

Run as a hosted HTTP service (e.g. on Render):
    MCP_TRANSPORT=streamable-http python server.py
The PORT env var (set automatically by Render) selects the listen port;
HOST defaults to 0.0.0.0 whenever MCP_TRANSPORT is not "stdio".
"""

import os
from typing import Optional

from mcp.server.fastmcp import FastMCP

import dea.validate as dea
import icd10.data as icd10
import ndc.client as ndc
import npi.client as npi

TRANSPORT = os.environ.get("MCP_TRANSPORT", "stdio")
HOST = os.environ.get("HOST", "127.0.0.1" if TRANSPORT == "stdio" else "0.0.0.0")
PORT = int(os.environ.get("PORT", 8000))

mcp = FastMCP("healthcare", host=HOST, port=PORT)


# ---- ICD-10-CM ----

@mcp.tool()
def icd10_lookup(code: str) -> dict:
    """Look up an ICD-10-CM diagnosis code. Returns the code description,
    formatted code, and chapter information. Example: "E11.9" returns
    "Type 2 diabetes mellitus without complications"."""
    result = icd10.lookup(code)
    if result is None:
        return {"code": code, "found": False}
    return result


@mcp.tool()
def icd10_search(query: str, limit: int = 25) -> dict:
    """Search 74,260 ICD-10-CM codes by keyword. Returns matching codes
    sorted by relevance. Useful for finding diagnosis codes when you know
    the condition name but not the code."""
    results = icd10.search(query, limit)
    return {"query": query, "count": len(results), "results": results}


@mcp.tool()
def icd10_validate(code: str) -> dict:
    """Validate whether an ICD-10-CM code exists in the 2025 code set.
    Returns validity status, description if found, and chapter info."""
    return icd10.validate(code)


# ---- NDC (FDA drug directory) ----

@mcp.tool()
def ndc_lookup(ndc_code: str) -> dict:
    """Look up a drug product by its National Drug Code (NDC), via the
    live FDA NDC directory. Returns drug name, ingredients, manufacturer,
    dosage form, and more."""
    result = ndc.lookup(ndc_code)
    if result is None:
        return {"ndc": ndc_code, "found": False}
    return result


@mcp.tool()
def ndc_search(query: str, limit: int = 25) -> dict:
    """Search FDA drug products by name, generic name, or manufacturer,
    via the live FDA NDC directory. Returns matching products sorted by
    relevance."""
    return ndc.search(query, limit)


@mcp.tool()
def ndc_search_ingredient(ingredient: str, limit: int = 25) -> dict:
    """Search FDA drug products by active ingredient name. Useful for
    finding all formulations containing a specific drug compound."""
    return ndc.search_by_ingredient(ingredient, limit)


# ---- NPI (NPPES provider registry) ----

@mcp.tool()
def npi_lookup(number: str) -> dict:
    """Look up a specific healthcare provider by their 10-digit NPI
    number. Returns full provider details including name, addresses,
    taxonomies, and identifiers from the live NPPES registry."""
    result = npi.lookup(number)
    if result is None:
        return {"npi": number, "found": False}
    return result


@mcp.tool()
def npi_search(
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
    organization_name: Optional[str] = None,
    city: Optional[str] = None,
    state: Optional[str] = None,
    postal_code: Optional[str] = None,
    taxonomy_description: Optional[str] = None,
    limit: int = 10,
) -> dict:
    """Search the NPPES NPI Registry for healthcare providers by name,
    specialty, or location. Queries the live CMS registry in real time."""
    return npi.search(
        first_name=first_name,
        last_name=last_name,
        organization_name=organization_name,
        city=city,
        state=state,
        postal_code=postal_code,
        taxonomy_description=taxonomy_description,
        limit=limit,
    )


# ---- DEA ----

@mcp.tool()
def dea_validate(dea_number: str) -> dict:
    """Validate a DEA (Drug Enforcement Administration) registration
    number using the checksum algorithm. Identifies registrant type and
    detects formatting errors."""
    return dea.validate(dea_number)


@mcp.tool()
def dea_generate_test(last_name: str) -> dict:
    """Generate a valid test DEA number for development and testing. The
    generated number passes checksum validation but is NOT a real DEA
    registration."""
    return dea.generate_test(last_name)


if __name__ == "__main__":
    mcp.run(transport=TRANSPORT)
