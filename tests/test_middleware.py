import asyncio
import json

import pytest

pytest.importorskip("langchain")

from langchain_core.messages import ToolMessage  # noqa: E402
from tribunl import JudgingFailedError  # noqa: E402

from langchain_tribunl import TribunlGateMiddleware, TribunlToolkit  # noqa: E402
from tests.conftest import FakeClient  # noqa: E402


class FakeRequest:
    def __init__(self, name="release_payment", args=None):
        self.tool_call = {"name": name, "id": "call-1",
                          "args": args or {"brief": "b",
                                           "deliverable": "d"}}
        self.tool = None
        self.state = {}
        self.runtime = None


def make_gate(client):
    return TribunlGateMiddleware(
        TribunlToolkit(client=client),
        gate_tools=["release_payment", "submit_work"],
        checklist="core", job_value_usd=100)


def test_complete_allows_tool():
    gate = make_gate(FakeClient(verdict="complete"))
    ran = []
    result = gate.wrap_tool_call(
        FakeRequest(),
        lambda req: ran.append(True) or ToolMessage(
            content="paid", tool_call_id="call-1"))
    assert ran == [True]
    assert result.content == "paid"
    assert gate.last_receipt["decision"] == "release"


def test_reject_blocks_tool():
    gate = make_gate(FakeClient(verdict="reject"))
    ran = []
    result = gate.wrap_tool_call(
        FakeRequest(), lambda req: ran.append(True))
    assert ran == []
    assert result.status == "error"
    payload = json.loads(result.content)
    assert payload["decision"] == "hold"
    assert payload["failed_checks"] == ["claims-cited"]


def test_error_blocks_tool_fail_closed():
    gate = make_gate(FakeClient(error=JudgingFailedError("down")))
    ran = []
    result = gate.wrap_tool_call(
        FakeRequest(), lambda req: ran.append(True))
    assert ran == []
    assert json.loads(result.content)["decision"] == "hold"


def test_payment_required_blocks_tool():
    gate = make_gate(FakeClient(payment_required=True))
    ran = []
    result = gate.wrap_tool_call(
        FakeRequest(), lambda req: ran.append(True))
    assert ran == []
    payload = json.loads(result.content)
    assert payload["status"] == "payment_required"
    assert payload["checkout_url"]


def test_missing_args_blocks_without_judging():
    client = FakeClient()
    gate = make_gate(client)
    result = gate.wrap_tool_call(
        FakeRequest(args={"amount": 100}), lambda req: None)
    assert result.status == "error"
    assert client.evaluate_calls == []


def test_ungated_tool_passes_through():
    client = FakeClient()
    gate = make_gate(client)
    result = gate.wrap_tool_call(
        FakeRequest(name="search_web", args={"q": "x"}),
        lambda req: ToolMessage(content="ok", tool_call_id="call-1"))
    assert result.content == "ok"
    assert client.evaluate_calls == []


def test_async_reject_blocks():
    gate = make_gate(FakeClient(verdict="reject"))
    ran = []

    async def handler(req):
        ran.append(True)

    result = asyncio.run(gate.awrap_tool_call(FakeRequest(), handler))
    assert ran == []
    assert result.status == "error"
