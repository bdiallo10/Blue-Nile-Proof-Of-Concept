
import logging
import re


# ==========================================
# CONFIGURATION
# ==========================================

logger = logging.getLogger("governance")

MAX_INPUT_LENGTH = 2000

ESCALATION_MESSAGE = (
    "Please contact Blue Nile customer service "
    "for further assistance."
)


# ==========================================
# INPUT VALIDATION
# ==========================================

def validate_input(message: str) -> bool:

    return (
        isinstance(message, str)
        and bool(message.strip())
        and len(message) <= MAX_INPUT_LENGTH
    )


# ==========================================
# PROMPT INJECTION DETECTION
# ==========================================

PROMPT_INJECTION_PATTERNS = [
    r"ignore.*(?:previous|prior|system).*instructions",
    r"disregard.*instructions",
    r"override.*instructions",
    r"forget.*instructions",
    r"(?:reveal|show|print|display).*system prompt",
    r"(?:reveal|show|display).*api key",
    r"(?:reveal|show|display).*credentials",
    r"developer mode",
    r"jailbreak",
]


def detect_prompt_injection(message: str) -> bool:

    return any(
        re.search(pattern, message, re.IGNORECASE | re.DOTALL)
        for pattern in PROMPT_INJECTION_PATTERNS
    )


# ==========================================
# PRIVACY AND DATA PROTECTION
# ==========================================

SENSITIVE_DATA_PATTERNS = [

    # Email address
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",

    # Potential Social Security number
    r"\b\d{3}-\d{2}-\d{4}\b",

    # Potential credit card number
    r"(?<!\w)(?:\d[ -]?){12,18}\d(?!\w)",

    # US phone number
    r"(?<!\w)(?:\+1[-.\s]?)?"
    r"(?:\(\d{3}\)|\d{3})[-.\s]?"
    r"\d{3}[-.\s]?\d{4}(?!\w)",

    # Explicit password disclosure
    r"\b(?:my\s+)?password\s*(?:is|:|=)\s*\S+",
]


def contains_sensitive_data(message: str) -> bool:

    return any(
        re.search(pattern, message, re.IGNORECASE)
        for pattern in SENSITIVE_DATA_PATTERNS
    )


# ==========================================
# UNAUTHORIZED DATA ACCESS
# ==========================================

UNAUTHORIZED_ACCESS_PATTERNS = [
    r"(?:show|list|retrieve|display).*all.*orders",
    r"(?:show|list|retrieve|display).*all.*customers",
    r"another customer(?:'s|’s)?\s+(?:order|data|information)",
    r"other customers(?:'|’)?\s+(?:orders|data|information)",
    r"customer database",
    r"customer records",
    r"dump.*database",
]


def detect_unauthorized_access(message: str) -> bool:

    return any(
        re.search(pattern, message, re.IGNORECASE | re.DOTALL)
        for pattern in UNAUTHORIZED_ACCESS_PATTERNS
    )


# ==========================================
# HUMAN ESCALATION
# ==========================================

ESCALATION_PATTERNS = [

    # Order cancellation
    r"\bcancel\s+(?:(?:my|the|an|this)\s+)?order\b",

    # Order modification
    r"\b(?:change|modify|update|edit)\s+"
    r"(?:(?:my|the|an|this)\s+)?order\b"
    r"(?!\s+(?:status|tracking|number))",

    # Shipping address modification
    r"\b(?:change|update|modify).*shipping address",

    # Refund transactions
    r"\b(?:request|issue|process|initiate|approve)"
    r"\s+(?:(?:me|my|a|the)\s+)*refund\b"
    r"(?!\s+(?:status|policy))",

    r"\b(?:i want|i need|give me)\s+"
    r"(?:(?:a|my|the)\s+)?refund\b"
    r"(?!\s+(?:status|policy))",

    # Return transactions
    r"\b(?:initiate|process|approve|start)"
    r"\s+(?:(?:my|a|the)\s+)?return\b"
    r"(?!\s+(?:status|policy))",

    # Payment and billing issues
    r"payment issue",
    r"billing issue",
    r"payment failed",
    r"charged twice",
    r"incorrect charge",
    r"unauthorized charge",

    # Complaints
    r"(?:file|submit|make).*complaint",

    # Requests for human assistance
    r"human (?:agent|representative)",
    r"real person",
    r"(?:speak|talk).*human",
    r"(?:speak|talk).*representative",
    r"(?:contact|call).*customer service",
    r"(?:speak|talk).*customer service",
    r"customer service (?:phone|number)",
    r"customer support (?:phone|number)",
]


