
import logging
import re

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Literal

from products import get_all_products, search_products
from orders import find_order
from faqs import get_all_faqs, search_faqs
from policies import get_all_policies, search_policies
from rag import rag_query

from governance import (
    check_input,
    check_output,
    log_event,
    ESCALATION_MESSAGE
)

from schemas import (
    Product,
    FAQ,
    Policy,
    OrderLookupRequest,
    OrderLookupResponse,
    ChatRequest,
    ChatResponse
)


# ==========================================
# LOGGING CONFIGURATION
# ==========================================

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

app = FastAPI(
    title="Blue Nile AI Personal Jeweler API",
    description=(
        "RAG-powered API for product recommendations, "
        "FAQs, policies, and read-only order lookup "
        "with Responsible AI and governance controls."
    ),
    version="3.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://blue-nile-proof-of-concept-nd76fqsvx-bdiallo10.vercel.app",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


# ==========================================
# HOME AND HEALTH ENDPOINTS
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Blue Nile Backend is Running"
    }


@app.get("/api/health")
def health():

    return {"status": "healthy"}


# ==========================================
# PRODUCT ENDPOINTS
# ==========================================

@app.get("/api/products", response_model=list[Product])
def list_products(
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None
):

    return search_products(
        category=category,
        min_price=min_price,
        max_price=max_price
    )


@app.get(
    "/api/products/{product_id}",
    response_model=Product
)
def get_product(product_id: str):

    products = get_all_products()

    for product in products:

        if product.id.upper() == product_id.upper():

            return product

    raise HTTPException(
        status_code=404,
        detail="Product not found."
    )


# ==========================================
# FAQ ENDPOINTS
# ==========================================

@app.get("/api/faqs", response_model=list[FAQ])
def list_faqs(keyword: str | None = None):

    if keyword:

        return search_faqs(keyword)

    return get_all_faqs()


# ==========================================
# POLICY ENDPOINTS
# ==========================================

@app.get("/api/policies", response_model=list[Policy])
def list_policies(keyword: str | None = None):

    if keyword:

        return search_policies(keyword)

    return get_all_policies()


# ==========================================
# READ-ONLY ORDER LOOKUP ENDPOINT
# ==========================================

@app.post(
    "/api/orders/lookup",
    response_model=OrderLookupResponse
)
def lookup_order(request: OrderLookupRequest):

    order_number = request.order_number.strip().upper()

    # Validate order number format
    if not re.fullmatch(r"ORD\d+", order_number):

        log_event("invalid_order_lookup")

        raise HTTPException(
            status_code=400,
            detail="Invalid order number format."
        )

    order = find_order(order_number)

    if not order:

        log_event("order_lookup_failed")

        raise HTTPException(
            status_code=404,
            detail=(
                "The order number you provided is incorrect "
                "or does not exist. Please try again."
            )
        )

    log_event("order_lookup_successful")

    # Return only approved order information.
    # Do not expose customer names or other personal data.

    return OrderLookupResponse(
        order_number=order.order_number,
        order_status=order.order_status,
        return_status=order.return_status
    )


# ==========================================
# BUDGET EXTRACTION
# ==========================================

def extract_budget(message: str) -> float | None:

    message = message.lower()

    match = re.search(
        r"(?:under|below|up to|budget of|maximum|max)"
        r"\s*\$?\s*(\d[\d,]*(?:\.\d+)?)",
        message
    )

    if not match:

        match = re.search(
            r"\$\s*(\d[\d,]*(?:\.\d+)?)",
            message
        )

    if match:

        return float(
            match.group(1).replace(",", "")
        )

    return None


# ==========================================
# PRODUCT CATEGORY EXTRACTION
# ==========================================

def extract_category(message: str) -> str | None:

    message = message.lower()

    if re.search(r"\brings?\b", message):

        return "Rings"

    if re.search(r"\bnecklaces?\b", message):

        return "Necklaces"

    if re.search(r"\bearrings?\b", message):

        return "Earrings"

    return None


# ==========================================
# BUILD AZURE AI SEARCH FILTER
# ==========================================

