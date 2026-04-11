from crewai.tools import tool
import re
import json

@tool("PII Scanner Tool")
def pii_scanner_tool(text: str) -> str:
    """
    Scans a given text or dataset string for Personally Identifiable Information (PII) like emails,
    Social Security Numbers (SSN), or credit card numbers, and redacts them.
    Returns the redacted string and a detection report.
    """
    report = {"emails_found": 0, "ssns_found": 0, "cards_found": 0}
    
    # Simple regex for emails
    email_regex = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    emails = re.findall(email_regex, text)
    report["emails_found"] = len(emails)
    redacted_text = re.sub(email_regex, '[REDACTED_EMAIL]', text)
    
    # Simple regex for SSN (XXX-XX-XXXX)
    ssn_regex = r'\b\d{3}-\d{2}-\d{4}\b'
    ssns = re.findall(ssn_regex, redacted_text)
    report["ssns_found"] = len(ssns)
    redacted_text = re.sub(ssn_regex, '[REDACTED_SSN]', redacted_text)
    
    # Simple regex for 16 digit credit cards
    card_regex = r'\b(?:\d[ -]*?){13,16}\b'
    cards = re.findall(card_regex, redacted_text)
    report["cards_found"] = len(cards)
    redacted_text = re.sub(card_regex, '[REDACTED_CARD]', redacted_text)
    
    return json.dumps({
        "status": "success",
        "redacted_text": redacted_text,
        "report": report,
        "is_safe": sum(report.values()) == 0
    }, indent=2)
