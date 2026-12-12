## Blue Nile Proof of Concept Project

## About Blue Nile
Blue Nile is an online jewelry retailer founded in Seattle, Washington, in 1999. The company specializes in diamonds, engagement rings, wedding bands, necklaces, earrings, and other fine jewelry. Although Blue Nile operates primarily through its e-commerce platform, it also maintains physical showrooms in select locations across the United States. The company aims to provide customers with a convenient, personalized, and accessible jewelry shopping experience.

## Generative AI Application

The proposed generative AI application is a Retrieval-Augmented Generation (RAG) application that will be integrated into the Blue Nile website through its chatbot feature. The application will serve as an AI Personal Jeweler, handling routine customer service tasks such as order status inquiries, return status inquiries, basic product recommendations, frequently asked questions, and company policies.

The primary benefit of this application is to reduce the time customer service agents spend handling routine inquiries. The time saved can be redirected toward higher-value activities, such as selling products, providing personalized customer service, building customer relationships, and expanding the customer base. Additionally, the application can improve customer satisfaction by providing immediate assistance around the clock.

## The Component of the Project

The proof of concept consists of three primary components:
- Frontend Application: A simple e-commerce website developed using Next.js, TypeScript, and Tailwind CSS to replicate the Blue Nile shopping experience and provide an interactive chatbot interface.

- Backend Application: A Python-based FastAPI application that manages API requests, retrieves product information, provides access to the knowledge base, and handles read-only synthetic order verification.

- RAG Application: A generative AI application developed using Microsoft Azure technologies, including Azure OpenAI Service for natural language understanding and response generation and Azure AI Search for retrieving relevant information from the knowledge base.

## Project Objectives
The primary objective of this proof of concept is to demonstrate the feasibility of integrating generative AI into Blue Nile's existing e-commerce and customer service operations. The project will evaluate the application's ability to provide accurate and relevant responses, recommend products based on customer preferences and budgets, reduce routine customer service workloads, and protect customer information.

## Expected Business Benefits
- Reduced customer service workload and operational costs.
- Improved customer satisfaction through immediate responses.
- Increased sales opportunities through personalized product recommendations.
- Greater customer service availability through 24/7 assistance.
- More time for customer service agents to focus on complex inquiries and customer relationships.
- Improved scalability without proportional increases in customer service staffing.

## Project Scope and Limitations
The proof of concept will use a limited product catalog, sample company policies, and synthetic customer information. The application will not process payments, modify customer orders, initiate refunds, or access actual Blue Nile customer data. Complex customer inquiries will be directed to human customer service representatives.

The current synthetic order dataset supports order verification and lookup only. Additional attributes, such as shipping status and return status, will be required to demonstrate full order and return tracking. Azure OpenAI and Azure AI Search are planned integrations rather than completed components at this stage.

## Getting Started with the Frontend
1. Navigate to the frontend directory: cd frontend/blue-nile-poc
2. Install the required dependencies: npm install
3. Start the development server: npm run dev
4. Open http://localhost:3000 in your browser.

## Getting Started with the Backend
1. Navigate to the backend directory: cd backend
2. Activate the virtual environment: source .venv/bin/activate
3. Install the required dependencies: pip install -r requirements.txt
4. Start the FastAPI server: python -m uvicorn main:app --reload --port 8000
5. Open http://localhost:8000/docs to view and test the API endpoints.

## Running the Full Application
Run both the frontend and backend servers simultaneously in separate terminal windows. Access the Blue Nile website at http://localhost:3000 to interact with the chatbot.

## Application Architectural Diagram

The architecture integrates a Next.js frontend, FastAPI backend, Microsoft Azure RAG pipeline, and an independent read-only order management system.


## System Architecture

The Blue Nile AI Personal Jeweler is a proof-of-concept
application that integrates a Next.js frontend, a FastAPI
backend, Microsoft Azure RAG services, and an independent
read-only order management system.

### 1. High-Level Architecture

```mermaid
flowchart TD
    U[Customer] <--> FE

    subgraph Frontend["Presentation Layer"]
        FE["Next.js + TypeScript + Tailwind CSS"]
        FE --- UI[Jewelry Storefront]
        FE --- CHAT[AI Personal Jeweler Chatbot]
    end

    FE <-->|REST API / JSON| API

    subgraph Backend["Application Layer - FastAPI"]
        API["POST /api/chat"]
        API --> VALID[Request Validation]
        VALID --> ROUTER[Intent Detection and Routing]
        ROUTER -->|Order or Return Inquiry| ORDER
        ROUTER -->|General Inquiry| RAG
    end

    subgraph OMS["Order Management System"]
        ORDER[Order Number Verification]
        ORDER --> LOOKUP[Read-Only Order Lookup]
        LOOKUP --> DB[(Synthetic Orders JSON)]
        DB --> STATUS[Order or Return Status]
    end

    subgraph RAGPipeline["RAG Pipeline"]
        RAG[Query Processing]
        RAG --> FILTER[Budget and Category Filtering]
        FILTER --> EMBED[Query Embedding]
        EMBED --> SEARCH[Hybrid Search]
        SEARCH --> CONTEXT[Retrieved Context]
        CONTEXT --> PROMPT[Prompt Construction]
        PROMPT --> LLM[Response Generation]
    end

    subgraph Azure["Microsoft Azure"]
        EM["text-embedding-3-small"]
        AIS[(Azure AI Search)]
        GPT["GPT-4.1 mini"]
    end

    EMBED <--> EM
    SEARCH <--> AIS
    LLM <--> GPT

    STATUS --> RESPONSE[API Response]
    LLM --> RESPONSE
    RESPONSE --> CHAT

    classDef frontend fill:#1e293b,color:#fff,stroke:#334155
    classDef backend fill:#0f766e,color:#fff,stroke:#115e59
    classDef azure fill:#0078d4,color:#fff,stroke:#005a9e
    classDef orders fill:#b45309,color:#fff,stroke:#92400e

    class FE,UI,CHAT frontend
    class API,VALID,ROUTER,RESPONSE backend
    class EM,AIS,GPT azure
    class ORDER,LOOKUP,DB,STATUS orders
```

