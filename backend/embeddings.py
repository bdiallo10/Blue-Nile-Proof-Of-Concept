
from azure_clients import (
    openai_client,
    EMBEDDING_DEPLOYMENT,
    EMBEDDING_DIMENSIONS
)


# ==========================================
# GENERATE EMBEDDING
# ==========================================

def generate_embedding(text: str) -> list[float]:

    text = text.strip()

    if not text:
        raise ValueError("Text cannot be empty.")

    response = openai_client.embeddings.create(
        model=EMBEDDING_DEPLOYMENT,
        input=text
    )

    embedding = response.data[0].embedding

    if len(embedding) != EMBEDDING_DIMENSIONS:
        raise ValueError(
            "Embedding dimensions do not match configuration."
        )

    return embedding


# ==========================================
# TEST EMBEDDING GENERATION
# ==========================================

if __name__ == "__main__":

    sample_text = (
        "A beautiful diamond engagement ring "
        "priced at $4,500."
    )

    vector = generate_embedding(sample_text)

    print("Embedding generated successfully.")
    print(f"Original text: {sample_text}")
    print(f"Vector dimensions: {len(vector)}")
    print(f"First 5 values: {vector[:5]}")
