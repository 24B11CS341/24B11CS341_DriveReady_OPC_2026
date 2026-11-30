# 🔀 Day 6: Workflows, Intent Routing & LangGraph State Machines

Welcome to my **Day 6** learning log! Today marked a major shift in how we architect AI agents: moving away from a single "do-it-all" monolithic agent and building **modular, multi-agent state machines** using **LangGraph**.

---

## 🎯 What I Built & Explored

- **Domain:** *BrightPage Stationery & Office Supplies* customer assistant.
- **Tools & Tech:** LangGraph (`StateGraph`, `TypedDict`), LangChain, `ChatGroq` (`openai/gpt-oss-120b`), ChromaDB vector store, and Mermaid graph visualization.
- **Key Objectives:**
  - Build a baseline plain-Python intent router (`handle`) using Pydantic structured output.
  - Rebuild the routing logic inside a **LangGraph state machine** with conditional branching.
  - Construct two focused specialist agents: an **FAQ Agent** and an **Order Agent**, ensuring strict separation of powers.
  - Add a zero-cost deterministic shortcut node for casual greetings and general banter.
  - Test the compiled workflow against 8 realistic customer edge cases (including mixed Telugu-English phrasing).
  - Complete the **Student 50% Sprint**: build an extended 4-intent graph (`order`, `faq`, `complaint`, `other`) featuring a post-order `review_order` node that flags bulk purchases for owner approval.

---

## 💡 Key Lessons & Architectural Takeaways

### 1. Why LangGraph Instead of Monolithic Agents?
When one agent has access to every single tool in the company, things can quickly go wrong:
- It might call transactional tools by accident during simple FAQ inquiries.
- Large tool definitions inflate prompt token count on every turn.
- Complex decisions become black boxes with unpredictable reasoning steps.

LangGraph solves this by breaking the workflow into clear **nodes** (actions or specialist agents) and **edges** (routing pathways governed by shared state).

### 2. Separation of Powers (Least Privilege)
We gave each agent only the tools it actually needs:
- **`faq_agent`:** Can read store policies (`search_brightpage_faq`), check pricing (`get_stationery_price`), and verify hours. It is **physically prohibited** from logging orders.
- **`order_agent`:** Specifically instructed to collect order parameters, verify delivery fees, and invoke `log_stationery_order`.
- **`other` Node:** Does not even call an LLM! It immediately returns a polite greeting, saving both time and API quota.

### 3. Visualizing the Graph
Using LangGraph's built-in Mermaid export (`draw_mermaid_png()`), we generated visual blueprints of our graphs:
- [`brightpage_router_graph.png`](brightpage_router_graph.png) — Core 3-branch routing flow.
- [`brightpage_extended_graph.png`](brightpage_extended_graph.png) — Extended 4-branch flow with the review node.

### 4. Real-World Multilingual Tests (8/8 Passed!)
We streamed messages through `graph.stream(..., stream_mode="updates")` across tricky scenarios:
- *"I want to know if you can supply 20 spiral notebooks by tomorrow"* ➔ Correctly classified as `faq` (inquiry only; quoted Rs 1,530 without saving a false order).
- *"I'm Ravi, book 2 a4 copier paper reams for home delivery on 24 Dec"* ➔ Classified as `order` and cleanly logged to [`brightpage_orders.csv`](brightpage_orders.csv).
- *"Naku 2 geometry box sets kavali, store pickup on 28 Dec, my name is Priya"* ➔ Handled the Telugu-English code-switch effortlessly and booked Priya's order.
- Casual greetings like *"Good morning!"* ➔ Routed directly to the `other` node with zero latency.

### 5. My 50% Milestone: 4-Way Intent & Order Review Node
For the custom challenge, I expanded the architecture to `my_graph`:
- Added a dedicated **`complaint`** branch for customer support escalation.
- Created `CustomShopState` to track `order_record` and `approval_status`.
- Introduced a post-order **`review_order`** node that inspects every saved order. If quantity is 10+, total exceeds Rs 1,000, or a bulk discount was applied, it marks the status as `owner_review_required`!
- Verified with Meena's order of 10 notebooks: saved to CSV with an 85 Rs bulk discount and successfully flagged for review.

---

## 📁 Files in This Module

| File | Description |
| :--- | :--- |
| [`task.ipynb`](task.ipynb) | Day 6 Jupyter notebook with state schemas, specialist agents, and test runs. |
| [`brightpage_router_graph.png`](brightpage_router_graph.png) | Visual Mermaid diagram of the 3-branch router graph. |
| [`brightpage_extended_graph.png`](brightpage_extended_graph.png) | Visual Mermaid diagram of the 4-branch extended graph with review node. |
| [`brightpage_orders.csv`](brightpage_orders.csv) | Local CSV mirror of the recorded stationery orders. |
| [`README.md`](README.md) | Personal learning notes and architectural walkthrough (this file). |

---

## 🚀 How to Run

### In Google Colab
1. Upload [`task.ipynb`](task.ipynb) to Google Colab.
2. In **Secrets (🔑)**, add your `GROQ_API_KEY` and toggle **Notebook access** to ON.
3. Run all cells (`Ctrl + F9`).

### Running Locally
```bash
# 1. Install dependencies
pip install langchain langchain-groq langgraph chromadb sentence-transformers pydantic python-dotenv ipython

# 2. Add GROQ_API_KEY to your .env file

# 3. Launch the notebook
jupyter notebook DAY6/task.ipynb
```

---
*Maintained by Posakaveri28.*
