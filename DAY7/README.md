# ⏸️ Day 7: Human-in-the-Loop (HITL), Interrupts & LangGraph Workflows

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Interrupts%20%26%20HITL-purple.svg)](https://langchain-ai.github.io/langgraph/)
[![Groq Cloud](https://img.shields.io/badge/LLM-Groq%20Cloud-orange.svg)](https://groq.com/)
[![Pydantic v2](https://img.shields.io/badge/Validation-Pydantic%20v2-red.svg)](https://docs.pydantic.dev/)

Welcome to **Day 7** of the Agentic AI series. In this module, we implement **Human-in-the-Loop (HITL)** workflows using **LangGraph Interrupts** (`interrupt` and `Command(resume=...)`). By pausing graph execution at critical decision boundaries, presenting structured summaries to human operators, and safely resuming state without duplicate side-effects, we build enterprise-safe autonomous systems that keep humans in control.

---

## 🎯 Overview & Objectives

- **Domain:** *Sweet Crumbs Home Bakery — Order Approval System*
- **Primary Files:** [`graph.py`](graph.py), [`app.py`](app.py), [`tools.py`](tools.py), [`test_graph.py`](test_graph.py)
- **Model Used:** `openai/gpt-oss-20b` via Groq Cloud (`ChatGroq`, `temperature=0.2`)
- **Key Concepts:**
  1. **Interrupt-Driven State Graphs:** Halting execution at an approval node using `langgraph.types.interrupt` and capturing operator decisions via `Command(resume=...)`.
  2. **Thread-Level Checkpointing:** Utilizing `InMemorySaver` with unique `thread_id` UUIDs to persist execution state while awaiting human input.
  3. **Structured Baton Hand-Off:** Using a Pydantic `Order` schema as a strict contract between the conversational front-end (`sales`) and backend fulfillment (`operations`).
  4. **The Side-Effect Trap (LangGraph Re-Execution Mechanics):** Understanding why stateful operations (like database or CSV writes) must **never** precede `interrupt()` within the same node.

---

## 🧠 Architecture & Engineering Concepts

### 1. Human-in-the-Loop (HITL) Workflow
In real-world enterprise applications, completely autonomous agents can make costly mistakes. HITL architectures insert human checkpoints before state-mutating actions (e.g., charging credit cards, booking scarce inventory, or updating databases):

```
┌────────────────────────────────────────────────────────────────────────┐
│                   Sweet Crumbs HITL Approval Pipeline                  │
└────────────────────────────────────────────────────────────────────────┘

                             ┌───────────────┐
                             │    __START__  │
                             └───────┬───────┘
                                     │
                                     ▼
                             ┌───────────────┐
                             │     sales     │  (Pydantic extraction & pricing)
                             └───────┬───────┘
                                     │
                                     ▼
                       ═════════════════════════
                       ║   owner_approval      ║  <-- Pauses here via interrupt()
                       ║   (Human Review)      ║  --> Resumes via Command(resume=ans)
                       ═════════════════════════
                                     │ (conditional edge: after_approval)
                         ┌───────────┴───────────┐
                    yes  │                       │  no
                         ▼                       ▼
                  ┌──────────────┐        ┌──────────────┐
                  │  operations  │        │   decline    │
                  │ (Save to CSV)│        │(Polite Notice│
                  └──────┬───────┘        └──────┬───────┘
                         │                       │
                         └───────────┬───────────┘
                                     │
                                     ▼
                             ┌───────────────┐
                             │    __END__    │
                             └───────────────┘
```

### 2. The Structured Hand-Off "Baton"
The system cleanly decouples customer-facing language processing from business logic using Pydantic:
```python
class Order(BaseModel):
    name: str = Field(description="Customer's first name")
    item: Literal["plum cake", "chocolate cake", "cupcake"] = Field(description="Menu item")
    qty: int = Field(description="How many", ge=1)
    date: str = Field(description="Pickup date as the customer said it")
    eggless: bool = Field(description="True if the customer asked for eggless")
```
- If a customer asks for an unlisted item (e.g., *"3 donuts for Friday"*), Pydantic validation fails at the `sales` node, blocking the invalid request before the store owner is ever interrupted.

### 3. The Re-Execution Trap: Why Side Effects Must Be Isolated
A common anti-pattern in LangGraph is placing side effects before `interrupt()`:
```python
# ❌ INCORRECT (Anti-pattern):
def owner_approval_broken(state):
    save_order(state["order"])   # Runs on first call AND runs again on resume!
    decision = interrupt(...)    # Graph pauses here
    return {"approved": decision == "yes"}
```
**Why this breaks:**
- When an interrupted graph resumes via `Command(resume=...)`, LangGraph re-enters and re-executes the interrupted node.
- If `save_order()` is placed before `interrupt()`, the order is written to disk **before** the owner approves, and gets written **a second time** upon resume.

**The Correct Pattern:**
- Keep `owner_approval` pure and side-effect free: its sole responsibility is calling `interrupt()` and returning the boolean `approved` flag.
- Defer all database and file writes to downstream nodes (`operations`) placed after conditional edge evaluation.

---

## 🛠️ Component Breakdown

| File | Purpose | Key Technical Details |
| :--- | :--- | :--- |
| [`graph.py`](graph.py) | **StateGraph Definition** | Compiles the 4-node graph (`sales`, `owner_approval`, `operations`, `decline`) with `InMemorySaver` checkpointer and conditional edge `after_approval`. |
| [`app.py`](app.py) | **Interactive CLI Runner** | Implements the user-facing loop. Detects `__interrupt__` payloads, displays order details to the owner, and resumes with `Command(resume=answer)`. |
| [`tools.py`](tools.py) | **Persistence & LLM Setup** | Manages Groq API connection, menu catalog pricing, and thread-safe CSV persistence via `save_order()`. |
| [`test_graph.py`](test_graph.py) | **Automated Test Suite** | Programmatic verification covering approval paths, denial paths, Pydantic input rejection, and structural side-effect reviews. |
| [`data/orders.csv`](data/orders.csv) | **Persistent Storage** | Confirmed orders log recording customer name, item, quantity, date, eggless preference, and calculated total. |

---

## 📊 Verification & Automated Test Suite

Run the automated verification suite to validate all graph paths:
```bash
python DAY7/test_graph.py
```

### Test Results Breakdown:
| Test Scenario | Condition Tested | Verification Assertions | Status |
| :--- | :--- | :--- | :---: |
| **YES Path** | Owner responds `"yes"` to interrupt | Order reply starts with `"Confirmed"`; exactly 1 new row appended to `data/orders.csv`. | ✅ PASS |
| **NO Path** | Owner responds `"no"` to interrupt | Order reply indicates cancellation; row count in `data/orders.csv` remains strictly unchanged. | ✅ PASS |
| **Invalid Item** | Customer asks for unlisted items (`"3 donuts"`) | Blocked at `sales` node by Pydantic; owner is never interrupted; 0 rows added. | ✅ PASS |
| **Break-on-Purpose** | Structural code analysis | Verifies that side effects reside in `operations` rather than inside `owner_approval`. | ✅ PASS |

---

## 🚀 How to Run

### 1. Interactive CLI Application
Launch the live Sweet Crumbs approval system:
```bash
cd DAY7
python app.py
```
**Example Session Walkthrough:**
```text
Sweet Crumbs Home Bakery – Order Approval System
Type 'quit' to exit.

Customer: I'm Ravi. I need 2 eggless plum cakes for 24 Dec.

OWNER – Approve?  Ravi · 2 × plum cake · 24 Dec · eggless=True · Rs 1000
yes / no: yes
Bot: Confirmed, Ravi! 2 × plum cake for 24 Dec, eggless – Rs 1000. 🎂
```

### 2. Running Automated Tests
Execute the regression test suite from the repository root:
```bash
python DAY7/test_graph.py
```
