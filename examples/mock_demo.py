"""Runnable demo against a mock client. No network, no spend.

    python examples/mock_demo.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tests"))

from conftest import FakeClient  # noqa: E402
from langchain_tribunl import TribunlGateMiddleware, TribunlToolkit  # noqa: E402


def main() -> None:
    toolkit = TribunlToolkit(client=FakeClient(verdict="reject"))
    tools = {t.name: t for t in toolkit.get_tools()}

    print("Before submit, precedent check:")
    print(tools["tribunl_precedent_check"].invoke(
        {"checklist": "core", "failure_type": "claims-cited"}))

    print("\nBefore pay, gate middleware blocks release_payment:")

    class Request:
        tool_call = {"name": "release_payment", "id": "call-1",
                     "args": {"brief": "Write the brief",
                              "deliverable": "Uncited claim."}}

    gate = TribunlGateMiddleware(
        toolkit, gate_tools=["release_payment"],
        checklist="core", job_value_usd=100)
    result = gate.wrap_tool_call(
        Request(), lambda req: "PAID (should not happen)")
    print(json.dumps(json.loads(result.content), indent=2))
    print("\nrelease_payment did not run. Decision: hold.")


if __name__ == "__main__":
    main()
