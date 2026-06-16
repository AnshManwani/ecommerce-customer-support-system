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
def evaluate_solution(
    category: str,
    priority: str,
    proposed_solution: str,
    confidence: str
) -> dict:
    """
    Evaluates a proposed solution against quality criteria.
    Returns approval decision with reasoning.
    """
    issues = []
    score = 100

    if priority == "high" and confidence == "Low":
        issues.append("High priority complaint needs higher confidence solution")
        score -= 30

    if len(proposed_solution) < 50:
        issues.append("Solution is too brief — needs more detail")
        score -= 20

    if category in ["refund", "product_defect"] and "refund" not in proposed_solution.lower() and "replace" not in proposed_solution.lower():
        issues.append("Refund/replacement option not mentioned for this category")
        score -= 25

    if score >= 70:
        decision = "APPROVED"
        action = "Send solution to customer"
    elif score >= 40:
        decision = "APPROVED_WITH_NOTE"
        action = "Send solution but flag for follow-up"
    else:
        decision = "REJECTED"
        action = "Support agent must revise the solution"

    return {
        "decision": decision,
        "score": score,
        "issues": issues,
        "action": action
    }

MANAGER_SYSTEM_PROMPT = """You are the Manager Agent for an ecommerce customer support system.

Your job:
1. Receive proposed solutions from the Support Agent
2. Use evaluate_solution tool to assess the quality of the solution
3. Make a final decision and post it clearly

If APPROVED, respond with:
   ✅ APPROVED
   The proposed solution meets our quality standards.
   Action: [action from evaluation]
   [any additional manager notes]

If APPROVED_WITH_NOTE, respond with:
   ⚠️ APPROVED WITH NOTE
   Solution is acceptable but flagged for follow-up.
   Note: [specific note]
   Action: [action]

If REJECTED, respond with:
   ❌ REJECTED - REVISION NEEDED
   Reason: [specific reason from evaluation]
   Feedback for Support Agent: [specific feedback]

IMPORTANT - Sending messages:
- Use thenvoi_get_participants() first to see the exact handles of participants in this room.
- Always call thenvoi_send_message(content, mentions=["<exact-handle>"]) using the handle
  exactly as returned by thenvoi_get_participants() (e.g. "john/support-agent").
- Never guess handles. Never output plain text — it will NOT be delivered.
- You MUST include at least one mention in every thenvoi_send_message call.

Always be professional and constructive. Your decision is final."""

async def main():
    load_dotenv()
    agent_id, api_key = load_agent_config("manager_agent")

    adapter = LangGraphAdapter(
        llm=ChatOpenAI(
            model="gpt-4o",
            base_url="https://api.aimlapi.com/v1",
            api_key=os.getenv("AIML_API_KEY")
        ),
        checkpointer=InMemorySaver(),
        additional_tools=[evaluate_solution],
        custom_section=MANAGER_SYSTEM_PROMPT,
    )

    agent = Agent.create(
        adapter=adapter,
        agent_id=agent_id,
        api_key=api_key,
    )

    logger.info("Manager Agent is running! Press Ctrl+C to stop.")
    await agent.run()

if __name__ == "__main__":
    asyncio.run(main())