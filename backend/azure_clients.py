
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient


# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv(Path(__file__).resolve().parent / ".env")


# ==========================================
# AZURE OPENAI CONFIGURATION
# ==========================================

AZURE_OPENAI_ENDPOINT = os.environ[
    "AZURE_OPENAI_ENDPOINT"
].rstrip("/")

AZURE_OPENAI_API_KEY = os.environ[
    "AZURE_OPENAI_API_KEY"
]

CHAT_DEPLOYMENT = os.environ[
    "AZURE_OPENAI_CHAT_DEPLOYMENT"
]

EMBEDDING_DEPLOYMENT = os.environ[
    "AZURE_OPENAI_EMBEDDING_DEPLOYMENT"
]

EMBEDDING_DIMENSIONS = int(
    os.getenv("EMBEDDING_DIMENSIONS", "1536")
)


# ==========================================
# AZURE OPENAI CLIENT
# ==========================================

openai_client = OpenAI(
    api_key=AZURE_OPENAI_API_KEY,
    base_url=f"{AZURE_OPENAI_ENDPOINT}/openai/v1/",
    timeout=30.0,
    max_retries=2
)


# ==========================================
# AZURE AI SEARCH CONFIGURATION
# ==========================================

SEARCH_ENDPOINT = os.environ[
    "AZURE_SEARCH_ENDPOINT"
]

SEARCH_API_KEY = os.environ[
    "AZURE_SEARCH_API_KEY"
]

SEARCH_INDEX = os.environ[
    "AZURE_SEARCH_INDEX"
]

search_credential = AzureKeyCredential(
    SEARCH_API_KEY
)


# ==========================================
# SEARCH INDEX CLIENT
# ==========================================

index_client = SearchIndexClient(
    endpoint=SEARCH_ENDPOINT,
    credential=search_credential
)


# ==========================================
# SEARCH DOCUMENT CLIENT
# ==========================================

search_client = SearchClient(
    endpoint=SEARCH_ENDPOINT,
    index_name=SEARCH_INDEX,
    credential=search_credential
)
