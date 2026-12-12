
from pydantic import BaseModel, Field
from typing import Literal


# ==========================================
# PRODUCT SCHEMA
# ==========================================

class Product(BaseModel):

    id: str
    name: str
    category: str
    price: float = Field(ge=0)
    description: str


# ==========================================
# FAQ SCHEMA
# ==========================================

class FAQ(BaseModel):

    id: str
    question: str
    answer: str


# ==========================================
# POLICY SCHEMA
# ==========================================

class Policy(BaseModel):

    id: str
    title: str
    category: str
    description: str


# ==========================================
# ORDER SCHEMA
# ==========================================

class Order(BaseModel):

    name: str
    order_number: str
    order_status: str
    return_status: str


# ==========================================
# ORDER LOOKUP REQUEST SCHEMA
# ==========================================

class OrderLookupRequest(BaseModel):

    order_number: str = Field(
        min_length=1,
        max_length=50
    )


# ==========================================
# ORDER LOOKUP RESPONSE SCHEMA
# ==========================================

class OrderLookupResponse(BaseModel):

    order_number: str
    order_status: str
    return_status: str


# ==========================================
# CHAT REQUEST SCHEMA
# ==========================================

class ChatRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=2000
    )

    pending_intent: Literal[
        "order_status",
        "return_status"
    ] | None = None


# ==========================================
# CHAT RESPONSE SCHEMA
# ==========================================

class ChatResponse(BaseModel):

    response: str

    pending_intent: Literal[
        "order_status",
        "return_status"
    ] | None = None

    escalate: bool = False


# ==========================================
# GOVERNANCE INPUT RESULT SCHEMA
# ==========================================

class GovernanceInputResult(BaseModel):

    allowed: bool
    response: str | None = None
    escalate: bool = False


# ==========================================
# GOVERNANCE OUTPUT RESULT SCHEMA
# ==========================================

class GovernanceOutputResult(BaseModel):

    response: str
    escalate: bool = False
