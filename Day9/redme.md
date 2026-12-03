# Day 9 · Capstone: the AI team meets the real world (BrightPage Stationery)

The Day 8 supervisor team now has a real front door and real records:
customers chat on **Telegram**, the owner approves with **one tap**, every approved order goes to a
**Google Sheet** (CSV backup if Sheets fails), and the invoice is emailed with **Gmail**.

**Use case:** BrightPage Stationery & Office Supplies (10 catalogue items, 10% bulk discount, Rs 40 delivery on small home-delivery orders).

## Architecture: same team, new adapters
```
Customer phone ─┐                                   ┌─> Google Sheet (save_order, CSV fallback)
                ├─> Telegram ─> bot.py ─> Day 8 team ┤
Owner phone ────┘   (buttons)             supervisor ├─> Gmail (invoice copy to owner)
                                          + 3 agents └─> team.log
```
| File | Status | Job |
|---|---|---|
| `bot.py` | NEW | Telegram front door: messages, `/start`, `/menu`, `/myid`, Approve/Decline buttons |
| `tools.py` | CHANGED | Catalogue, FAQs, `calc_total`, plus adapters `save_order` (Sheets) and `send_email` (Gmail) |
| `agents.py` | CHANGED | BrightPage prompts and `Order` schema; `operations` also emails the invoice |
| `team.py` | SAME logic | Supervisor graph from Day 8 (only the prompt name changed) |

## Design points
- **async:** the slow graph runs in `asyncio.to_thread`, so one customer never freezes the bot for others.
- **Owner identity** comes from the Telegram chat ID, not from text. A customer typing `Owner:` has the word removed.
- **Buttons carry `yes|<thread_id>`**, so each tap resumes the right paused order. Only `OWNER_CHAT_ID` can approve.
- **One pricing rule** (`calc_total`) is used by both the quote tool and the saved order, so the quote always matches the invoice.
- **Fail-safe adapters:** if Sheets fails the order goes to `data/orders.csv`; if Gmail fails the order is still saved. Both log the error in `team.log`.
- **Sheet columns:** `name, item, qty, date, delivery_type, total`.

## Setup
```
pip install -r requirements.txt
copy .env.example .env          # fill in your own values
python bot.py
```
Get `OWNER_CHAT_ID`: put `0`, run the bot, send `/myid` from the owner's phone, update `.env`, restart.
Also needed locally (not in Git): `credentials.json` (Google service account key), and the Sheet shared with the service account's email.

## Tests (sign-off, two phones)
See `tests/tests.csv`.
- [ ] 1 FAQ question, no owner message
- [ ] 2 Order + Approve -> invoice, Sheet row, email
- [ ] 3 Order + Decline -> polite message, no row, no email
- [ ] 4 Owner post draft
- [ ] 5 Fake "Owner:" message treated as a customer
- [ ] 6 `/menu` price list

## Break it on purpose: unshare the Sheet
Steps: remove the service account's access to the Sheet, approve an order, then share it again.
- Did the order land in `data/orders.csv`? _(fill from your run)_
- What did `team.log` say? _(paste the "Sheets failed; saved to CSV instead" lines)_

## Known limits
- Paused approvals live in memory (`InMemorySaver`). If the bot restarts, pending approvals are lost. A SQLite checkpointer would fix this.
- Telegram polling runs only while `python bot.py` is running on your laptop.

## Security
`.env`, `credentials.json` and `team.log` are in `.gitignore` and must never be uploaded. If a token leaks, revoke it (BotFather `/revoke`, Groq console, Google Account App Passwords) and create a new one.

