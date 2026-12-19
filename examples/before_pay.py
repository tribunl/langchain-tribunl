"""Before pay with a real agent. Requires TRIBUNL_API_KEY and a model.

The gate middleware evaluates before release_payment can run.
Reject or error blocks the payment tool. Complete lets it run.
"""

import os

from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_tribunl import TribunlGateMiddleware, TribunlToolkit


@tool
def release_payment(brief: str, deliverable: str, amount_usd: float) -> str:
    """Release payment for delivered work. Gated by Tribunl."""
    # Your rail executes here. Tribunl never holds or moves funds.
    return f"released ${amount_usd:.2f}"


def build_agent(model):
    toolkit = TribunlToolkit(
        api_key=os.environ["TRIBUNL_API_KEY"],
        max_verdicts_per_run=3)
    return create_agent(
        model,
        tools=[*toolkit.get_tools(), release_payment],
        middleware=[TribunlGateMiddleware(
            toolkit, gate_tools=["release_payment"],
            checklist="core", job_value_usd=100)])
