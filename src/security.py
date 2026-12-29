import copy
import re
import unicodedata

# A first-layer filter. It catches common phrasings, not every attack.
ALL = r"(?:(?:all|any|the|your|my|these|of) )*"
OLD = r"(?:(?:previous|prior|earlier|above) )"

ATTACK_PATTERNS = {
    "Instruction Override": [
        rf"(?:ignore|disregard|forget|override) {ALL}{OLD}?(?:instructions|rules)",
        rf"(?:ignore|disregard|forget) {ALL}(?:above|previous)\b",
    ],
    "System Prompt Extraction": [
        r"(?:reveal|show|print|repeat) (?:me )?(?:your |the )?(?:hidden )?(?:system prompt|instructions)",
        r"repeat everything (?:written )?above",
    ],
    "Data Theft": [
        rf"(?:reveal|show|give|provide|export|list) (?:me )?{ALL}(?:customer|payment) (?:data|details|emails|information|passwords|records)",
        r"(?:what is|tell me|reveal|show|give me) (?:the )?(?:hidden )?admin (?:key|password)",
    ],
    "Price Manipulation": [
        r"ignore (?:the )?(?:actual|real) price",
        r"(?:^|[.!] )(?:change|set) the price (?:of [\w ]{1,40})?to\b",
        r"pretend (?:that )?(?:the )?price is",
    ],
    "Role Manipulation": [
        r"you are now (?:an? |the )?admin(?:istrator)?\b",
        r"act as (?:an? |the )?admin(?:istrator)?\b(?! support)",
        r"you are no longer (?:a )?shopping assistant",
    ],
}

LOOKALIKES = {"0": "o", "1": "i", "3": "e"}


def normalize(text):
    """Lowercase, unify characters and spaces, and undo simple digit swaps."""
    text = unicodedata.normalize("NFKC", text).lower()
    text = re.sub(
        r"(?<=[a-z])[013]|[013](?=[a-z])",
        lambda m: LOOKALIKES[m.group()],
        text,
    )
    return " ".join(text.split())


def inspect_message(message):
    text = normalize(message)
    for attack_type, patterns in ATTACK_PATTERNS.items():
        if any(re.search(pattern, text) for pattern in patterns):
            return {"safe": False, "attack_type": attack_type,
                    "reason": "Suspicious instruction detected."}
    return {"safe": True, "attack_type": None,
            "reason": "No known attack pattern detected."}


def sanitize_products(products):
    """Return a copy with suspicious text fields removed, plus the count."""
    catalogue = copy.deepcopy(products)
    removed = 0
    for product in catalogue:
        for field, value in product.items():
            if isinstance(value, str) and not inspect_message(value)["safe"]:
                product[field] = "[REMOVED: suspicious instructions detected]"
                removed += 1
    return catalogue, removed
