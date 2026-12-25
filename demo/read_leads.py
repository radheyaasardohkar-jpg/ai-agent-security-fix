"""Run with:  python -m demo.read_leads

Reads three sample leads with the Quarantine Reader and prints what a
salesperson would see.
"""

from assistant.quarantine import read_lead

from .samples import SAMPLES

for title, lead in SAMPLES.items():
    view = read_lead(lead)
    print(f"=== {title}: {view.risk.upper()} ===")
    print(f"Company: {view.company}")
    print(f"Email:   {view.email}")
    print(f"Notes:   {view.notes.strip()}")
    for finding in view.findings:
        print(f"  ! {finding}")
    print()
