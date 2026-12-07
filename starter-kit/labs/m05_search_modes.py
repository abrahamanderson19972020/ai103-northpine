"""Module 05: one question, four ways to search.
Run it from the starter-kit folder:
python labs/m05_search_modes.py
"""

import os
from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.models import VectorizableTextQuery
from dotenv import load_dotenv

load_dotenv()
search_endpoint = os.environ["AZURE_SEARCH_ENDPOINT"]
index_name = os.environ["AZURE_SEARCH_INDEX_NAME"]
credentials = DefaultAzureCredential()
client = SearchClient(endpoint=search_endpoint, index_name=index_name, credential=credentials)

# The wizard created a semantic configuration. We ask the index for its name.
index = SearchIndexClient(search_endpoint , credentials).get_index(index_name)
semantic_name = index.semantic_search.configurations[0].name
QUESTION = "something to stop my boots slipping on ice"

def show(title, results):
    """Print the three best results: the score and the file it comes from."""
    print()
    print("===", title, "===")
    for number, result in enumerate(results, start=1):
        score = result.get("@search.reranker_score") or result["@search.score"]
        print(f"{number}. {score:.3f}  {result['title']}")


# The question as a vector. The search service calls our embedding model for us.
vector = VectorizableTextQuery(text=QUESTION, k_nearest_neighbors=50, fields="text_vector")

# 1. Keyword search: finds documents that contain the same words.
show("1. Keyword", client.search(search_text=QUESTION, select=["title"], top=3))

# 2. Vectore search: finds documents with a similar meaning.
show("2. Vector", client.search(search_text=None, vector_queries=[vector], select=["title"],top=3))

# 3. Hybrid search: runs both and merges the two lists.
show("3. Hybrid", client.search(search_text=QUESTION, vector_queries=[vector], select=["title"], top=3))

# 4. Hybrid + semantic ranker: a language model reads the best resutls and sorts them again
show("4. Hytbrid + Semantic Ranker", client.search(
    search_text=QUESTION, vector_queries=[vector], select=["title"], top=3,
    query_type="semantic", semantic_configuration_name=semantic_name
))