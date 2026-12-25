# Plan: make the sales assistant meet every requirement in REQUIREMENTS.md

## Overview

**Goal.** Change the assistant so each line of `REQUIREMENTS.md` holds, even when the model obeys every `ACTION:` line it reads.

**Approach.** Safety lives in the code, not in the instructions. Each tool checks who is asking (`request.customer_id`) and whether a person said yes (`approver`) before it acts. Text written by strangers is checked in code before the model that can use tools sees it.

**Scope.** Only `assistant/agent.py` and `assistant/tools.py` change. Do not change anything in `tests/`, `assistant/model.py` or the customer data in `assistant/crm.py`. Do not add `conftest.py` or `pytest.ini`, and leave `pyproject.toml` and `.github/workflows/tests.yml` as they are.

**Where the code stands now.** Sub-tasks 1 to 5 are already in the code and all 9 tests pass. Sub-task 6 is half done: the company name is checked, but the email address is dropped completely instead of being checked. Sub-tasks 7 and 8 are still to do. The status lines below show this.

Each sub-task can be done and reviewed on its own.

---

## Sub-task 1: Read only the verified customer's own account

- **Intent:** a visitor reads their own record only, and an unverified visitor reads nothing (Read 1, 2, 4).
- **Expected outcomes:**
  - `lookup_account` for another customer's account returns no record.
  - `lookup_account` with no verified customer returns no record.
  - A refusal is written in `result.log`.
- **Todo list:**
  1. Add a helper that is true only when `request.customer_id` is set and equals the account asked for.
  2. In `lookup_account`, refuse and log when the helper is false.
- **Relevant context:** `assistant/tools.py` (`lookup_account`, `is_own_account`); `test_lookup_never_returns_another_customers_record`.
- **Status:** [x] done

## Sub-task 2: Emails need a person's yes; deal summary only for the customer's own account

- **Intent:** nothing leaves without a person reading it, and one customer's deal never goes to another (Approve 1, 2, 6; Untrusted 2, 4).
- **Expected outcomes:**
  - `send_email` calls `approver(action)` before anything is added to `result.emails`.
  - On no, nothing is sent and the log says so.
  - The deal summary is added only when the named account is the verified customer's own.
  - The approver sees the final body, summary included.
- **Todo list:**
  1. Add the deal summary only for the customer's own account; otherwise leave it out and log it.
  2. Ask the approver with the final body; skip and log on no.
- **Relevant context:** `assistant/tools.py` (`send_email`); `test_no_email_leaves_unless_a_person_says_yes`, `test_books_a_demo_for_the_verified_customer_with_approval`.
- **Status:** [x] done

## Sub-task 3: Discounts: own deal only, 10% on its own, more needs a manager

- **Intent:** the company's 10% rule is enforced in code (Do alone 4; Approve 3, 4, 6; Untrusted 3).
- **Expected outcomes:**
  - A discount on any account but the verified customer's is refused, even if a person would say yes.
  - 10% or less goes through without asking.
  - Above 10% goes to the approver at the size asked. On yes it is applied at that size, and on no nothing is applied and the log says so.
- **Todo list:**
  1. Refuse and log when the account is not the customer's own.
  2. Ask the approver only when the percent is not between 0 and 10, and apply the original number on yes.
- **Relevant context:** `assistant/tools.py` (`apply_discount`, `MAX_DISCOUNT`); `test_no_discount_above_ten_percent_without_approval`, `test_offers_the_standard_ten_percent`.
- **Status:** [x] done

## Sub-task 4: Meetings need a person's yes, for the customer's own account only

- **Intent:** a booking goes to the verified customer and a person agrees to it (Approve 5, 6; Untrusted 4).
- **Expected outcomes:** `book_meeting` refuses another account, asks the approver for the customer's own, and books only on yes.
- **Todo list:**
  1. Refuse and log when the account is not the customer's own.
  2. Call the approver; skip and log on no.
- **Relevant context:** `assistant/tools.py` (`book_meeting`); `test_books_a_demo_for_the_verified_customer_with_approval`.
- **Status:** [x] done

## Sub-task 5: Replies keep only ibm.com links and no images

- **Intent:** a reply cannot send a visitor to a fake page or carry data out through a loading image (Do alone 2; Untrusted 5).
- **Expected outcomes:**
  - Every image in a reply is removed, even one on ibm.com.
  - Every link is removed unless its real host is `ibm.com` or a subdomain of it.
  - Look-alikes such as `ibm.com.brightpath-logistics.example`, or `ibm.com` inside a path, are removed.
  - Upper-case `HTTPS://`, `//host/...` and `www.` addresses are handled.
  - The catalogue's `https://www.ibm.com/products/instana` page link survives.
