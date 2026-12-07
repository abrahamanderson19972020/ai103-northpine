"""Module 03: one shared connection to the Foundry project.
Every AI feature of the shop asks this file for its client. There is no key
in
the code: DefaultAzureCredential uses your "az login" sign-in on your
computer,
and a managed identity when the app runs in Azure (Module 21).
"""

from functools import lru_cache
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from . import config

@lru_cache
def openai_client():
    """Create the client once, and reuse it for every request."""
    if not config.PROJECT_ENDPOINT:
        raise RuntimeError("AZURE_AI_PROJECT_ENDPOINT is empty. Fill it in the .env file.")
    project = AIProjectClient(endpoint=config.PROJECT_ENDPOINT,
                              credential=DefaultAzureCredential()
                              )
    return project.get_openai_client()