### 2. Knowledge Base and Data Ingestion

The knowledge base contains 35 documents consisting of
product information, frequently asked questions, and
company policies.

Synthetic customer orders are excluded from the RAG
knowledge base.

```mermaid
flowchart TD
    subgraph Data["Data Sources"]
        P["products.json - 15 products"]
        F["faqs.json - 10 FAQs"]
        PO["policies.json - 10 policies"]
    end

    P --> INGEST
    F --> INGEST
    PO --> INGEST

    INGEST["ingest_data.py"]
    INGEST --> PREP[Document Preparation]
    PREP --> EMBED["embeddings.py"]

    subgraph Azure["Microsoft Azure"]
        MODEL["text-embedding-3-small"]
        VECTOR["1536-Dimensional Embeddings"]
        INDEX[("Azure AI Search Index")]
    end

    EMBED --> MODEL
    MODEL --> VECTOR
    VECTOR --> INDEX
    PREP -->|Text and Metadata| INDEX

    INDEX --> RAG["rag.py"]

    classDef azure fill:#0078d4,color:#fff,stroke:#005a9e
    classDef data fill:#1e293b,color:#fff,stroke:#334155

    class MODEL,VECTOR,INDEX azure
    class P,F,PO data
```

### 3. RAG Workflow

The RAG pipeline retrieves relevant information from
Azure AI Search and provides it to GPT-4.1 mini to
generate grounded responses.

```mermaid
flowchart LR
    Q[Customer Question]
    Q --> F[Query Filtering]
    F --> E[Query Embedding]
    E --> S[Hybrid Search]
    S --> D[Top 5 Documents]
    D --> P[Prompt and Context]
    P --> L[GPT-4.1 mini]
    L --> R[Grounded Response]
```

The retrieval process combines:

- Keyword-based search
- Vector similarity search
- Product category filtering
- Product budget filtering
- HNSW vector indexing
- Cosine similarity
- Top 5 document retrieval

### 4. Order Management Workflow

Order and return inquiries are processed independently
from the RAG pipeline. The LLM does not have direct
access to the synthetic customer order database.

```mermaid
flowchart TD
    A[Customer Order Inquiry]
    A --> B{Order Number Provided?}

    B -->|No| C[Request Order Number]
    C --> D[Customer Provides Order Number]
    B -->|Yes| E[Read-Only Order Lookup]
    D --> E

    E --> F[(Synthetic Orders JSON)]
    F --> G{Valid Order Number?}

    G -->|No| H[Display Error Message]
    H --> C

    G -->|Yes| I{Inquiry Type}

    I -->|Order Status| J[Return Order Status]
    I -->|Return Status| K[Return Return Status]

    J --> L[Display Response]
    K --> L
```

### 5. Responsible AI and Data Governance

| Control | Implementation |
|---|---|
| Data Privacy | Synthetic customer data |
| Data Separation | Order records excluded from RAG |
| Order Verification | Order number verification |
| Access Control | Read-only order management |
| Grounding | Retrieved knowledge base context |
| Hallucination Mitigation | System prompts and retrieval |
| Budget Compliance | Structured Azure AI Search filters |
| Transparency | AI and proof-of-concept disclosure |
| Credential Management | Environment variables |
| Error Handling | Graceful fallback responses |
| Monitoring | Python logging and retrieved source tracking |

### 6. Technology Stack

| Component | Technology |
|---|---|
| Frontend | Next.js, TypeScript, Tailwind CSS |
| Backend | Python, FastAPI, Pydantic |
| AI Platform | Microsoft Foundry |
| Generative AI Model | GPT-4.1 mini |
| Embedding Model | text-embedding-3-small |
| Embedding Dimensions | 1536 |
| Search Engine | Azure AI Search |
| Retrieval Method | Hybrid RAG |
| Vector Algorithm | HNSW |
| Similarity Metric | Cosine similarity |
| Data Storage | JSON and Azure AI Search |
| API Communication | REST API / JSON |
| Monitoring | Python logging |
| Development Environment | VS Code |

### 7. Architecture Summary

| Metric | Value |
|---|---|
| Product Records | 15 |
| FAQ Records | 10 |
| Policy Records | 10 |
| Total Indexed Documents | 35 |
| Synthetic Customer Orders | 15 |
| Retrieved Documents per Query | Up to 5 |
| Functional and Responsible AI Tests | 39 |
| Tests Passed | 39 |
| Test Pass Rate | 100% |
| Development Status | Functional Proof of Concept |

### 8. Recommendations and Next Steps

- Implement persistent conversation memory.
- Strengthen Responsible AI and data governance controls.
- Implement secure customer authentication.
- Establish a human escalation mechanism.
- Expand and regularly update the knowledge base.
- Conduct a pilot with customer service representatives.
- Evaluate accuracy, response time, cost, and satisfaction.
- Develop a phased production deployment strategy.

### 9. Current Limitations

- The frontend and backend run locally.
- Order verification uses synthetic data and order numbers only.
- Persistent conversation memory is not implemented.
- Prompt-based guardrails do not guarantee hallucination prevention.
- Human escalation is not fully integrated.
- Production authentication and automated monitoring are required.

This application is an educational proof of concept and
is not affiliated with the official Blue Nile website.
```
