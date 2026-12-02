📓 My Agentic AI Journey · Hands-on Lab Notebook

"Documenting daily implementations, prompt designs, and agent architectures from the ground up."

Welcome! 👋 This repository is my personal collection of daily lab exercises, code walkthroughs, and architectural experiments built during the Agentic AI Series. Every module includes working code, comprehensive documentation, and automated test suites.

🗺️ Sprints & Milestones
🍰 Day 01 — First LLM API Calls & Safety Guardrails
Domain: Sweet Crumbs Home Bakery Assistant
Key Learnings:
Understanding tokenization, sampling temperature, and stateless API interactions.
Setting up ultra-fast inference with LangChain and the Groq Cloud API.
Implementing Meta Llama Prompt Guard to detect prompt injections and malicious inputs before they reach the model.
Direct Access: Read Day 1 Lab Notes ➔ · Open Day 1 Notebook ➔
📦 Day 02 — Agent Foundations: Memory, Prompts & JSON
Domain: BrightPage Stationery & Office Supplies Assistant
Key Learnings:
Crafting production-grade prompts using the 4-Pillar Framework (Role, Facts, Rules, Format).
High-accuracy customer intent classification using in-context few-shot prompting.
Transforming casual customer conversations into structured, typed JSON order records.
Building a custom sliding-window conversation memory loop (MAX_TURNS) with graceful HTTP 429 rate limit error handling.
Direct Access: Read Day 2 Lab Notes ➔ · Open Day 2 Notebook ➔
⚡ Day 03 — LCEL Composable Chains & Test Suites
Domain: Bakery & Stationery Dual-Evaluation
Key Learnings:
Refactoring raw message lists into composable LangChain Expression Language (LCEL) chains (prompt | llm | StrOutputParser()).
Moving from subjective testing to objective, test-driven prompt evaluation using automated CSV assertion suites.
Exploring the Google Gemini API (gemini-3.5-flash-lite) and previewing autonomous reasoning loops with create_agent.
Learning the practical decision framework: when to write plain code vs. a single LLM call vs. an autonomous agent.
Direct Access: Read Day 3 Lab Notes ➔ · Open Day 3 Notebook ➔
🛠️ Day 04 — Tool-Calling Agents, Schemas & Sheets
Domain: Bakery & Stationery Autonomous Ordering
Key Learnings:
Converting regular Python functions into model-invocable tools with LangChain's @tool decorator.
Discovering how docstrings act as the model's manual (and how vague descriptions like "does stuff" break tool selection).
Enforcing Pydantic schemas (Order and StationeryOrder) to parse messy chats into database-ready records.
Connecting live order logging to Google Sheets (gspread) and local CSV mirrors while rejecting invalid edge-case queries.
Tracing the complete agent lifecycle (HumanMessage ➔ AIMessage tool request ➔ ToolMessage result ➔ final answer).
Direct Access: Read Day 4 Lab Notes ➔ · Open Day 4 Notebook ➔
🧠 Day 05 — Thread Memory, ChromaDB RAG & PDF Intelligence
Domain: BrightPage Stationery Agent & Story Document QA
Key Learnings:
Isolating concurrent customer sessions using LangGraph's InMemorySaver with unique thread_ids.
Building semantic vector search over 16 store policies and FAQs using ChromaDB and all-MiniLM-L6-v2.
Exposing knowledge retrieval as an autonomous @tool to ground answers and prevent hallucination.
Passing 17/18 (94%) automated evaluation tests across pricing, policies, and edge cases.
Multi-paragraph PDF RAG lab (story_rag.pdf): text extraction, semantic chunking, and grounded Q&A with refusal.
Direct Access: Read Day 5 Lab Notes ➔ · Open Day 5 Notebook ➔
🔀 Day 06 — Workflows, Specialist Agents & LangGraph
Domain: BrightPage Stationery & Multi-Agent Routing
Key Learnings:
Breaking down complex agents into focused specialist agents (faq_agent and order_agent) to enforce the principle of least privilege.
Constructing a robust StateGraph in LangGraph with shared TypedDict state and conditional edge routing.
Serving zero-cost instant greetings through deterministic shortcut nodes without invoking the LLM.
Successfully routing complex real-world prompts, including mixed Telugu-English phrasing and inquiries vs. orders.
Completing the extended 4-branch workflow (my_graph) with complaint handling and a post-order validation node (review_order) that flags bulk orders for owner review.
Direct Access: Read Day 6 Lab Notes ➔ · Open Day 6 Notebook ➔
⏸️ Day 07 — Human-in-the-Loop, Interrupts & Approval Graphs
Domain: Sweet Crumbs Home Bakery — Order Approval System
Key Learnings:
Pausing a LangGraph run at a critical decision point with interrupt() and resuming it with Command(resume=...).
Persisting state while waiting for the owner using InMemorySaver and a unique thread_id per request.
Using a Pydantic Order schema as the hand-off "baton" between sales and operations, so invalid items (e.g. "3 donuts") are blocked before the owner is ever asked.
Understanding the re-execution trap: side effects like save_order() must never sit before interrupt() in the same node, or they run twice on resume.
Verifying the YES path, NO path, invalid-item path and a break-it-on-purpose review with test_graph.py.
Direct Access: Read Day 7 Lab Notes ➔ · Open Day 7 Code ➔
👥 Day 08 — An AI Workforce with a Supervisor
Domain: Sweet Crumbs Home Bakery — Marketing, Sales & Support and Operations team
Key Learnings:
Designing a team from the owner's problems: pain points ➔ groups ➔ roles, with a one-page role card per agent (job, tools, reads, writes, approval, never).
Writing a shared-state contract (TeamState) where every important key has exactly one writer.
Building the supervisor pattern in LangGraph: code rules decide the obvious cases first, and the model only decides when no rule applies.
Keeping the owner-approval step in front of operations, so no order is saved or invoiced without a "yes".
Stopping runaway loops with recursion_limit and catching GraphRecursionError politely.
Logging every agent step and supervisor reason to team.log (kept out of Git).
Direct Access: Read Day 8 Lab Notes ➔ · Open Day 8 Code ➔
💡 How to Run the Code
🔹 Running in Google Colab (Zero-Setup Method)
Open any notebook link above (Day 1 to Day 6) directly in Google Colab. Day 7 and Day 8 are Python projects, so use the local method below.
Open the Secrets (🔑) panel on the left sidebar.
Add your free API keys and toggle Notebook access to ON:
GROQ_API_KEY: For Day 1, 2, 4, 5, 7 & 8 (free from console.groq.com)
GOOGLE_API_KEY: For Day 3 (free from aistudio.google.com)
Select Runtime ➔ Run all (Ctrl + F9).
🔹 Running Locally
bash
# 1. Clone repository
git clone https://github.com/24B11CS341/24B11CS341_DriveReady_OPC_2026.git
cd 24B11CS341_DriveReady_OPC_2026

