
from azure_clients import (
    openai_client,
    index_client,
    CHAT_DEPLOYMENT,
    EMBEDDING_DEPLOYMENT,
    EMBEDDING_DIMENSIONS
)


# ==========================================
# TEST GPT-4.1 MINI
# ==========================================

def test_chat_model():

    response = openai_client.chat.completions.create(
        model=CHAT_DEPLOYMENT,
        messages=[
            {
                "role": "user",
                "content": "Reply with: Azure OpenAI is working."
            }
        ]
    )

    print("\nChat Model:")
    print(response.choices[0].message.content)


# ==========================================
# TEST EMBEDDING MODEL
# ==========================================

def test_embedding_model():

    response = openai_client.embeddings.create(
        model=EMBEDDING_DEPLOYMENT,
        input="Diamond engagement ring"
    )

    embedding = response.data[0].embedding

    print("\nEmbedding Model:")
    print(f"Vector dimensions: {len(embedding)}")

    assert len(embedding) == EMBEDDING_DIMENSIONS, (
        "Embedding dimensions do not match configuration."
    )

    print("Embedding model is working.")


# ==========================================
# TEST AZURE AI SEARCH
# ==========================================

def test_search_service():

    indexes = list(index_client.list_index_names())

    print("\nAzure AI Search:")
    print("Connection successful.")
    print(f"Existing indexes: {indexes}")


# ==========================================
# RUN ALL TESTS
# ==========================================

if __name__ == "__main__":

    print("Testing Azure connections...")

    test_chat_model()
    test_embedding_model()
    test_search_service()

    print("\nAll Azure connection tests passed.")
