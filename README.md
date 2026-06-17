[![Python Version](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Band SDK](https://img.shields.io/badge/Band%20SDK-thenvoi-6F42C1?style=flat-square)](https://band.ai)
[![LangGraph](https://img.shields.io/badge/Framework-LangGraph-orange?style=flat-square)](https://github.com/langchain-ai/langgraph)
[![AI/ML API](https://img.shields.io/badge/API-AI%2FML%20API-FF6F61?style=flat-square)](https://aimlapi.com)
[![Featherless AI](https://img.shields.io/badge/API-Featherless%20AI-00C853?style=flat-square)](https://featherless.ai)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

# BandSupport — Multi-Agent Customer Support System

### A decentralized, event-driven customer support pipeline built with LangGraph, Band SDK, AI/ML API, and Featherless AI.

---

## 1. Project Overview & Badges
BandSupport is a state-of-the-art multi-agent customer support automation pipeline designed specifically for Track 1 (Internal Enterprise Workflows) of the **Band of Agents Hackathon** by lablab.ai. 

By leveraging the **Band SDK** as a core decentralized message routing infrastructure, BandSupport links three specialized AI agents to triage customer complaints, retrieve matching solutions from an Excel FAQ database, and perform automated quality assurance audits. This system replaces slow, manual ticket processing with a self-contained, real-time cooperative workflow.

---

## 2. One Line Description
An event-driven, multi-agent customer support pipeline powered by LangGraph and the Band SDK, orchestrating specialized LLMs to triage, resolve, and audit ecommerce complaints in real time.

---

## 3. Problem Statement
Customer support is a critical component of any ecommerce business, but traditional architectures are failing under rising transaction volumes:
* **The Response Gap:** **73% of customers expect quick response times**, yet the average ecommerce ticket resolution time remains over **12 hours**.
* **Financial Drag:** Inefficient customer support operations account for up to **10-15% of total ecommerce revenue**, primarily due to labor-intensive workflows.
* **Human Bottlenecks:** Customer support representatives spend the majority of their time on repetitive tasks—manually categorizing incoming emails, copying-and-pasting policies from internal databases, and routing issues to other departments. This results in high agent fatigue, increased error rates, and inconsistent service quality.

### How Multi-Agent AI Solves This
Rather than relying on a single generalist model, a multi-agent cooperative architecture breaks down the support pipeline into specialized nodes. Each agent operates with clear roles, precise context, and customized tools. This isolation prevents context drift, minimizes API token overhead, and introduces automated quality gates to ensure that inaccurate or unhelpful responses never reach the customer.

---

## 4. Solution Overview
BandSupport coordinates three distinct AI agents over the Band network to handle incoming customer complaints.

### End-to-End Workflow
1. **Triage:** A raw customer complaint is received in a Band chat room. The Triage Agent intercepts the complaint, automatically extracts key details, assigns a priority, and classifies it.
2. **Resolution:** The Support Agent receives the triage notification, uses its search tools to scan the Excel-based FAQ knowledge base, and drafts a tailored solution.
3. **Audit:** The Manager Agent acts as a quality gate, grading the proposed response on a scale of 0-100 and executing an approval/rejection pipeline.

```text
Customer Complaint
      |
      v
[Triage Agent] ----Band @mention---->  [Support Agent] ----Band @mention----> [Manager Agent]
Featherless AI                         Featherless AI                          AI/ML API
Qwen2.5-72B                           Qwen2.5-72B                             GPT-4o
categorize_complaint()                 search_faq()                            evaluate_solution()
      |                                      |                                       |
      v                                      v                                       v
Category + Priority              FAQ Solution Drafted                    APPROVED / REJECTED
                                                                         Quality Score: X/100
```

### Why the Band SDK is the Core Collaboration Layer
Traditional agent frameworks rely on central orchestration loops that run sequentially within a single python process. In contrast, **Band SDK is the core decentralized infrastructure** for BandSupport:
* **Decentralized Messaging:** Agents run in separate runtime environments or servers, connecting asynchronously using the **Phoenix Channels** WebSocket protocol.
* **Mention-Based Routing:** Communication mirrors human workflows. Agents use `@mentions` to alert the next node. Because agents only process messages that explicitly target them, context remains isolated and distraction-free.
* **Peer-to-Peer Network:** Agents register themselves dynamically, allowing flexible integration and discovery across the room.

### Why 3 Agents are Better Than 1
* **Role Specialization:** Triage, search, and QA are distinct tasks. Forcing one model to perform all three leads to cognitive overload and hallucinated lookup results.
* **Model-Task Fit:** Triage and FAQ search are structured tasks well-suited for fast, cost-efficient, open-weights models like `Qwen2.5-72B-Instruct` (hosted on Featherless AI). Quality auditing is a complex, reasoning-intensive task that benefits from `GPT-4o` (hosted on AI/ML API).
* **Automated Guardrails:** The Manager Agent enforces quality standards, automatically rejecting and sending poor responses back to the Support Agent for revision before a customer ever sees them.

---

## 5. Agent Architecture

### 1. Triage Agent
* **Role:** Initial customer contact, category assignment, and priority assessment.
* **Model:** Qwen2.5-72B-Instruct (via Featherless AI)
* **Tool:** `categorize_complaint()`
  * *Logic:* Scans customer messages for target phrases related to payment, transit, damage, or accounts.
* **Receives:** Raw customer complaints via direct Band `@mention`.
* **Sends:** Assigned Category and Priority to the Support Agent using a Band `@mention`.
* **Categories Supported:** `refund`, `delivery`, `product_defect`, `account_issue`, `other`.
* **Priority Levels:** `high`, `medium`, `low`.

### 2. Support Agent
* **Role:** FAQ lookup, retrieval, and solution drafting.
* **Model:** Qwen2.5-72B-Instruct (via Featherless AI)
* **Tool:** `search_faq()`
  * *Knowledge Base:* Directly queries a localized Excel sheet (`data/faq_knowledge_base.xlsx`) containing curated ecommerce solutions.
* **Receives:** Categorized and prioritized complaints from the Triage Agent.
* **Sends:** A drafted customer solution, category, priority, and confidence score to the Manager Agent via a Band `@mention`.

### 3. Manager Agent
* **Role:** Quality assurance, evaluation, scoring, and approval.
* **Model:** GPT-4o (via AI/ML API)
* **Tool:** `evaluate_solution()`
  * *Criteria:* Length assessment (must be detailed), confidence check (must match priority), and category-specific safety checks (e.g. refunds must specify refund procedures).
* **Scoring:** 0 - 100 quality score.
* **Decision Tree:**
  * `APPROVED` (Score $\ge 70$): Response is finalized and sent back to the customer.
  * `APPROVED_WITH_NOTE` ($40 \le \text{Score} < 70$): Response is approved but logged with a follow-up warning.
  * `REJECTED` (Score $< 40$): Response is blocked and sent back to the Support Agent with feedback for revision.
* **Receives:** Drafted solution from the Support Agent.
* **Sends:** Final evaluation decision, score, and explanation to the Band chat room.

---

## 6. Technology Stack

| Technology | Purpose | Version / Model |
| :--- | :--- | :--- |
| **Band SDK** (`thenvoi`) | Core peer-to-peer collaboration and real-time WebSocket communication | Latest |
| **LangGraph** | Local agent runtime state machine and memory management | Latest |
| **AI/ML API** | Manager Agent LLM host | `gpt-4o` |
| **Featherless AI** | Triage and Support Agent LLM host | `Qwen/Qwen2.5-72B-Instruct` |
| **Streamlit** | Live frontend visualization, logs, and pipeline monitoring | Latest |
| **Python** | System runtime environment | `3.11+` |
| **openpyxl** | Excel integration to read FAQ databases | Latest |
| **python-dotenv** | Secure environment and secrets management | Latest |

---

## 7. Features
* **Real-Time Agent Collaboration:** Fully asynchronous agent communication in Band rooms utilizing WebSockets.
* **Automatic Categorization:** Accurate routing into four distinct ecommerce issue classes.
* **Excel Knowledge Base Integration:** Support Agent queries a structured Excel datasheet containing 16 detailed troubleshooting rules.
* **Rigorous QA Audit Gate:** Manager Agent scores responses on a 0-100 scale, rejecting substandard responses.
* **Interactive Streamlit Dashboard:** Animated dashboard displaying agent execution paths, current statuses, and live pipelines.
* **Complaint History Tracking:** Automatic logging of complaints, using sequential identifiers starting at `#1001`.
* **Glassmorphism Dark UI:** Polished user interface built with advanced Streamlit CSS overrides.
* **Sequential Response Notifications:** Visual transition alerts showcasing which agent is active.
* **Cross-API Model Selection:** Seamless blend of commercial closed-source (AI/ML API) and open-weights models (Featherless AI).

---

## 8. Project Structure
```text
BandSupport/
├── triage_agent.py          # Agent 1: Complaint categorization
├── support_agent.py         # Agent 2: FAQ search and solution drafting
├── manager_agent.py         # Agent 3: Quality evaluation and approval
├── app.py                   # Streamlit frontend dashboard
├── agent_config.yaml        # Band agent credentials (gitignored)
├── .env                     # API keys (gitignored)
├── .gitignore               # Excludes secrets
├── pyproject.toml           # Project dependencies
├── README.md                # This file
└── data/
    └── faq_knowledge_base.xlsx  # FAQ knowledge base with 16 entries
```

---

## 9. Setup Instructions

### Prerequisites
* Python 3.11+
* `uv` package manager (`pip install uv`)
* A developer account at [band.ai](https://band.ai)
* An API key from [aimlapi.com](https://aimlapi.com)
* An API key from [featherless.ai](https://featherless.ai)

### Step 1: Clone the Repository
```bash
git clone https://github.com/yourusername/BandSupport.git
cd BandSupport
```

### Step 2: Install Dependencies
We use `uv` for fast, reproducible dependency management:
```bash
pip install uv
uv sync
```

### Step 3: Create Remote Agents on Band
1. Log in to [band.ai](https://band.ai).
2. Go to the Developer Dashboard and create three Remote Agents:
   * **Triage Agent**
   * **Support Agent**
   * **Manager Agent**
3. Copy the **Agent UUID** and **API Key** generated for each agent.

### Step 4: Configure Credentials
Create an `agent_config.yaml` in the root folder:
```yaml
triage_agent:
  agent_id: "your-triage-agent-uuid-here"
  api_key: "band_a_triage_key_here"

support_agent:
  agent_id: "your-support-agent-uuid-here"
  api_key: "band_a_support_key_here"

manager_agent:
  agent_id: "your-manager-agent-uuid-here"
  api_key: "band_a_manager_key_here"
```

Create a `.env` file in the root folder:
```env
THENVOI_REST_URL=https://app.band.ai/
THENVOI_WS_URL=wss://app.band.ai/api/v1/socket/websocket
FEATHERLESS_API_KEY=your_featherless_api_key_here
AIML_API_KEY=your_aiml_api_key_here
```

### Step 5: Start the Agents
Run each agent in a separate terminal window to initiate their WebSocket connections:
```bash
# Terminal 1: Triage Agent
uv run python triage_agent.py

# Terminal 2: Support Agent
uv run python support_agent.py

# Terminal 3: Manager Agent
uv run python manager_agent.py
```

### Step 6: Launch the Streamlit Dashboard
```bash
uv run streamlit run app.py
```

---

## 10. How to Use

### Interacting in the Band Chat Room
Invite the three agents to a shared Band chat room. Post your complaint, making sure to `@mention` the Triage Agent to kick off the pipeline.

#### Test Cases by Category:
* **Refund:**
  > "@triage-agent I was charged twice for order #123, need refund immediately"
* **Delivery:**
  > "@triage-agent My order #456 hasn't arrived in 2 weeks, stuck in shipping"
* **Product Defect:**
  > "@triage-agent Laptop screen completely broken on arrival, order #789"
* **Account Issue:**
  > "@triage-agent Cannot login, password reset emails not arriving"

### Flow of Responses in the Chat
1. **Triage Agent** responds: *"Categorized as 'refund', priority 'high'. Mentions @support-agent."*
2. **Support Agent** responds: *"Searching FAQ... Proposed Solution: [Details]. Mentions @manager-agent."*
3. **Manager Agent** responds: *"Evaluating... Score: 95/100. Status: ✅ APPROVED. Final response sent."*

### Using the Streamlit Dashboard
Open the URL shown by Streamlit (typically `http://localhost:8501`).
* **Pipeline Visualizer:** Displays real-time flow charts indicating active agent nodes and transitions.
* **History Panel:** View past complaints starting at `#1001` along with individual agent outputs, scores, and decisions.

---

## 11. Band Integration Details
BandSupport is not a simple script that wraps LLM calls. The system relies entirely on the **Band SDK** for agent-to-agent operations:
* **WebSocket Channels:** Agents connect directly to Band using WebSocket clients via the Phoenix Channels protocol. This maintains persistent, bi-directional connections for instant messaging.
* **Context Isolation via Mentions:** Unlike open rooms where every bot reads every message, Band filters messages. Agents only receive webhooks/socket events for messages they are mentioned in, ensuring focused execution.
* **Platform Operations Used:**
  * `thenvoi_send_message(content, mentions=[...])`: Posts a message to the room with specific agent mentions.
  * `thenvoi_get_participants()`: Dynamic discovery of agent handles within the active room to guarantee correct routing.
* **Decentralized Execution:** If one agent goes offline, the others remain active. Once the offline agent reconnects, it picks up pending messages from its queue automatically.

---

## 12. API Credits & Model Choices

| API Provider | Agent Node | LLM Model | Core Purpose | Estimated Credits Used |
| :--- | :--- | :--- | :--- | :--- |
| **AI/ML API** | Manager Agent | `gpt-4o` | High-accuracy auditing, grading, and final policy alignment checks 
| **Featherless AI** | Triage Agent | `Qwen2.5-72B-Instruct` | Fast classification, parameter extraction 
| **Featherless AI** | Support Agent | `Qwen2.5-72B-Instruct` | FAQ contextual search, text synthesis 

### Optimal Combination Rationale
* **GPT-4o for Quality Control:** Evaluation requires advanced logical reasoning and strict adherence to organizational policy constraints. `GPT-4o` provides superior instruction-following capabilities for scoring.
* **Qwen2.5 for Execution:** Routing and searching are structured, repeatable processes. Hosting `Qwen2.5-72B` on Featherless AI gives us access to a highly competitive 72B parameter open-weights model, maintaining fast response times and low per-token execution costs.

---

## 13. Demo

**Live Web App:** [Visit the Streamlit Dashboard]([https://share.streamlit.io/username/repo](https://ecommerce-customer-support-system-srd4mhqpinbrtthwxsoamz.streamlit.app/))


## 14. Hackathon Track & Partner Prizes

### Track 1: Internal Enterprise Workflows
This project is built specifically to automate the complex, internal workflows of enterprise customer support divisions. By executing classification, knowledge base retrieval, and quality assurance auditing in sequence, it reduces average resolution times from hours to seconds while maintaining enterprise compliance.

### Partner Prizes
* **AI/ML API Partner Prize:** The Manager Agent utilizes AI/ML API's `gpt-4o` endpoint for deep evaluation, automated grading, and final compliance auditing.
* **Featherless AI Partner Prize:** Both the Triage and Support Agents utilize Featherless AI's hosting of `Qwen2.5-72B-Instruct` to run high-throughput text processing and lookup tasks cost-effectively.

### Judging Criteria Addressed
* **Application of Technology:** Real-world WebSocket implementation using the Band SDK for decentralized coordination.
* **Business Value:** Solves a major ecommerce pain point (response times and operational expenses).
* **Originality:** A multi-agent queue with a structured QA guardrail rather than simple chain-of-thought prompting.
* **Presentation:** Polished, animated Streamlit console utilizing premium glassmorphism styling.

---

## 15. Future Improvements
* **Supabase Integration:** Migrate in-memory local caches to persistent Supabase PostgreSQL databases.
* **Direct Notifications:** Integrate Twilio or SendGrid to alert customers via SMS or Email when a ticket is approved.
* **Localization Agent:** Deploy a dedicated translation agent to handle non-English complaints.
* **Sentiment Analysis:** Add an emotional-context classifier to flag angry or frustrated users for priority handling.
* **Human Escalation:** Implement a physical human-in-the-loop fallback trigger in case the Manager Agent rejects a solution multiple times.
* **Slack / MS Teams Bridges:** Build connector webhooks to extend the Band chat room directly into existing enterprise team workspaces.

---

## 16. Team
* **Solo Developer:** Ansh — Computer Science undergraduate student, Band of Agents Hackathon 2026.

---

## 17. License
This project is licensed under the [MIT License](https://opensource.org/licenses/MIT).
