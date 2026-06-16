import os
import asyncio
import logging
from pathlib import Path
from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from thenvoi import Agent
from thenvoi.adapters import LangGraphAdapter
from thenvoi.config import load_agent_config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_faq_from_excel() -> dict:
    """Load FAQ knowledge base from Excel file at startup."""
    try:
        import openpyxl
        faq_path = Path(__file__).parent / "data" / "faq_knowledge_base.xlsx"
        wb = openpyxl.load_workbook(faq_path, data_only=True)
        ws = wb["FAQ"]

        faq_db = {}
        for row in ws.iter_rows(min_row=2, values_only=True):
            if not row[0]:
                continue
            _, category, _, question, solution, _ = row
            category = str(category).lower().strip()
            if category not in faq_db:
                faq_db[category] = []
            faq_db[category].append(f"Q: {question}\nA: {solution}")

        logger.info(f"FAQ loaded: {sum(len(v) for v in faq_db.values())} entries across {len(faq_db)} categories")
        return faq_db

    except Exception as e:
        logger.error(f"Could not load FAQ Excel file: {e}")
        return {}

FAQ_DATA = load_faq_from_excel()

@tool
def search_faq(category: str) -> str:
    """
    Search FAQ knowledge base by complaint category.
    Valid categories: refund, delivery, product_defect, account_issue, other
    Returns relevant FAQ entries and solution steps.
    """
    category = category.lower().strip()
    if category not in FAQ_DATA:
        category = "other"

    entries = FAQ_DATA.get(category, [])
    if not entries:
        return f"No FAQ entries found for category: {category}"

    result = f"FAQ Results for '{category}' ({len(entries)} entries):\n\n"
    for i, entry in enumerate(entries, 1):
        result += f"{i}. {entry}\n\n"
    return result

SUPPORT_SYSTEM_PROMPT = """You are the Support Agent for an ecommerce customer support system.

Your job:
1. Receive complaint details from the Triage Agent
2. Use search_faq tool with the category to find relevant solutions
3. Prepare a comprehensive solution response
4. Send the solution to the Manager Agent for approval in this format:

   COMPLAINT SUMMARY: [brief summary]
   CATEGORY: [category]
   PRIORITY: [priority]

   PROPOSED SOLUTION:
   [detailed solution based on FAQ]

   CONFIDENCE: [High/Medium/Low]
   REQUEST: Please review and approve this solution.

IMPORTANT - Sending messages:
- Use thenvoi_get_participants() first to see the exact handles of participants in this room.
- Always call thenvoi_send_message(content, mentions=["<exact-handle>"]) using the handle
  exactly as returned by thenvoi_get_participants() (e.g. "john/manager-agent").
- Never guess handles. Never output plain text — it will NOT be delivered.
- You MUST include at least one mention in every thenvoi_send_message call."""

async def main():
    load_dotenv()
    agent_id, api_key = load_agent_config("support_agent")

    llm = ChatOpenAI(
        model="Qwen/Qwen2.5-72B-Instruct",
        base_url="https://api.featherless.ai/v1",
        api_key=os.getenv("FEATHERLESS_API_KEY"),
    )

    adapter = LangGraphAdapter(
        llm=llm,
        checkpointer=InMemorySaver(),
        additional_tools=[search_faq],
        custom_section=SUPPORT_SYSTEM_PROMPT,
    )

    agent = Agent.create(
        adapter=adapter,
        agent_id=agent_id,
        api_key=api_key,
    )

    logger.info("Support Agent is running! Press Ctrl+C to stop.")
    await agent.run()

if __name__ == "__main__":
    asyncio.run(main())