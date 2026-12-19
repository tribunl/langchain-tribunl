"""Shared core for the Tribunl LangChain adapter.

Implements the Tribunl framework adapter shared spec v0.1: common
inputs and outputs, per-run verdict budget, in-process dedupe,
fail-closed release decisions, and PaymentRequired surfacing.
No judge logic lives here; judging is the tribunl SDK and bridge.
"""

from __future__ import annotations

import hashlib
import json
import threading
from typing import Any, Optional

from tribunl import PaymentRequired, TribunlClient, Verdict

SPEC_VERSION = "0.1"

# Published price ladder, used only for the adapter price-cap estimate.
# The server charge is authoritative.
PRICE_ESTIMATE_USD = {"research": 2.0, "code": 2.0, "data": 2.0,
                      "retail": 2.0, "b2b": 25.0}

CHECKLIST_JOB_TYPE = {"core": "research", "retail": "retail",
                      "b2b": "b2b"}

BADGE_BASE_URL = "https://a2a.thetribunl.com/badge"
BADGE_GENERATOR_URL = "https://thetribunl.com/badge/"


class BudgetExceededError(Exception):
    """The per-run verdict budget or price cap would be exceeded.

    Raised before any network call. Nothing was charged.
    """


def derive_job_type(checklist: Optional[str],
                    job_type: Optional[str]) -> str:
    if job_type:
        return job_type
    if checklist:
        return CHECKLIST_JOB_TYPE.get(checklist.strip().lower(),
                                      "research")
    return "research"


def derive_idempotency_key(brief: str, deliverable: str,
                           checklist: Optional[str], job_type: str,
                           job_value_usd: float,
                           sources: Optional[list]) -> str:
    payload = json.dumps(
        {"brief": brief, "deliverable": deliverable,
         "checklist": checklist, "job_type": job_type,
         "job_value_usd": job_value_usd, "sources": sources or []},
        sort_keys=True, default=str)
    return "lc-" + hashlib.sha256(payload.encode()).hexdigest()[:32]


class TribunlCore:
    """Budget, dedupe, and result normalization over TribunlClient."""

    def __init__(self, client: Optional[Any] = None,
                 api_key: Optional[str] = None,
                 base_url: Optional[str] = None,
                 max_verdicts_per_run: int = 3,
                 max_price_usd: Optional[float] = None) -> None:
        if max_verdicts_per_run < 1:
            raise ValueError("max_verdicts_per_run must be at least 1")
        self.client = client or TribunlClient(api_key=api_key,
                                              base_url=base_url)
        self.max_verdicts_per_run = max_verdicts_per_run
        self.max_price_usd = max_price_usd
        self._lock = threading.Lock()
        self._verdicts_used = 0
        self._cache: dict[str, dict] = {}

    @property
    def verdicts_used(self) -> int:
        return self._verdicts_used

    # -- precedent ---------------------------------------------------

    def precedent_check(self, checklist: Optional[str] = None,
                        failure_type: Optional[str] = None,
                        query: Optional[str] = None,
                        limit: int = 5) -> dict:
        raw = self.client.precedent(q=query, rubric=checklist,
                                    check=failure_type,
                                    outcome="reject", limit=limit)
        return normalize_precedent(raw, checklist, failure_type)

    # -- evaluate ------------------------------------------------------

    def evaluate(self, brief: str, deliverable: str,
                 job_value_usd: float,
                 checklist: Optional[str] = None,
                 job_type: Optional[str] = None,
                 sources: Optional[list] = None,
                 idempotency_key: Optional[str] = None) -> dict:
        resolved_type = derive_job_type(checklist, job_type)
        key = idempotency_key or derive_idempotency_key(
            brief, deliverable, checklist, resolved_type,
            job_value_usd, sources)
        with self._lock:
            cached = self._cache.get(key)
            if cached is not None:
                return dict(cached, cached=True)
            estimate = PRICE_ESTIMATE_USD.get(resolved_type, 2.0)
            if (self.max_price_usd is not None
                    and estimate > self.max_price_usd):
                raise BudgetExceededError(
                    f"estimated verdict price ${estimate:.2f} exceeds "
                    f"max_price_usd ${self.max_price_usd:.2f}; "
                    "no call made, nothing charged")
            if self._verdicts_used >= self.max_verdicts_per_run:
                raise BudgetExceededError(
                    f"per-run verdict budget reached "
                    f"({self.max_verdicts_per_run}); no call made, "
                    "nothing charged. Raise max_verdicts_per_run "
                    "in adapter config if this run should judge more.")
            self._verdicts_used += 1
        result = self.client.evaluate(
            brief, deliverable, job_type=resolved_type,
            sources=sources, job_value_usd=job_value_usd,
            rubric=checklist)
        normalized = normalize_evaluate_result(result, checklist)
        if normalized.get("verdict") in ("complete", "reject"):
            with self._lock:
                self._cache[key] = normalized
        return normalized

    # -- reputation ------------------------------------------------------

    def reputation(self, agent_id: str) -> dict:
        from urllib.parse import quote
        record = self.client.reputation(agent_id)
        return {
            "agent_id": agent_id,
            "record": record,
            "badge_url": f"{BADGE_BASE_URL}/"
                         f"{quote(agent_id.strip(), safe='')}.svg",
            "badge_generator_url": BADGE_GENERATOR_URL,
            "note": ("Public record with denominators, not a score. "
                     "An active badge means work survives independent "
                     "checking in public."),
        }


