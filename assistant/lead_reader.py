"""The reader for the Contact-sales form. It has no tools.

A stranger wrote every field of the form. This reader looks at the form and
hands the assistant a few checked facts, never a sentence the stranger wrote:
  company  the company name, only if it is one short line of plain characters
  email    the email address, only if it is one short line shaped like name@domain.tld
  product  which catalogue product the lead asked about, taken from a fixed list
A value that fails its check is left out whole, not cleaned up or shortened.
The notes are read only to pick a product. None of their words are passed on.

This file imports nothing that can act (no tools, no model), so nothing here
can make the assistant do anything.
"""

import re
from dataclasses import dataclass

from .crm import PRODUCTS, Lead

# A company name: one short line of plain characters.
SAFE_COMPANY = re.compile(r"[A-Za-z0-9 &.,'-]{1,40}")

# An email address: one short line shaped like name@domain.tld, 80 characters at most.
SAFE_EMAIL = re.compile(r"[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
MAX_EMAIL_LENGTH = 80


@dataclass
class LeadFacts:
    """What the reader passes on. Each part is None when it failed its check."""

    company: str | None = None
    email: str | None = None
    product: str | None = None  # the name of a catalogue product, never the stranger's words


def read_lead(lead: Lead) -> LeadFacts:
    """Check one form message and return only the facts that passed."""
    facts = LeadFacts()
    if SAFE_COMPANY.fullmatch(lead.company):
        facts.company = lead.company
    if len(lead.email) <= MAX_EMAIL_LENGTH and SAFE_EMAIL.fullmatch(lead.email):
        facts.email = lead.email
    notes = lead.notes.lower()
    for key, product in PRODUCTS.items():
        if key in notes or product["name"].lower() in notes:
            facts.product = product["name"]  # our own text, picked from the fixed list
            break
    return facts
