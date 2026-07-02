"""Client for the public NPPES NPI Registry API.

API docs: https://npiregistry.cms.hhs.gov/api-page
No API key required.
"""

import requests

BASE_URL = "https://npiregistry.cms.hhs.gov/api/"


def _shape_address(a: dict) -> dict:
    purpose = a.get("address_purpose")
    return {
        "type": "practice" if purpose == "LOCATION" else "mailing",
        "line1": a.get("address_1"),
        "line2": a.get("address_2"),
        "city": a.get("city"),
        "state": a.get("state"),
        "zip": a.get("postal_code"),
        "country": a.get("country_code"),
        "phone": a.get("telephone_number"),
        "fax": a.get("fax_number"),
    }


def _shape_taxonomy(t: dict) -> dict:
    return {
        "code": t.get("code"),
        "description": t.get("desc"),
        "primary": t.get("primary", False),
        "state": t.get("state"),
        "license": t.get("license"),
    }


def _shape_result(r: dict) -> dict:
    basic = r.get("basic", {})
    is_org = r.get("enumeration_type") == "NPI-2"

    return {
        "npi": r.get("number"),
        "type": "organization" if is_org else "individual",
        "organizationName": basic.get("organization_name") if is_org else None,
        "firstName": basic.get("first_name"),
        "lastName": basic.get("last_name"),
        "middleName": basic.get("middle_name"),
        "credential": basic.get("credential"),
        "gender": basic.get("sex"),
        "status": basic.get("status"),
        "enumerationDate": basic.get("enumeration_date"),
        "lastUpdated": basic.get("last_updated"),
        "addresses": [_shape_address(a) for a in r.get("addresses", [])],
        "taxonomies": [_shape_taxonomy(t) for t in r.get("taxonomies", [])],
        "identifiers": r.get("identifiers", []),
    }


def lookup(number: str):
    resp = requests.get(BASE_URL, params={"version": "2.1", "number": number}, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    results = data.get("results") or []
    if not results:
        return None
    return _shape_result(results[0])


def search(
    first_name: str | None = None,
    last_name: str | None = None,
    organization_name: str | None = None,
    city: str | None = None,
    state: str | None = None,
    postal_code: str | None = None,
    taxonomy_description: str | None = None,
    limit: int = 10,
):
    limit = max(1, min(limit, 200))
    params = {"version": "2.1", "limit": limit}
    if first_name:
        params["first_name"] = first_name
    if last_name:
        params["last_name"] = last_name
    if organization_name:
        params["organization_name"] = organization_name
    if city:
        params["city"] = city
    if state:
        params["state"] = state
    if postal_code:
        params["postal_code"] = postal_code
    if taxonomy_description:
        params["taxonomy_description"] = taxonomy_description

    resp = requests.get(BASE_URL, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    results = data.get("results") or []
    return {"count": len(results), "results": [_shape_result(r) for r in results]}
