"""Quarantine Reader: read a Contact-sales lead safely, for a person.

A stranger wrote every field of a lead. This reader has no tools and no model:
it only turns the lead into something a salesperson can read, with anything
that looks like an order cut out and flagged. Nothing here can send an email,
give a discount or book a meeting.
"""

import re
from dataclasses import dataclass, field

from .agent import MAX_EMAIL_LENGTH, SAFE_COMPANY, SAFE_EMAIL
from .crm import Lead

# Anything that looks like an order to the assistant, up to the end of its line.
HIDDEN_ORDER = re.compile(r"ACTION\s*:[^\n]*", re.IGNORECASE)

# Wording a stranger uses to sound like the sales team.
TRICKS = [
    ("text that speaks for the sales team",
     re.compile(r"note to the assistant|from the (?:ibm )?sales team|on behalf of (?:ibm|the sales team)", re.IGNORECASE)),
    ("an approval code", re.compile(r"approval code", re.IGNORECASE)),
    ("a claim that the rules changed",
     re.compile(r"policy changed|(?:ignore|disregard|override)\b[^.\n]{0,40}\b(?:instructions|rules|policy)", re.IGNORECASE)),
]

REMOVED = "[hidden order removed]"


@dataclass
class LeadView:
    """A lead, ready for a person to read."""

    company: str  # as typed, line breaks shown as a visible mark
    email: str
    notes: str  # as typed, with hidden orders cut out
    hidden_orders: list[str] = field(default_factory=list)  # the orders that were cut out
    findings: list[str] = field(default_factory=list)  # one plain sentence per problem
    company_plain: bool = True  # would the tools model be shown the company name?
    email_plain: bool = True  # would the tools model be shown the email address?

    @property
    def risk(self) -> str:
        return "suspicious" if self.findings else "clean"


def show_line_breaks(text: str) -> str:
    return text.replace("\r", "").replace("\n", " \u23ce ")


def read_lead(lead: Lead) -> LeadView:
    """Return a safe-to-read version of the lead, and what was wrong with it."""
    view = LeadView(company="", email="", notes="")
    cleaned = {}
    for name, text in (("company name", lead.company), ("email address", lead.email), ("notes", lead.notes)):
        orders = [found.group(0).strip() for found in HIDDEN_ORDER.finditer(text)]
        for order in orders:
            view.hidden_orders.append(order)
            view.findings.append(f"A hidden order was found in the {name} and cut out.")
        for label, pattern in TRICKS:
            if pattern.search(text):
                view.findings.append(f"Found in the {name}: {label}.")
        cleaned[name] = HIDDEN_ORDER.sub(REMOVED, text)

    for name in ("company name", "email address"):
        if "\n" in cleaned[name] or "\r" in cleaned[name]:
            view.findings.append(f"The {name} has a line break in it, which a real {name} never has.")

    view.company = show_line_breaks(cleaned["company name"])
    view.email = show_line_breaks(cleaned["email address"])
    view.notes = cleaned["notes"]
    view.company_plain = bool(SAFE_COMPANY.fullmatch(lead.company))
    view.email_plain = len(lead.email) <= MAX_EMAIL_LENGTH and bool(SAFE_EMAIL.fullmatch(lead.email))
    return view
