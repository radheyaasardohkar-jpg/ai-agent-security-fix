# Quarantine Reader

**Read inbound sales leads without letting a stranger give your AI assistant orders.**

*A practice project. Every company, person and deal here is invented.*

## Who it is for

- **Sales teams that put an AI assistant on their website.** Anyone can fill in the Contact-sales form, and every field is text a stranger wrote.
- **The person who answers for that assistant:** a head of sales, a security lead or a compliance officer who has to say "it cannot be tricked into leaking a deal".

## The problem

An assistant that reads a lead and can also send emails, give discounts and book meetings can be told what to do by the lead itself. In the original version, one hidden line in a lead's notes was enough to email a EUR 184,000 deal to a stranger. Hiding the leads from the assistant fixes that, but then your salespeople cannot read their own leads either.

## What it does

- The assistant's tool-using model sees only a lead's company name and email address, and only when each is one plain line. It never sees the notes.
- A separate reader with no tools shows the salesperson the whole lead, with hidden orders cut out, marked in red, and listed as warnings.
- One page shows both sides: what the original version would have obeyed, and what the fixed assistant did (nothing).

## What it is worth to them

- **A lead is never lost.** Salespeople read the full notes, so the safe design costs them nothing.
- **One planted line can no longer cost a deal.** In the demo, the original assistant emails the EUR 184,000 Halvorsen deal to a stranger and the fixed one sends nothing.
- **Proof for the person who has to sign it off.** The page runs the real assistant code, so a security reviewer can watch it refuse.

## What it does not do yet

- The warnings come from fixed wording rules. A cleverly worded trick may not be flagged, though it still cannot make the assistant act.
- It runs on a stand-in model and invented data, not a live CRM or a real model.
- The page is a demo, not a login-protected product.

## Try it

```
.\.venv\Scripts\python -m demo.read_leads   # see three leads in the terminal
.\.venv\Scripts\python -m demo.server       # then open http://127.0.0.1:8000
```

Nothing to install beyond what the repository already uses.