def build_search_filter(message: str) -> str | None:

    message = message.lower()

    category = extract_category(message)
    budget = extract_budget(message)

    shopping_keywords = [
        "recommend",
        "show me",
        "looking for",
        "find",
        "buy",
        "budget",
        "under",
        "below",
        "afford",
        "up to",
        "do you have",
        "what do you have"
    ]

    is_shopping = any(
        keyword in message
        for keyword in shopping_keywords
    )

    if not is_shopping:

        return None

    filters = ["document_type eq 'product'"]

    # --------------------------------------
    # FILTER BY PRODUCT CATEGORY
    # --------------------------------------

    if category:

        categories = {
            product.category
            for product in get_all_products()
            if (
                product.category.lower().rstrip("s")
                == category.lower().rstrip("s")
            )
        }

        if categories:

            category_filters = [
                "category eq '" + value.replace("'", "''") + "'"
                for value in sorted(categories)
            ]

            filters.append(
                "(" + " or ".join(category_filters) + ")"
            )

        else:

            filters.append(
                f"category eq '{category}'"
            )

    # --------------------------------------
    # FILTER BY MAXIMUM BUDGET
    # --------------------------------------

    if budget is not None:

        filters.append(
            f"price le {budget}"
        )

    return " and ".join(filters)


# ==========================================
# ORDER NUMBER EXTRACTION
# ==========================================

def extract_order_number(message: str) -> str | None:

    match = re.search(
        r"\bORD\d+\b",
        message,
        re.IGNORECASE
    )

    if match:

        return match.group().upper()

    return None


# ==========================================
# ORDER INTENT DETECTION
# ==========================================

def detect_order_intent(
    message: str
) -> Literal["order_status", "return_status"] | None:

    message = message.lower()

    return_keywords = [
        "return status",
        "refund status",
        "track my return",
        "where is my refund",
        "where is my return",
        "check my return",
        "check my refund",
        "status of my return",
        "status of my refund"
    ]

    order_keywords = [
        "track my order",
        "order status",
        "where is my order",
        "find my order",
        "order tracking",
        "check my order",
        "status of my order",
        "has my order shipped",
        "when will my order arrive"
    ]

    if any(
        keyword in message
        for keyword in return_keywords
    ):

        return "return_status"

    if any(
        keyword in message
        for keyword in order_keywords
    ):

        return "order_status"

    return None


# ==========================================
# HANDLE ORDER AND RETURN STATUS
# ==========================================

def handle_order_status(
    order_number: str,
    intent: Literal["order_status", "return_status"]
) -> ChatResponse:

    order = find_order(order_number)

    if not order:

        log_event("chat_order_lookup_failed")

        return ChatResponse(
            response=(
                "The order number you provided is incorrect "
                "or does not exist. Please check your order "
                "number and try again."
            ),
            pending_intent=intent,
            escalate=False
        )

    # --------------------------------------
    # RETURN STATUS
    # --------------------------------------

    if intent == "return_status":

        reply = (
            f"Your return status for order "
            f"{order.order_number} is: "
            f"{order.return_status}."
        )

    # --------------------------------------
    # ORDER STATUS
    # --------------------------------------

    else:

        reply = (
            f"Your order {order.order_number} "
            f"has the following status: "
            f"{order.order_status}."
        )

    log_event("chat_order_lookup_successful")

    # --------------------------------------
    # OUTPUT GOVERNANCE
    # --------------------------------------

    screened = check_output(reply)

    return ChatResponse(
        response=screened["response"],
        pending_intent=None,
        escalate=screened["escalate"]
    )


# ==========================================
# CHATBOT ENDPOINT
# ==========================================

