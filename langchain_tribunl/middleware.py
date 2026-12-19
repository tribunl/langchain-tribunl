"""Tribunl gate middleware for LangChain v1 agents.

Intercepts named submit or pay tools, evaluates the work first, and
blocks the tool call on reject, payment required, or any error.
Fail closed: the gated tool runs only on a complete verdict.

Requires the middleware extra: pip install "langchain-tribunl[middleware]"
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import Awaitable, Callable
from typing import Any, Optional

from langchain_core.messages import ToolMessage

from ._core import TribunlCore
from .toolkit import TribunlToolkit

try:
    from langchain.agents.middleware import AgentMiddleware
except ImportError:  # pragma: no cover - exercised without extra
    AgentMiddleware = None  # type: ignore[assignment,misc]


def _blocked(request: Any, payload: dict) -> ToolMessage:
    tool_call = getattr(request, "tool_call", {}) or {}
    return ToolMessage(
        content=json.dumps(payload),
        tool_call_id=tool_call.get("id", ""),
        name=tool_call.get("name", ""),
        status="error")


if AgentMiddleware is not None:

    class TribunlGateMiddleware(AgentMiddleware):
        """Verdict before submit or pay, enforced in the agent loop.

        Args:
            toolkit: TribunlToolkit holding key, budget, and dedupe.
                A TribunlCore is also accepted.
            gate_tools: Tool names to gate, for example
                ["submit_work", "release_payment"].
            checklist: Checklist slug to judge against.
            job_value_usd: Job value in USD for gated verdicts.
            job_type: Derived from checklist when omitted.
            brief_arg: Gated tool argument holding the brief.
            deliverable_arg: Gated tool argument holding the work.
            extract: Optional callable(tool_name, args) returning
                (brief, deliverable, sources) for tools whose
                argument names differ.

        On complete, the gated tool runs and the receipt is on
        ``last_receipt``. On anything else the tool does not run and
        the model receives the hold payload as a tool error.
        """

        def __init__(self, toolkit: Any, gate_tools: list[str],
                     checklist: Optional[str] = "core",
                     job_value_usd: float = 100,
                     job_type: Optional[str] = None,
                     brief_arg: str = "brief",
                     deliverable_arg: str = "deliverable",
                     extract: Optional[Callable] = None) -> None:
            super().__init__()
            self._core: TribunlCore = (
                toolkit.core if isinstance(toolkit, TribunlToolkit)
                else toolkit)
            self.gate_tools = list(gate_tools)
            self.checklist = checklist
            self.job_value_usd = job_value_usd
            self.job_type = job_type
            self.brief_arg = brief_arg
            self.deliverable_arg = deliverable_arg
            self.extract = extract
            self.last_receipt: Optional[dict] = None

        def _evaluate(self, request: Any) -> Optional[dict]:
            """Return None to allow, or a hold payload to block."""
            tool_call = getattr(request, "tool_call", {}) or {}
            name = tool_call.get("name")
            if name not in self.gate_tools:
                return None
            args = tool_call.get("args") or {}
            if self.extract is not None:
                brief, deliverable, sources = self.extract(name, args)
            else:
                brief = args.get(self.brief_arg)
                deliverable = args.get(self.deliverable_arg)
                sources = args.get("sources")
            if not brief or not deliverable:
                return {
                    "decision": "hold", "status": "blocked",
                    "reason": (f"gated tool {name} called without "
                               f"{self.brief_arg} and "
                               f"{self.deliverable_arg} arguments; "
                               "nothing was judged, tool not run")}
            try:
                receipt = self._core.evaluate(
                    brief, deliverable, self.job_value_usd,
                    checklist=self.checklist, job_type=self.job_type,
                    sources=sources)
            except Exception as exc:  # fail closed on any error
                return {
                    "decision": "hold", "status": "blocked",
                    "reason": (f"Tribunl evaluation failed "
                               f"({type(exc).__name__}: {exc}); "
                               "tool not run")}
            self.last_receipt = receipt
            if receipt.get("verdict") == "complete":
                return None
            return dict(receipt, status=receipt.get(
                "status", "blocked"),
                reason=("Tribunl verdict is not complete; gated "
                        "tool not run. Fix the failed checks or "
                        "hold payment."))

        def wrap_tool_call(
                self, request: Any,
                handler: Callable[[Any], Any]) -> Any:
            hold = self._evaluate(request)
            if hold is not None:
                return _blocked(request, hold)
            return handler(request)

        async def awrap_tool_call(
                self, request: Any,
                handler: Callable[[Any], Awaitable[Any]]) -> Any:
            hold = await asyncio.to_thread(self._evaluate, request)
            if hold is not None:
                return _blocked(request, hold)
            return await handler(request)

else:  # pragma: no cover - exercised without extra

    class TribunlGateMiddleware:  # type: ignore[no-redef]
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            raise ImportError(
                "TribunlGateMiddleware needs LangChain v1: "
                'pip install "langchain-tribunl[middleware]"')
