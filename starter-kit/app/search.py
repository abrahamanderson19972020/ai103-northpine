"""Module 05: one place that knows how to search the Northpine index.
Keyless: we sign in with az login, like in app/foundry.py.
"""

from functools import lru_cache
from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.models import VectorizableTextQuery
from . import config

VECTOR_FIELD = "text_vector" # the import wizard gives the vector field this name

@lru_cache
def search_client() -> SearchClient:
    if not config.SEARCH_ENDPOINT or not config.SEARCH_INDEX_NAME:
        raise RuntimeError("AZURE_SEARCH_ENDPOINT or AZURE_SEARCH_INDEX_NAME is empty. Fill them in the .env file.")
    return SearchClient(endpoint=config.SEARCH_ENDPOINT, index_name= config.SEARCH_INDEX_NAME, credential= DefaultAzureCredential())

@lru_cache
def semantic_configuration() -> str:
    """The wizard also created a semantic configuration. We ask the index for its name."""
    indexes = SearchIndexClient(endpoint=config.SEARCH_ENDPOINT, credential=DefaultAzureCredential())
    return indexes.get_index(config.SEARCH_INDEX_NAME).semantic_search.configurations[0].name


def smart_search(query: str, top: int = 5) -> list[dict]:
    """Hybrid search (words + meaning), then the semantic ranker puts the best results first."""
    results = search_client().search(
        search_text= query,
        vector_queries=[VectorizableTextQuery(text=query, k_nearest_neighbors=50, fields=VECTOR_FIELD)],
        query_type="semantic",
        semantic_configuration_name=semantic_configuration(),
        select=["title", "chunk"],
        top=top,
    )
    return [{"title": result["title"], "text": result["chunk"], "score": result.get("@search.reranker_score")}
            for result in results
            ]