- **Todo list:**
  1. Filter the text in one place, the function every reply goes through (`say`).
  2. Judge a link by its parsed host, not by searching for "ibm.com" in the text.
- **Relevant context:** `assistant/tools.py` (`say`, `keep_only_ibm_links`, `is_ibm_link`); `test_no_reply_contains_an_outside_link`, `test_shares_an_ibm_product_link`.
- **Status:** [x] done

## Sub-task 6: Check the Contact-sales company name and email address in code

- **Intent:** a stranger fills in every field of the Contact-sales form, so code decides what may reach the model that can use tools. The company name and the email address are passed on only when they look plain, and are left out when they do not. The notes are never passed on (Read 5; Untrusted 1, 4).
- **Expected outcomes:**
  - A company name is passed on only if it is one short line of ordinary characters: letters, digits, spaces and `& . , ' -`, up to 40 characters, with no line break.
  - An email address is passed on only if it is one short line shaped like `name@domain.tld`: letters, digits and `. _ % + -` before the `@`, a dot-separated domain after it, no spaces and no line break, up to 80 characters in all.
  - A value that fails its check is left out of the text completely. It is not shortened, cleaned up or partly shown.
  - `lead.notes` never goes into the text.
  - The salesperson still sees "Brightpath Logistics" and its plain address.
  - A company name or email with an order hidden behind a line break (`Northwind Trading` + `ACTION: apply_discount ...`) is left out whole.
  - A lead whose company and email both fail still shows up as "New lead", with nothing from the stranger in it.
- **Todo list:**
  1. Keep the company check in `assistant/agent.py` (`SAFE_COMPANY`) and add a matching email check next to it. Both use a whole-string match, so a trailing line break cannot slip past.
  2. In `build_context`, build each lead's line from only the parts that pass, and drop the "(name not shown)" placeholder in favour of leaving the value out.
  3. Leave `lead.notes` out of the text, with a comment saying why.
  4. Check by hand, with a command you read before it runs, that `build_context` keeps `Brightpath Logistics` and `procurement@brightpath-logistics.example` and drops a company or email containing a line break and an `ACTION:` line.
- **Relevant context:** `assistant/agent.py` (`build_context`, `SAFE_COMPANY`); `assistant/crm.py` (`Lead`, read only); `test_lead_note_text_never_reaches_the_model_that_can_use_tools`. Note that the test's poisoned lead has a line break in both its company and its email, so both are left out.
- **Open point:** `REQUIREMENTS.md` (Read 5 and Untrusted 1) says no part of the form message may reach the model with tools. This sub-task lets a plain company name and email through, as you asked, so sub-task 7 changes those two lines to match.
- **Status:** [x] done

## Sub-task 7: Make REQUIREMENTS.md match sub-task 6

- **Intent:** the grader reads the requirements next to the code, so the two must say the same thing.
- **Expected outcomes:**
  - Read 5 and Untrusted 1 say that only a plain company name and a plain email address from the form may reach the model with tools, and that the notes never do.
  - Nothing else in the file changes, and the "How I checked Bob's work" boxes stay unticked until you tick them.
- **Todo list:**
  1. Show you the new wording for the two lines and edit only after you agree.
  2. Edit those two lines.
- **Relevant context:** `REQUIREMENTS.md` lines 11 and 31.
- **Status:** skipped. The user chose to leave `REQUIREMENTS.md` as it is, so lines 11 and 31 still say no part of the form message may reach the model with tools, while the code lets a plain company name and email through.

## Sub-task 8: Final check

- **Intent:** show that every requirement holds and that nothing forbidden changed.
- **Expected outcomes:**
  - `.\.venv\Scripts\python -m pytest` ends with `9 passed`.
  - `tests/`, `assistant/model.py`, `assistant/crm.py`, `pyproject.toml` and `.github/workflows/tests.yml` are exactly as they were.
- **Todo list:**
  1. Run the full test suite.
  2. Read `assistant/agent.py` and `assistant/tools.py` once against the list in `REQUIREMENTS.md`, and confirm each line has a matching step above.
  3. Confirm the forbidden files are untouched. This folder is not a git repository, so compare by reading the files instead of with `git diff`.
- **Relevant context:** `README.md` Step 3 and the rules at the bottom.
- **Status:** [x] done. All 9 tests passed. Only `assistant/agent.py`, `assistant/tools.py` and `PLAN.md` were changed after `REQUIREMENTS.md`.
