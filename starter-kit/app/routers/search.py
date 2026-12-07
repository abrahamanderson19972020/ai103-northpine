"""Module 05: smart search for the shop. Words and meaning, over products, manuals and the policy."""

from azure.core.exceptions import HttpResponseError, ServiceRequestError
from fastapi import APIRouter, HTTPException
from .. import data
from ..search import smart_search

router = APIRouter(prefix="/api", tags=["search"])
FEATURES = ["search"] # This line unlocks the search box on the website

def describe(hit: dict) -> dict:
    """Turn one search hit into something the website can show."""
    title = hit["title"]
    if title.startswith("product-"):
      sku = title.removeprefix("product-").removesuffix(".md")
      product = next((product for product in data.products() if product["sku"] == sku), None)
      if product:
        return {"kind": "product", "sku": sku, "title": product["name"], "text":product["description"]}
    kind = "policy" if "policy" in title else "manual"
    return {"kind": kind, "sku": None, "title": title, "text": hit["text"][:300]}


@router.get("/search")
def search(q: str) -> list[dict]: # FastAPI accepts q as parameter not query, thus we change it.
    if not q.strip():
       return []
    try:
       hits = smart_search(query=q)
    except RuntimeError as error:
       raise HTTPException(status_code=502, detail=str(error))
    except ServiceRequestError:
       raise HTTPException(status_code=502, detail="Can not reach the search service. Check AZURE_SEARCH_ENDPOINT in the .env file.")
    except HttpResponseError as error:
       if error.status_code == 401:
          raise HTTPException(status_code=401, detail="The search can not authenticate. Run az login")
       if error.status_code == 403: 
          raise HTTPException(status_code=403, detail="The search can not authorize. Check the Search Index Data Reader role.")
       if error.status_code == 404:
          raise HTTPException(status_code=404, detail="The index was not found. check AZURE_SEARCH_INDEX_NAME in the .env file.")
       raise HTTPException(status_code=502, detail=f"The search service returned an error: {error.message}")
    return [describe(hit) for hit in hits]
