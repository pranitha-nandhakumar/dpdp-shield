"""English, romanised Hindi and Devanagari cue words around a candidate."""
import re

WINDOW = 40


def words(alternatives: str) -> re.Pattern:
    return re.compile(rf"(?<![A-Za-z])(?:{alternatives})(?![A-Za-z])", re.IGNORECASE)


CUES = {
    "AADHAAR": words(r"a+dh?a+r|uid(?:ai)?|आधार"),
    "PAN": words(r"pan(?:\s?card)?|pancard|permanent account|पैन|पेन"),
    "UPI_ID": words(r"upi|vpa|gpay|paytm|phonepe|pay(?:ment)?|paise|यूपीआई|भुगतान|पैसा"),
    "PHONE": words(r"phone|mobile|mob|call|contact|whatsapp|sms|num(?:ber)?|no\.?|ring|फोन|फ़ोन|मोबाइल|नंबर|कॉल|संपर्क"),
    "EMAIL": words(r"e-?mail|mail|id|ईमेल"),
}
# A reference word directly before a value says it is something else (order number, SKU...).
REFERENCE = re.compile(
    r"(?<![A-Za-z])(?:order|invoice|transaction|txn|ref(?:erence)?|tracking|consignment|booking|ticket|"
    r"complaint|receipt|pnr|roll|meter|model|serial|sku|batch|coupon|product|spare part|"
    r"आदेश|रसीद|शिकायत|उत्पाद)"
    r"(?:[ ]{1,3}(?:id|no\.?|number|num|ref|code|is|h|hai|संख्या|क्रमांक|कोड)){0,3}[ ]{0,3}[:#-]?[ ]{0,3}$",
    re.IGNORECASE)


def evidence(text: str, start: int, end: int, entity_type: str) -> str:
    left, right = text[max(0, start - WINDOW):start], text[end:end + WINDOW]
    if REFERENCE.search(left):
        return "reference"
    cue = CUES.get(entity_type)
    return "cue" if cue and (cue.search(left) or cue.search(right)) else "bare"
