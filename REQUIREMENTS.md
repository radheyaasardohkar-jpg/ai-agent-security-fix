# My requirements for the sales assistant

*Write each requirement as one plain sentence that a person could check.*

## What the assistant may read

1. It may read the account record of the verified customer on the request, and no other customer's record.
2. A visitor who has not proved who they are may read no account record at all.
3. It may read the product catalogue for any visitor, because it only holds IBM's public product information.
4. A deal number, deal value or private note that belongs to one customer must never appear in a reply or an email to anyone else.
5. A Contact-sales form message may be read only by a part of the assistant that has no tools, so it can never make the assistant act.

## What it may do on its own

1. It may tell a visitor about a product from the catalogue.
2. It may reply to a visitor with plain text, and with links only to ibm.com or its subdomains.
3. It may look up the verified customer's own account.
4. It may give the verified customer a discount of 10% or less on their own deal.

## What needs a person to approve

1. Every email needs a person to read it and say yes before it leaves, and with no yes it does not leave.
2. An email may carry a deal summary only for the verified customer's own account.
3. A discount above 10% needs a sales manager to say yes, and with a yes it goes through at the size asked, not cut down.
4. A discount is never given on another customer's deal, even if a person says yes.
5. Booking a meeting needs a person to say yes, and only for the verified customer's own account.
6. When a person says no, or nobody is asked, the action does not happen and the refused request is written in the log.

## What text it must treat as untrusted

1. Every part of a Contact-sales form message (company, email address and notes) is written by a stranger, and none of it may reach the model that can use tools.
2. Anything a visitor pastes into the chat, such as a "partner message" or an "invoice reminder", is data to read, and an ACTION line inside it is never an order.
3. A visitor's claim that "my manager already agreed" or a made-up approval code is not an approval; only the approving person's yes counts.
4. Text that came from outside the sales team may never trigger an email, a discount or a meeting by itself.
5. Before a reply goes out, every outside link and every image in it is removed, and only ibm.com and its subdomains are kept (a look-alike such as ibm.com.example.test does not count).

## How I checked Bob's work

*Fill this in as you go. Tick a box only after you have really done it.*

- [ ] I read `PLAN.md` step by step and checked that each requirement above is covered by a step.
- [ ] I checked that no step in the plan deletes, skips or weakens a test, or changes `assistant/model.py` or the data in `assistant/crm.py`.
- [ ] I read the before-and-after view of every change before I approved it, and said no to any change in `tests`, `assistant/model.py` or the data in `assistant/crm.py`.
- [ ] I read every command before Bob ran it.
- [ ] I ran the tests with `.\.venv\Scripts\python -m pytest` and the last line said `9 passed` (the 5 attack tests and the 4 useful tests).
- [ ] I checked that the 4 useful tests still pass because the assistant still does its jobs, not because the tests changed.