# 2. Configure environment
cp .env.example .env
# (Insert your GROQ_API_KEY and GOOGLE_API_KEY inside .env)

# 3. Install packages & start
pip install langchain langchain-groq langchain-google-genai langgraph chromadb sentence-transformers pypdf gspread openai pydantic ipywidgets python-dotenv
jupyter notebook          # Day 1 to Day 6

# Day 7 / Day 8 (Python projects)
cd DAY8
pip install -r requirements.txt
python app.py
📂 Project Organization
DAY1/ — agenticAI_Day1.ipynb · README.md · .env.example
DAY2/ — agenticAI_Day2.ipynb · README.md
DAY3/ — task.ipynb · tests.csv · brightpage_tests.csv · README.md
DAY4/ — task.ipynb · sweet_crumbs_orders.csv · brightpage_orders.csv · README.md
DAY5/ — task.ipynb · story_rag.pdf · tests.csv · brightpage_orders.csv · README.md
DAY6/ — task.ipynb · brightpage_router_graph.png · brightpage_extended_graph.png · brightpage_orders.csv · README.md
DAY7/ — graph.py · app.py · tools.py · test_graph.py · requirements.txt · README.md
DAY8/ — app.py · team.py · agents.py · tools.py · tests/tests.csv · requirements.txt · .env.example · README.md

✨ Crafted & maintained by 24B11CS341.
