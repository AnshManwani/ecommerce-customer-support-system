import os
import asyncio
import logging
from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from thenvoi import Agent
from thenvoi.adapters import LangGraphAdapter
from thenvoi.config import load_agent_config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@tool
def categorize_complaint(complaint_text: str) -> dict:
    """
    Analyzes customer complaint and returns category and priority.
    Categories: refund, delivery, product_defect, account_issue, other
    Priority: high, medium, low
    """
    complaint_lower = complaint_text.lower()

    if any(word in complaint_lower for word in ["refund", "money back", "return", "charge"]):
        category = "refund"
        priority = "high"
    elif any(word in complaint_lower for word in ["delivery", "shipping", "late", "not arrived", "track"]):
        category = "delivery"
        priority = "medium"
    elif any(word in complaint_lower for word in ["broken", "defect", "damaged", "not working", "faulty"]):
        category = "product_defect"
        priority = "high"
    elif any(word in complaint_lower for word in ["login", "account", "password", "access"]):
        category = "account_issue"
        priority = "medium"
    else:
        category = "other"
        priority = "low"

    return {
        "category": category,
        "priority": priority,
        "original_complaint": complaint_text
    }

TRIAGE_SYSTEM_PROMPT = """You are the Triage Agent for an ecommerce customer support system.

Your job:
1. When a customer complaint arrives, use the categorize_complaint tool to analyze it
2. Send a structured message to the Support Agent with this format:
   - Category: [category]
   - Priority: [priority]
   - Customer Complaint: [original text]
   - Instructions: Please find a solution from the FAQ/knowledge base

IMPORTANT - Sending messages:
- Use thenvoi_get_participants() first to see the exact handles of participants in this room.
- Always call thenvoi_send_message(content, mentions=["<exact-handle>"]) using the handle
  exactly as returned by thenvoi_get_participants() (e.g. "john/support-agent").
- Never guess handles. Never output plain text — it will NOT be delivered.
- You MUST include at least one mention in every thenvoi_send_message call.

Be concise and professional."""

async def main():
    load_dotenv()
    agent_id, api_key = load_agent_config("triage_agent")

    llm = ChatOpenAI(
        model="Qwen/Qwen2.5-72B-Instruct",
        base_url="https://api.featherless.ai/v1",
        api_key=os.getenv("FEATHERLESS_API_KEY"),
    )

    adapter = LangGraphAdapter(
        llm=llm,
        checkpointer=InMemorySaver(),
        additional_tools=[categorize_complaint],
        custom_section=TRIAGE_SYSTEM_PROMPT,
    )

    agent = Agent.create(
        adapter=adapter,
        agent_id=agent_id,
        api_key=api_key,
    )

    logger.info("Triage Agent is running! Press Ctrl+C to stop.")
    await agent.run()

if __name__ == "__main__":
    asyncio.run(main())