"""Fake Tribunl client: no network, no judge spend."""

import pytest
from tribunl import PaymentRequired, Verdict


def make_verdict(verdict="complete"):
    checks = [{"id": "claims-cited",
               "result": "pass" if verdict == "complete" else "fail",
               "detail": "ok"}]
    return Verdict(
        verdict=verdict,
        summary=f"Verdict: {verdict}.",
        data={"verdict": verdict, "leaf": "0x" + "ab" * 32,
              "receiptUrl": "https://thetribunl.com/feed",
              "rubricVersion": "0.2"},
        leaf="0x" + "ab" * 32, job_id=7, task_id="task-1",
        rubric_version="0.2",
        receipt_url="https://thetribunl.com/feed",
        evidence_bundle={"jobId": 7, "checks": checks})


class FakeClient:
    def __init__(self, verdict="complete", error=None,
                 payment_required=False):
        self.verdict = verdict
        self.error = error
        self.payment_required = payment_required
        self.evaluate_calls = []
        self.precedent_calls = []

    def precedent(self, **kwargs):
        self.precedent_calls.append(kwargs)
        return {
            "denominator": {"searched": 584, "matched": 98,
                            "complete": 0, "reject": 98},
            "results": [{
                "outcome": "reject", "rubric": "core",
                "checks": [{"id": "claims-cited", "result": "fail"}],
                "reason_excerpt": "Header claim had no citation.",
                "epoch": "2026-12-16",
                "citation": {"leaf": "0x" + "cd" * 32},
            }],
        }

    def evaluate(self, brief, deliverable, **kwargs):
        self.evaluate_calls.append((brief, deliverable, kwargs))
        if self.error is not None:
            raise self.error
        if self.payment_required:
            return PaymentRequired(
                checkout_url="https://checkout.example/pay",
                task_id="task-9", price="$2.00", client=self)
        return make_verdict(self.verdict)

    def reputation(self, agent_id, history=None):
        return {"agent": agent_id, "verdicts": 12, "complete": 10,
                "reject": 2}


@pytest.fixture
def fake_client():
    return FakeClient()
