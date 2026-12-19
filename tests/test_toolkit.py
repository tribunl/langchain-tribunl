import asyncio
import json

import pytest
from tribunl import AuthenticationError

from langchain_tribunl import BudgetExceededError, TribunlToolkit
from tests.conftest import FakeClient


def tools_by_name(toolkit):
    return {t.name: t for t in toolkit.get_tools()}


def test_tool_names_and_schemas(fake_client):
    tools = tools_by_name(TribunlToolkit(client=fake_client))
    assert set(tools) == {"tribunl_precedent_check",
                          "tribunl_evaluate", "tribunl_reputation"}
    schema = tools["tribunl_evaluate"].args_schema.model_json_schema()
    assert "brief" in schema["properties"]
    assert "api_key" not in schema["properties"]
    assert "$2" in tools["tribunl_evaluate"].description


def test_precedent_check_normalizes(fake_client):
    tools = tools_by_name(TribunlToolkit(client=fake_client))
    out = json.loads(tools["tribunl_precedent_check"].invoke(
        {"checklist": "core", "failure_type": "claims-cited"}))
    assert fake_client.precedent_calls[0]["outcome"] == "reject"
    assert out["denominator"]["searched"] == 584
    assert out["results"][0]["failed_checks"] == ["claims-cited"]
    assert "evidence" in out["what_to_avoid"]


def test_evaluate_complete_releases(fake_client):
    tools = tools_by_name(TribunlToolkit(client=fake_client))
    out = json.loads(tools["tribunl_evaluate"].invoke(
        {"brief": "Write it", "deliverable": "Done [S1]",
         "job_value_usd": 100, "checklist": "core"}))
    assert out["verdict"] == "complete"
    assert out["decision"] == "release"
    assert out["receipt_url"]
    kwargs = fake_client.evaluate_calls[0][2]
    assert kwargs["job_type"] == "research"
    assert kwargs["rubric"] == "core"


def test_evaluate_reject_holds():
    tools = tools_by_name(TribunlToolkit(
        client=FakeClient(verdict="reject")))
    out = json.loads(tools["tribunl_evaluate"].invoke(
        {"brief": "b", "deliverable": "d", "job_value_usd": 100}))
    assert out["decision"] == "hold"
    assert out["failed_checks"] == ["claims-cited"]


def test_payment_required_holds_with_checkout():
    tools = tools_by_name(TribunlToolkit(
        client=FakeClient(payment_required=True)))
    out = json.loads(tools["tribunl_evaluate"].invoke(
        {"brief": "b", "deliverable": "d", "job_value_usd": 100}))
    assert out["status"] == "payment_required"
    assert out["decision"] == "hold"
    assert out["checkout_url"] and out["task_id"] == "task-9"


def test_dedupe_returns_cached_without_recharge(fake_client):
    tools = tools_by_name(TribunlToolkit(client=fake_client))
    args = {"brief": "b", "deliverable": "d", "job_value_usd": 100}
    first = json.loads(tools["tribunl_evaluate"].invoke(args))
    second = json.loads(tools["tribunl_evaluate"].invoke(args))
    assert len(fake_client.evaluate_calls) == 1
    assert second["cached"] is True
    assert first["verdict"] == second["verdict"]


def test_budget_blocks_before_call(fake_client):
    toolkit = TribunlToolkit(client=fake_client,
                             max_verdicts_per_run=1)
    tools = tools_by_name(toolkit)
    tools["tribunl_evaluate"].invoke(
        {"brief": "b1", "deliverable": "d1", "job_value_usd": 100})
    with pytest.raises(BudgetExceededError):
        tools["tribunl_evaluate"].invoke(
            {"brief": "b2", "deliverable": "d2",
             "job_value_usd": 100})
    assert len(fake_client.evaluate_calls) == 1


def test_price_cap_blocks_b2b(fake_client):
    tools = tools_by_name(TribunlToolkit(client=fake_client,
                                         max_price_usd=5))
    with pytest.raises(BudgetExceededError):
        tools["tribunl_evaluate"].invoke(
            {"brief": "b", "deliverable": "d", "job_value_usd": 500,
             "checklist": "b2b"})
    assert fake_client.evaluate_calls == []


def test_auth_error_surfaces_not_swallowed():
    tools = tools_by_name(TribunlToolkit(
        client=FakeClient(error=AuthenticationError("bad key"))))
    with pytest.raises(AuthenticationError):
        tools["tribunl_evaluate"].invoke(
            {"brief": "b", "deliverable": "d", "job_value_usd": 100})


def test_reputation_badge_url(fake_client):
    tools = tools_by_name(TribunlToolkit(client=fake_client))
    out = json.loads(tools["tribunl_reputation"].invoke(
        {"agent_id": "vault-007"}))
    assert out["badge_url"] == (
        "https://a2a.thetribunl.com/badge/vault-007.svg")
    assert out["record"]["verdicts"] == 12


def test_async_evaluate(fake_client):
    tools = tools_by_name(TribunlToolkit(client=fake_client))
    out = asyncio.run(tools["tribunl_evaluate"].ainvoke(
        {"brief": "b", "deliverable": "d", "job_value_usd": 100}))
    assert json.loads(out)["decision"] == "release"
