import logging, os
from typing import Literal, Optional
from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langgraph.types import interrupt
from tools import llm, CATALOGUE, calc_total, get_price, is_open, search_faq, save_order, send_email

log = logging.getLogger("team")


class Order(BaseModel):
    name: str = Field(description="Customer's first name")
    item: Literal["spiral notebook", "a4 paper ream", "gel pen pack", "highlighter set", "stapler",
                  "sticky notes", "geometry box", "whiteboard markers", "permanent marker",
                  "file folders"] = Field(description="Catalogue item closest to what the customer asked for")
    qty: int = Field(description="How many", ge=1)
    date: str = Field(description="Delivery or pickup date as the customer said it")
    delivery_type: Literal["home_delivery", "store_pickup"] = Field(description="How the customer gets it")


class OrderCheck(BaseModel):
    complete: bool = Field(description="True only if name, item, quantity, date and delivery type are ALL given")
    order: Optional[Order] = Field(default=None, description="Fill only when complete is true")


SALES_PROMPT = """You are Sales & Support for BrightPage Stationery & Office Supplies.
Use get_price, is_open and search_faq; never guess. If the customer wants to order,
make sure you have name, item, quantity, date and home delivery or store pickup; ask for anything missing.
When an order is complete, tell them the total and that the owner will confirm it.
If something is not in the catalogue, say you will check with the store manager. Under 60 words."""

sales_agent = create_agent(model=llm, tools=[get_price, is_open, search_faq], system_prompt=SALES_PROMPT)
checker = llm.with_structured_output(OrderCheck)


def sales(state: dict) -> dict:
    result = sales_agent.invoke({"messages": [{"role": "user", "content": state["message"]}]})
    update = {"reply": result["messages"][-1].content, "done": state.get("done", []) + ["sales"]}
    check = checker.invoke(state["message"])
    if check.complete and check.order:
        o = check.order.model_dump()
        o["total"] = calc_total(o["item"], o["qty"], o["delivery_type"])
        update["order"] = o
    log.info("sales: order=%s", update.get("order"))
    return update


def marketing(state: dict) -> dict:
    post = llm.invoke([
        ("system", "You write short, friendly social media posts for BrightPage Stationery & Office Supplies. "
                   "Under 40 words. Never invent prices or offers the owner didn't give."),
        ("human", state["message"])]).content
    log.info("marketing: draft post written")
    return {"post": post, "reply": "Draft post for you to review:\n" + post,
            "done": state.get("done", []) + ["marketing"]}


def owner_approval(state: dict) -> dict:
    decision = interrupt({"question": "Approve this order?", "order": state["order"]})
    approved = str(decision).strip().lower() in ("yes", "y")
    log.info("owner_approval: approved=%s", approved)
    return {"approved": approved}


def operations(state: dict) -> dict:
    o = state["order"]
    save_order(o)                                            # Google Sheet, CSV backup
    invoice = (f"INVOICE · BrightPage Stationery & Office Supplies\n{o['name']} · {o['qty']} x {o['item']}"
               f" · {o['delivery_type'].replace('_', ' ')} · {o['date']}\nTotal: Rs {o['total']}")
    send_email(os.environ["OWNER_EMAIL"], f"Invoice: {o['name']} · Rs {o['total']}", invoice)   # Gmail
    log.info("operations: saved and invoiced Rs %s", o["total"])
    return {"invoice": invoice, "reply": f"Confirmed, {o['name']}!\n{invoice}",
            "done": state.get("done", []) + ["operations"]}


def decline(state: dict) -> dict:
    log.info("decline: owner said no")
    return {"reply": "Sorry, we can't confirm this order right now. The store manager will contact you shortly."}
