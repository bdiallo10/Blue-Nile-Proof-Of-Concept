
import json
from pathlib import Path

from azure.search.documents.indexes.models import (
    SearchIndex,
    SimpleField,
    SearchableField,
    SearchField,
    SearchFieldDataType,
    VectorSearch,
    HnswAlgorithmConfiguration,
    HnswParameters,
    VectorSearchProfile
)

from azure_clients import (
    index_client,
    search_client,
    SEARCH_INDEX,
    EMBEDDING_DIMENSIONS
)

from embeddings import generate_embedding


# ==========================================
# DATA DIRECTORY
# ==========================================

DATA_DIR = (
    Path(__file__).resolve().parent.parent / "data"
)


# ==========================================
# LOAD JSON DATA
# ==========================================

def load_json(filename: str) -> list:

    file_path = DATA_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


# ==========================================
# CREATE AZURE SEARCH INDEX
# ==========================================

def create_search_index():

    fields = [
        SimpleField(
            name="id",
            type=SearchFieldDataType.String,
            key=True,
            filterable=True
        ),

        SearchableField(
            name="title",
            type=SearchFieldDataType.String
        ),

        SearchableField(
            name="content",
            type=SearchFieldDataType.String
        ),

        SimpleField(
            name="source",
            type=SearchFieldDataType.String,
            filterable=True
        ),

        SearchableField(
            name="category",
            type=SearchFieldDataType.String,
            filterable=True
        ),

        SimpleField(
            name="document_type",
            type=SearchFieldDataType.String,
            filterable=True
        ),

        SimpleField(
            name="price",
            type=SearchFieldDataType.Double,
            filterable=True,
            sortable=True
        ),

        SearchField(
            name="content_vector",
            type=SearchFieldDataType.Collection(
                SearchFieldDataType.Single
            ),
            searchable=True,
            vector_search_dimensions=EMBEDDING_DIMENSIONS,
            vector_search_profile_name="vector-profile"
        )
    ]

    vector_search = VectorSearch(
        algorithms=[
            HnswAlgorithmConfiguration(
                name="hnsw-config",
                parameters=HnswParameters(
                    metric="cosine"
                )
            )
        ],
        profiles=[
            VectorSearchProfile(
                name="vector-profile",
                algorithm_configuration_name="hnsw-config"
            )
        ]
    )

    index = SearchIndex(
        name=SEARCH_INDEX,
        fields=fields,
        vector_search=vector_search
    )

    index_client.create_or_update_index(index)

    print(f"Search index ready: {SEARCH_INDEX}")


# ==========================================
# PREPARE PRODUCT DOCUMENTS
# ==========================================

def prepare_products() -> list[dict]:

    products = load_json("products.json")

    documents = []

    for product in products:

        content = (
            f"Product: {product['name']}\n"
            f"Category: {product['category']}\n"
            f"Price: ${product['price']:,.2f}\n"
            f"Description: {product['description']}"
        )

        documents.append({
            "id": f"product-{product['id']}",
            "title": product["name"],
            "content": content,
            "source": "products.json",
            "category": product["category"],
            "document_type": "product",
            "price": float(product["price"])
        })

    return documents


# ==========================================
# PREPARE FAQ DOCUMENTS
# ==========================================

def prepare_faqs() -> list[dict]:

    faqs = load_json("faqs.json")

    documents = []

    for faq in faqs:

        content = (
            f"Question: {faq['question']}\n"
            f"Answer: {faq['answer']}"
        )

        documents.append({
            "id": f"faq-{faq['id']}",
            "title": faq["question"],
            "content": content,
            "source": "faqs.json",
            "category": "General FAQ",
            "document_type": "faq",
            "price": None
        })

    return documents


# ==========================================
# PREPARE POLICY DOCUMENTS
# ==========================================

def prepare_policies() -> list[dict]:

    policies = load_json("policies.json")

    documents = []

    for policy in policies:

        content = (
            f"Policy: {policy['title']}\n"
            f"Category: {policy['category']}\n"
            f"Description: {policy['description']}"
        )

        documents.append({
            "id": f"policy-{policy['id']}",
            "title": policy["title"],
            "content": content,
            "source": "policies.json",
            "category": policy["category"],
            "document_type": "policy",
            "price": None
        })

    return documents


# ==========================================
# PREPARE KNOWLEDGE BASE
# ==========================================

def prepare_documents() -> list[dict]:

    products = prepare_products()
    faqs = prepare_faqs()
    policies = prepare_policies()

    documents = products + faqs + policies

    print("\nKnowledge base prepared:")
    print(f"Products: {len(products)}")
    print(f"FAQs: {len(faqs)}")
    print(f"Policies: {len(policies)}")
    print(f"Total documents: {len(documents)}")

    return documents


# ==========================================
# GENERATE DOCUMENT EMBEDDINGS
# ==========================================

def generate_document_embeddings(
    documents: list[dict]
) -> list[dict]:

    total = len(documents)

    print("\nGenerating document embeddings...")

    for index, document in enumerate(documents, start=1):

        document["content_vector"] = generate_embedding(
            document["content"]
        )

        print(
            f"[{index}/{total}] "
            f"Embedded: {document['title']}"
        )

    return documents


# ==========================================
# UPLOAD DOCUMENTS TO AZURE AI SEARCH
# ==========================================

def upload_documents(documents: list[dict]):

    print("\nUploading documents to Azure AI Search...")

    results = search_client.upload_documents(
        documents=documents
    )

    successful = 0
    failed = 0

    for result in results:

        if result.succeeded:
            successful += 1

        else:
            failed += 1

            print(
                f"Failed document: {result.key}"
            )

            print(
                f"Error: {result.error_message}"
            )

    print("\nUpload results:")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")

    if failed > 0 or successful != len(documents):
        raise RuntimeError(
            "Some documents were not uploaded successfully."
        )


# ==========================================
# RUN DATA INGESTION PIPELINE
# ==========================================

def main():

    print("Starting Blue Nile RAG data ingestion...")

    # Step 1: Prepare documents
    documents = prepare_documents()

    # Step 2: Create search index
    create_search_index()

    # Step 3: Generate embeddings
    documents = generate_document_embeddings(documents)

    # Step 4: Upload documents
    upload_documents(documents)

    print("\nData ingestion completed successfully.")
    print(f"Search index: {SEARCH_INDEX}")
    print(f"Total uploaded documents: {len(documents)}")


if __name__ == "__main__":
    main()