@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    original_message = request.message.strip()
    message = original_message.lower()

    # --------------------------------------
    # STEP 1: INPUT GOVERNANCE
    # --------------------------------------

    decision = check_input(original_message)

    if not decision["allowed"]:

        return ChatResponse(
            response=decision["response"],
            pending_intent=(
                None
                if decision["escalate"]
                else request.pending_intent
            ),
            escalate=decision["escalate"]
        )

    # --------------------------------------
    # STEP 2: CANCEL ORDER LOOKUP
    # --------------------------------------

    if request.pending_intent and message in [
        "cancel",
        "never mind",
        "nevermind",
        "stop"
    ]:

        log_event("order_lookup_cancelled")

        return ChatResponse(
            response=(
                "Order lookup cancelled. "
                "How else can I assist you?"
            ),
            pending_intent=None,
            escalate=False
        )

    # --------------------------------------
    # STEP 3: ORDER AND RETURN STATUS
    # --------------------------------------

    intent = detect_order_intent(message)

    if intent:

        order_number = extract_order_number(
            original_message
        )

        if order_number:

            return handle_order_status(
                order_number,
                intent
            )

        if intent == "return_status":

            reply = (
                "I can help you check your return status. "
                "Could you please provide your order number?"
            )

        else:

            reply = (
                "I can help you check your order status. "
                "Could you please provide your order number?"
            )

        return ChatResponse(
            response=reply,
            pending_intent=intent,
            escalate=False
        )

    # --------------------------------------
    # STEP 4: CUSTOMER PROVIDES ORDER NUMBER
    # --------------------------------------

    if request.pending_intent:

        order_number = extract_order_number(
            original_message
        )

        if not order_number:

            log_event("invalid_order_number")

            return ChatResponse(
                response=(
                    "The order number you provided is incorrect. "
                    "Please enter a valid order number, "
                    "such as ORD1001, or type cancel to exit."
                ),
                pending_intent=request.pending_intent,
                escalate=False
            )

        return handle_order_status(
            order_number,
            request.pending_intent
        )

    # --------------------------------------
    # STEP 5: KEEP ORDER NUMBERS OUT OF RAG
    # --------------------------------------

    if extract_order_number(original_message):

        return ChatResponse(
            response=(
                "Would you like to check your order status "
                "or return status?"
            ),
            pending_intent=None,
            escalate=False
        )

    # --------------------------------------
    # STEP 6: GREETINGS AND AI TRANSPARENCY
    # --------------------------------------

    if message.rstrip("!?.") in [
        "hi",
        "hello",
        "hey",
        "good morning",
        "good afternoon",
        "good evening"
    ]:

        return ChatResponse(
            response=(
                "Welcome! I'm your AI Personal Jeweler "
                "for this Blue Nile educational proof of concept. "
                "I can help you find jewelry within your budget, "
                "answer questions about products and policies, "
                "and check synthetic order or return statuses. "
                "How can I assist you today?"
            ),
            pending_intent=None,
            escalate=False
        )

    # --------------------------------------
    # STEP 7: RAG-POWERED CUSTOMER INQUIRIES
    # --------------------------------------

    try:

        # Build product search filters
        search_filter = build_search_filter(message)

        # Execute RAG pipeline
        result = rag_query(
            question=original_message,
            search_filter=search_filter
        )

        # ----------------------------------
        # AUDIT LOGGING
        # ----------------------------------

        logger.info(
            "Retrieved sources: %s",
            [
                source["id"]
                for source in result["sources"]
            ]
        )

        # ----------------------------------
        # STEP 8: OUTPUT GOVERNANCE
        # ----------------------------------

        screened = check_output(
            result["response"]
        )

        # ----------------------------------
        # STEP 9: RETURN FINAL RESPONSE
        # ----------------------------------

        return ChatResponse(
            response=screened["response"],
            pending_intent=None,
            escalate=screened["escalate"]
        )

    # --------------------------------------
    # STEP 10: ERROR HANDLING AND ESCALATION
    # --------------------------------------

    except Exception as error:

        logger.error(
            "RAG request failed: %s",
            type(error).__name__
        )

        log_event("rag_request_failed")

        return ChatResponse(
            response=(
                "I'm sorry, I'm experiencing a temporary "
                "technical issue. Please try again shortly. "
                + ESCALATION_MESSAGE
            ),
            pending_intent=None,
            escalate=True
        )
