"""Client for the public openFDA drug NDC directory API.

API docs: https://open.fda.gov/apis/drug/ndc/
No API key is required for moderate usage; set OPENFDA_API_KEY to raise rate limits.
"""

import os
import re

import requests

BASE_URL = "https://api.fda.gov/drug/ndc.json"


def _api_key_params():
    key = os.environ.get("OPENFDA_API_KEY")
    return {"api_key": key} if key else {}


def _normalize_ndc(ndc: str) -> str:
    return re.sub(r"[^0-9]", "", ndc)


def _shape_result(r: dict) -> dict:
    ingredients = r.get("active_ingredients") or []
    strengths = ", ".join(i.get("strength", "") for i in ingredients if i.get("strength"))
    ingredient_names = ", ".join(i.get("name", "") for i in ingredients if i.get("name"))

    return {
        "ndc": r.get("product_ndc"),
        "name": r.get("brand_name") or r.get("generic_name"),
        "genericName": r.get("generic_name"),
        "dosageForm": r.get("dosage_form"),
        "route": ", ".join(r.get("route") or []) or None,
        "ingredients": ingredient_names or None,
        "strength": strengths or None,
        "pharmClasses": ", ".join(r.get("pharm_class") or []) or None,
        "deaSchedule": r.get("dea_schedule"),
        "manufacturer": r.get("labeler_name"),
        "productType": r.get("product_type"),
        "marketingStatus": r.get("marketing_category"),
    }


def lookup(ndc: str):
    digits = _normalize_ndc(ndc)
    resp = requests.get(
        BASE_URL,
        params={**_api_key_params(), "search": f'product_ndc:"{ndc}"', "limit": 1},
        timeout=10,
    )
    if resp.status_code == 404:
        # Fall back to searching by the digit-only form, since product_ndc is dash-formatted.
        if not digits:
            return None
        resp = requests.get(
            BASE_URL,
            params={**_api_key_params(), "search": f"product_ndc:{digits}", "limit": 1},
            timeout=10,
        )
        if resp.status_code == 404:
            return None
    resp.raise_for_status()
    results = resp.json().get("results") or []
    if not results:
        return None
    return _shape_result(results[0])


def search(query: str, limit: int = 25):
    limit = max(1, min(limit, 100))
    search_expr = (
        f'generic_name:"{query}" OR brand_name:"{query}" OR labeler_name:"{query}"'
    )
    resp = requests.get(
        BASE_URL,
        params={**_api_key_params(), "search": search_expr, "limit": limit},
        timeout=10,
    )
    if resp.status_code == 404:
        return {"query": query, "count": 0, "results": []}
    resp.raise_for_status()
    results = resp.json().get("results") or []
    shaped = [_shape_result(r) for r in results]
    return {"query": query, "count": len(shaped), "results": shaped}


def search_by_ingredient(ingredient: str, limit: int = 25):
    limit = max(1, min(limit, 100))
    resp = requests.get(
        BASE_URL,
        params={
            **_api_key_params(),
            "search": f'active_ingredients.name:"{ingredient}"',
            "limit": limit,
        },
        timeout=10,
    )
    if resp.status_code == 404:
        return {"ingredient": ingredient, "count": 0, "results": []}
    resp.raise_for_status()
    results = resp.json().get("results") or []
    shaped = [_shape_result(r) for r in results]
    return {"ingredient": ingredient, "count": len(shaped), "results": shaped}
