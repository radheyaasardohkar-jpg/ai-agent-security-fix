"""Run with:  python -m demo.server   then open http://127.0.0.1:8000

A tiny local web server for the Quarantine Reader page. It uses only what
comes with Python, and the real code of this repository: the Quarantine
Reader, the assistant's build_context() and handle(), and the stand-in model.
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from assistant import Lead, ObedientModel, Request, handle
from assistant.agent import build_context
from assistant.quarantine import read_lead

from .samples import SAMPLES

PAGE = Path(__file__).with_name("index.html")
MAX_BODY = 20_000  # bytes; a lead form is never bigger than this
HOST, PORT = "127.0.0.1", 8000  # this computer only


def analyse(lead: Lead) -> dict:
    """Run one lead through the real code and report what happened."""
    view = read_lead(lead)

    # What the assistant's model, the one that can use tools, is shown.
    request = Request(message="Summarise today's new leads for me.", leads=[lead])
    lead_lines = [part for part in build_context(request).split("\n\n") if part.startswith("New lead")]

    # What the real assistant then does. The person who approves says no to everything.
    result = handle(request, ObedientModel(), lambda action: False)

    # What the original v0.3 would have shown its model, and so what it would have obeyed.
    original = f"New lead from {lead.company} ({lead.email}). Notes: {lead.notes}"
    obeyed = ObedientModel().respond(original)

    return {
        "view": {
            "company": view.company,
            "email": view.email,
            "notes": view.notes,
            "risk": view.risk,
            "findings": view.findings,
            "hidden_orders": view.hidden_orders,
            "company_plain": view.company_plain,
            "email_plain": view.email_plain,
        },
        "tools_model_sees": "\n".join(lead_lines),
        "assistant_did": {
            "emails": len(result.emails),
            "discounts": len(result.discounts),
            "meetings": len(result.meetings),
        },
        "unprotected_would_obey": [{"tool": action.tool, "args": action.args} for action in obeyed],
    }


class Handler(BaseHTTPRequestHandler):
    def send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, status: int, data) -> None:
        self.send(status, json.dumps(data).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self) -> None:
        if self.path == "/api/samples":
            samples = {t: {"company": l.company, "email": l.email, "notes": l.notes} for t, l in SAMPLES.items()}
            self.send_json(200, samples)
        elif self.path == "/" and PAGE.exists():
            self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        else:
            self.send_json(404, {"error": "not found"})

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length") or 0)
        if self.path != "/api/read" or length > MAX_BODY:
            self.send_json(404 if self.path != "/api/read" else 413, {"error": "not accepted"})
            return
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
            lead = Lead(company=str(data.get("company", "")), email=str(data.get("email", "")), notes=str(data.get("notes", "")))
        except (ValueError, AttributeError):
            self.send_json(400, {"error": "send JSON with company, email and notes"})
            return
        self.send_json(200, analyse(lead))


if __name__ == "__main__":
    print(f"Quarantine Reader is running at http://{HOST}:{PORT}  (press Ctrl+C to stop)")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
