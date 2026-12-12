
from azure.search.documents.models import VectorizedQuery

from azure_clients import (
    openai_client,
    search_client,
    CHAT_DEPLOYMENT
)

from embeddings import generate_embedding

from prompts import (
    SYSTEM_PROMPT,
    build_rag_prompt
)


# ==========================================
# RAG CONFIGURATION
# ==========================================

TOP_K = 5
TEMPERATURE = 0.2
MAX_TOKENS = 500


# ==========================================
# RETRIEVE RELEVANT DOCUMENTS
# ==========================================

def retrieve_documents(
    question: str,
    top_k: int = TOP_K,
    search_filter: str | None = None
) -> list[dict]:

    # Generate question embedding
    question_vector = generate_embedding(question)

    # Configure vector search
    vector_query = VectorizedQuery(
        vector=question_vector,
        k_nearest_neighbors=top_k,
        fields="content_vector"
    )

    # Perform hybrid search
    results = search_client.search(
        search_text=question,
        vector_queries=[vector_query],
        filter=search_filter,
        top=top_k,
        select=[
            "id",
            "title",
            "content",
            "source",
            "category",
            "document_type",
            "price"
        ]
    )

    documents = []

    for result in results:

        documents.append({
            "id": result["id"],
            "title": result["title"],
            "content": result["content"],
            "source": result["source"],
            "category": result["category"],
            "document_type": result["document_type"],
            "price": result["price"],
            "score": result["@search.score"]
        })

    return documents


# ==========================================
# BUILD CONTEXT
# ==========================================

def build_context(documents: list[dict]) -> str:

    context_sections = []

    for index, document in enumerate(
        documents,
        start=1
    ):

        section = (
            f"Document {index}\n"
            f"Title: {document['title']}\n"
            f"Source: {document['source']}\n"
            f"Type: {document['document_type']}\n"
            f"Content: {document['content']}"
        )

        context_sections.append(section)

    return "\n\n".join(context_sections)


# ==========================================
# GENERATE GROUNDED RESPONSE
# ==========================================

def generate_response(
    question: str,
    context: str
) -> str:

    user_prompt = build_rag_prompt(
        question,
        context
    )

    response = openai_client.chat.completions.create(
        model=CHAT_DEPLOYMENT,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        temperature=TEMPERATURE,
        max_tokens=MAX_TOKENS
    )

    return (
        response.choices[0].message.content
        or "I could not generate a response."
    )


# ==========================================
# COMPLETE RAG PIPELINE
# ==========================================

def rag_query(
    question: str,
    search_filter: str | None = None
) -> dict:

    question = question.strip()

    if not question:

        return {
            "response": "Please enter a question.",
            "sources": []
        }

    # Step 1: Retrieve relevant documents
    documents = retrieve_documents(
        question,
        search_filter=search_filter
    )

    # Step 2: Handle missing documents
    if not documents:

        return {
            "response": (
                "I could not find relevant information "
                "in our knowledge base. Please contact "
                "customer service for assistance."
            ),
            "sources": []
        }

    # Step 3: Build context
    context = build_context(documents)

    # Step 4: Generate response
    answer = generate_response(
        question,
        context
    )

    # Step 5: Prepare source information
    sources = [
        {
            "id": document["id"],
            "title": document["title"],
            "source": document["source"],
            "score": document["score"]
        }
        for document in documents
    ]

    return {
        "response": answer,
        "sources": sources
    }


# ==========================================
# TEST RAG PIPELINE
# ==========================================

if __name__ == "__main__":

    print("Blue Nile RAG Chatbot")
    print("Type 'exit' to stop.\n")

    while True:

        question = input("Customer: ").strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        try:

            result = rag_query(question)

            print("\nAI Personal Jeweler:")
            print(result["response"])

            print("\nRetrieved Sources:")

            for source in result["sources"]:

                print(
                    f"- {source['title']} "
                    f"({source['source']}) "
                    f"Score: {source['score']:.4f}"
                )

            print("\n" + "-" * 50 + "\n")

        except Exception as error:

            print(f"\nRAG Error: {error}\n")