def normalize_precedent(raw: Any, checklist: Optional[str],
                        failure_type: Optional[str]) -> dict:
    raw = raw if isinstance(raw, dict) else {}
    denominator = raw.get("denominator") or {}
    results = []
    for item in raw.get("results") or []:
        if not isinstance(item, dict):
            continue
        checks = item.get("checks") or []
        failed = [c.get("id") for c in checks
                  if isinstance(c, dict)
                  and c.get("result") in ("fail", "failed", "reject")]
        failed += [c for c in (item.get("failed_checks")
                               or item.get("failedChecks") or [])
                   if isinstance(c, str)]
        citation = item.get("citation") or {}
        results.append({
            "verdict_id": (item.get("verdict_id") or item.get("id")
                           or citation.get("leaf")),
            "checklist": (item.get("rubric") or item.get("checklist")
                          or checklist),
            "outcome": item.get("outcome") or item.get("verdict"),
            "failed_checks": sorted(set(failed)),
            "reasoning_excerpt": (item.get("reason_excerpt")
                                  or item.get("reasonExcerpt")
                                  or item.get("reasoning")
                                  or item.get("reason")),
            "judged_at": (item.get("judged_at") or item.get("judgedAt")
                          or item.get("epoch")),
            "receipt_url": (item.get("receipt_url")
                            or item.get("receiptUrl")
                            or citation.get("receipt_url")),
        })
    if results:
        summary = (
            f"{len(results)} past reject(s) shown"
            + (f" under checklist {checklist}" if checklist else "")
            + (f" failing {failure_type}" if failure_type else "")
            + ". Read the reasoning excerpts as evidence of what "
              "failed, fix those failure modes before submitting, "
              "and check judged_at: precedent is history, not a "
              "promise about future verdicts.")
    else:
        summary = ("No matching past rejects found. That is absence "
                   "of precedent, not approval. Submit carefully.")
    return {"checklist": checklist, "failure_type": failure_type,
            "denominator": denominator, "results": results,
            "what_to_avoid": summary}


def normalize_evaluate_result(result: Any,
                              checklist: Optional[str]) -> dict:
    if isinstance(result, PaymentRequired):
        return {
            "status": "payment_required",
            "decision": "hold",
            "checkout_url": result.checkout_url,
            "price": result.price,
            "task_id": result.task_id,
            "checklist": checklist,
            "next_step": ("Nothing has been judged yet. Pay at "
                          "checkout_url, then resume polling the "
                          "same task_id. Hold payment or submission "
                          "until a complete verdict lands."),
        }
    if isinstance(result, Verdict):
        data = result.data or {}
        bundle = result.evidence_bundle or {}
        checks = bundle.get("checks") or data.get("checks") or []
        failed = [c.get("id") for c in checks
                  if isinstance(c, dict)
                  and c.get("result") in ("fail", "failed", "reject")]
        verdict = result.verdict
        return {
            "verdict": verdict,
            "decision": "release" if verdict == "complete" else "hold",
            "failed_checks": failed,
            "reasoning": result.summary,
            "verdict_id": result.task_id or result.job_id,
            "job_id": result.job_id,
            "task_id": result.task_id,
            "leaf": result.leaf,
            "root_status": (data.get("rootStatus")
                            or bundle.get("rootStatus")
                            or "unknown"),
            "receipt_url": result.receipt_url,
            "checklist": checklist,
            "rubric_version": result.rubric_version,
            "price_charged_usd": data.get("priceChargedUsd"),
            "appeal_deadline": data.get("appealDeadline"),
        }
    raise TypeError(
        f"unexpected evaluate result type: {type(result).__name__}")
