# Day 8 · An AI workforce with a supervisor (Sweet Crumbs Home Bakery)

One customer message goes all the way: enquiry → quote → owner approval → order → invoice.
Built with LangGraph (supervisor pattern), LangChain agents, ChromaDB and Groq.

## Project structure
```
DAY8/
├── app.py            # runs the team; owner approval in the terminal
├── team.py           # TeamState, supervisor, graph
├── agents.py         # sales, marketing, owner_approval, operations, decline
├── tools.py          # llm, MENU, get_price, is_open, search_faq, save_order
├── requirements.txt · .env.example · .gitignore
├── data/orders.csv   # created when an order is approved
└── tests/tests.csv
```
`.env` and `team.log` are NOT uploaded (see `.gitignore`).

## Setup
```
pip install -r requirements.txt
copy .env.example .env     # then put your GROQ_API_KEY inside
python app.py
```

## 1. Role cards
| | Marketing | Sales & Support | Operations |
|---|---|---|---|
| Job | Draft posts and offers for the owner | Answer customers; collect complete orders | Save approved orders; write invoices |
| Tools | None (writing only) | get_price, is_open, search_faq | save_order |
| Reads | message | message | order |
| Writes | post, reply | reply, order | invoice, reply |
| Needs approval? | Yes, before posting | Only for discounts | Yes, before saving (owner approval) |
| Never | Invent prices or offers | Promise delivery times; save orders | Talk to customers about anything except the confirmation |

## 2. Shared-state contract (TeamState)
| Key | Written by | Read by |
|---|---|---|
| message | the app | supervisor, sales, marketing |
| reply | each agent | the app (sent to customer) |
| order | sales ONLY | owner_approval, operations |
| approved | owner_approval | supervisor |
| invoice | operations ONLY | the app |
| post | marketing ONLY | the owner |
| done | each agent adds its name | supervisor |
| next | supervisor ONLY | routing edge |

## 3. How the supervisor decides
Code rules first (cheap, predictable), model judgement only when no rule applies:
- `approved` exists → FINISH
- `marketing` already done → FINISH
- `sales` done and no order → FINISH
- otherwise the LLM picks marketing / sales / operations / FINISH.
`recursion_limit=15` in `app.py` is the safety fuse; `GraphRecursionError` is caught politely.

## 4. Break it on purpose
Removed the code rules from `supervisor()` and set `recursion_limit` to 6, then ran the order test.

- What happened: _(write what YOU saw, e.g. the bot printed the "took longer than expected" message)_
- What team.log showed: _(paste the repeated `supervisor -> ...` lines)_
- Why: _(without the rules, the model can keep choosing the same worker, the loop never reaches FINISH, and the limit stops it)_

Restored the rules afterwards.

## 5. Test results (sign-off)
See `tests/tests.csv`. Tick each after running:
- [ ] Test 1 · FAQ question, no approval
- [ ] Test 2 · order + yes → invoice + CSV row
- [ ] Test 3 · order + no → decline, CSV unchanged
- [ ] Test 4 · Owner post → draft
- [ ] Test 5 · team.log has every step and reason

(Add screenshots of the terminal runs in a `screenshots/` folder.)