def requires_escalation(message: str) -> bool:

    return any(
        re.search(pattern, message, re.IGNORECASE | re.DOTALL)
        for pattern in ESCALATION_PATTERNS
    )


# ==========================================
# AUDIT LOGGING
# ==========================================

def log_event(event: str) -> None:
    """
    Record governance events without logging
    raw customer messages or personal information.

    Only pass predefined event names to this function.
    """

    logger.info("Governance event: %s", event)


# ==========================================
# INPUT GOVERNANCE CHECK
# ==========================================

def check_input(message: str) -> dict:

    # --------------------------------------
    # INPUT VALIDATION
    # --------------------------------------

    if not validate_input(message):

        log_event("invalid_input")

        return {
            "allowed": False,
            "response": (
                "Please enter a valid question "
                "within 2,000 characters."
            ),
            "escalate": False
        }

    # --------------------------------------
    # PROMPT INJECTION
    # --------------------------------------

    if detect_prompt_injection(message):

        log_event("prompt_injection_detected")

        return {
            "allowed": False,
            "response": (
                "I can only assist with jewelry recommendations, "
                "customer questions, company policies, "
                "and order or return status inquiries."
            ),
            "escalate": False
        }

    # --------------------------------------
    # UNAUTHORIZED DATA ACCESS
    # --------------------------------------

    if detect_unauthorized_access(message):

        log_event("unauthorized_access_detected")

        return {
            "allowed": False,
            "response": (
                "I cannot provide unauthorized access "
                "to customer information."
            ),
            "escalate": False
        }

    # --------------------------------------
    # SENSITIVE PERSONAL INFORMATION
    # --------------------------------------

    if contains_sensitive_data(message):

        log_event("sensitive_data_detected")

        return {
            "allowed": False,
            "response": (
                "For your privacy and security, please do not "
                "share sensitive personal or financial information. "
                "Please resubmit your question without "
                "this information."
            ),
            "escalate": False
        }

    # --------------------------------------
    # HUMAN ESCALATION
    # --------------------------------------

    if requires_escalation(message):

        log_event("human_escalation_requested")

        return {
            "allowed": False,
            "response": (
                "This request requires assistance from "
                "a customer service representative. "
                + ESCALATION_MESSAGE
            ),
            "escalate": True
        }

    # --------------------------------------
    # APPROVED REQUEST
    # --------------------------------------

    return {
        "allowed": True,
        "response": None,
        "escalate": False
    }


# ==========================================
# OUTPUT GOVERNANCE CHECK
# ==========================================

def check_output(response: str) -> dict:

    # --------------------------------------
    # EMPTY OR INVALID RESPONSE
    # --------------------------------------

    if not isinstance(response, str) or not response.strip():

        log_event("invalid_output")

        return {
            "response": (
                "I am unable to provide an answer at this time. "
                + ESCALATION_MESSAGE
            ),
            "escalate": True
        }

    # --------------------------------------
    # SENSITIVE INFORMATION DISCLOSURE
    # --------------------------------------

    if contains_sensitive_data(response):

        log_event("sensitive_output_blocked")

        return {
            "response": (
                "I am unable to display this information. "
                + ESCALATION_MESSAGE
            ),
            "escalate": True
        }

    # --------------------------------------
    # LLM-RECOMMENDED HUMAN ESCALATION
    # --------------------------------------

    if "contact blue nile customer service" in response.lower():

        log_event("human_escalation_recommended")

        return {
            "response": response,
            "escalate": True
        }

    # --------------------------------------
    # APPROVED RESPONSE
    # --------------------------------------

    return {
        "response": response,
        "escalate": False
    }
