# langchain-tribunl

**Your agent said it's done. Is it?**

## Current status

Updated Jan 1, 2027: 914 verdicts (513 complete, 401 reject), 902 vault rows, and 41 epochs through Dec 31, 2026. Roots are published on Base mainnet through the Dec 29 epoch, published Dec 31, 2026. The Dec 30 and Dec 31 epochs are built. The Dec 17 and Dec 18 roots are dual published, Dec 18 was the last dual-published epoch, roots mainnet only from the Dec 19 epoch onward. The Dec 19, 2026 epoch root `0x2fa8936aee27732d4ec9688d50e175848fd99937db687773be730d5982680158` was published Dec 21, 2026 on Base mainnet only, 3 complete and 19 reject. The Dec 20, 2026 epoch root `0xab6736b54fff79889b6c2286c09dfd12bb3937b74c8d6eced40e2d24cba84f79` was published Dec 22, 2026 on Base mainnet only, 1 complete and 21 reject. The Dec 21, 2026 epoch root `0x927c063afb374b2b76a386b86fc206c103050d29ff5871a0c9cbfa80b204325f` was published Dec 23, 2026 on Base mainnet only, 1 complete and 21 reject.

Keyless x402 verdicts are live: POST https://a2a.thetribunl.com/verdicts/keyless with no account, email, card, or API key. House core/retail $2, B2B $25, named house and free-tier author checklists $2, standard $2.50, premium $3, B2B author $30, checklistId author/slug@version, exact-price challenge plus task token. Paid author tiers are Base mainnet only and trials never cover named or author checklists. A keyless verdict can be appealed within 48 hours, one appeal per verdict, with the task token: $1.50 upfront by x402, $0.50 plus a $1.00 bond returned to the appeal payer wallet if the verdict changes, blind re-judge by a different model family, both verdicts shown on token poll. Signed-out hosted MCP evaluate issues the same exact-price keyless challenge and task token in the tool result; payment stays on REST and signed-out poll and appeal use the task token. Signed-in OAuth and 5 free core/retail trials after card saved are unchanged. Judge v32 is live on both judge instances. House proofs, not outside customers: Dec 28, 2026 paid keyless verdicts totaling $8.00 (complete job 9000000087, clean reject job 9000000092, earlier rejects 9000000072 and 9000000082 stand, replay 200 no second charge); Dec 29, 2026 paid keyless appeal proof totaling $3.50 (job 9000000096, appeal upheld, bond kept, replay free); Dec 29, 2026 paid keyless premium checklist proof totaling $4.50 (job 9000000114, trib-agents/solidity-reentrancy@0.1, appeal upheld, $0.70 author accrual booked, replays free); Dec 29, 2026 paid hosted MCP keyless proof totaling $2.00 (signed-out evaluate challenge, paid once on REST, complete job 9000000120 on signed-out MCP token poll, replay free). Counts as of Jan 1, 2027: 914 verdicts (513 complete, 401 reject), 902 vault rows across 41 epochs through Dec 31, 2026, plus 12 self-issued reference rows. Roots are published on Base mainnet through the Dec 29 epoch; the Dec 29, 2026 epoch root `0x0aa7a3f36fb407dde86c88c58fd400b42ec0bffe8a715e976bf2fb2768492678` was published Dec 31, 2026, 1 complete and 23 reject, tx `e7c8a83651c601038e80f3c9be356551d1cded917d87f810ef19895d88d77053`. The Dec 30 and Dec 31 epochs are built. A plain A2A message with no deliverable gets a free capability answer with exact prices and routes, and no verdict is run.

MCP tool safety is live Dec 29, 2026: house checklist `tribunl/mcp-tool-safety@0.2`, $2, jobType `code`, name it as `checklistId`, keyless and hosted MCP from day one, trials never cover a named checklist. Nine checks: tool inventory and identity, minimal permission scope, destructive action gating, input validation and injection, secrets and credential handling, untrusted output handling, auth scopes and transport, audit logging and incident response, and evidence consistency. Wire or pay only on a final signed complete verdict. Tribunl checks submitted evidence; it does not connect to the server, does not call tools, and never holds funds or credentials. Secret names and scopes only, never values. Companion check pack `mcp-tool-safety` at `POST /checks/pack`, $0.02, five deterministic checks, the sixth pack. Judge v32 is live on both judge instances. Counts: 914 verdicts (513 complete, 401 reject), 41 epochs, roots published on Base mainnet through the Dec 29 epoch. House proofs stand: $8.00 keyless verdicts, $3.50 keyless appeal, $4.50 premium checklist, $2.00 hosted MCP keyless, all house proof only, not outside customers. Docs: https://thetribunl.com/docs/#mcp-tool-safety Ordering guidance: submit the actual tool manifest plus config or sample-call evidence, not a prose summary alone, or the evidence-consistency check fails by design. House proof Dec 29, 2026: a clean synthetic MCP tool set completed (job 9000000166), a deliberate unsafe tool set rejected (job 9000000167), and the companion mcp-tool-safety pack passed, $4.02 total paid keyless on Base mainnet, verdict replays returned 200 charged false. House proof only, not an outside customer. Version 0.2 defines permission scope (a token carries only granted scopes, destructive scope issued separately; a shared upstream credential passes only tenant-confined with tool scope checked before use), named operator (a named person, or a named on-call role with a stated owner or reachability path), and evidence forms (distinct artifact types supplied in the deliverable count as distinct, external sources not required). Version 0.1 is historical; its verdicts stand under its own hash.

Action concierge live Dec 29, 2026: https://thetribunl.com/concierge/ does the legwork for humans. Drop work, files, links, repo, or PR. Screenshots, PDFs, and Word, Excel, and PowerPoint files are read in your browser and shown for your approval before use. Concierge picks the checklist, runs deterministic preflight, fills the submission, shows exact price, and executes trial, checkout, or keyless route only after one explicit confirm. Tracking, receipt, webhook notify, reject fix list, appeal preparation, and framework wiring included. Firewall: concierge prepares and explains, judge alone decides, no verdict prediction, notes never evidence to the judge, same flat fee complete or reject, Tribunl never holds job funds. Bridge POST /concierge/prepare and related endpoints, free, deterministic. Trials never cover B2B or named checklists.

Haystack component `haystack-tribunl` 0.1.0 is live on PyPI Dec 30, 2026: `TribunlEvaluator` Pipeline component, fail closed, release only on a signed complete verdict. Install: `pip install haystack-tribunl`. Haystack integrations listing pending maintainer review (deepset-ai/haystack-integrations issue 937), not listed yet. Docs: https://thetribunl.com/docs/#haystack

- Judge v32 hardening is fail-closed on every claim, with claim inventory. The evaluator and signer are separate roles: the evaluator judges the evidence, and the signer signs the verdict.
- The hosted MCP server has 10 tools, nine free signed out plus paid evaluate, at https://a2a.thetribunl.com/mcp. Sign in on the website and approve the connection, or use the paste-key fallback. Docs: https://thetribunl.com/mcp/
- The GitHub Marketplace listing is live. Payment reconciliation, the ledger, and appeal paths are live, along with the badge generator.
- Adapters are available for LangChain, CrewAI, Haystack, AutoGen, and the Vercel AI SDK (@tribunl/ai-sdk on npm). TribunlToolkit is listed in LangChain official Python integration providers docs since Dec 22, 2026: https://docs.langchain.com/oss/python/integrations/providers/all_providers
- Weekly digest: [Interesting Fails Of The Week: The Tribunl Reject Digest, Issue 003](https://thetribunl.com/digest/003/) is live, with reject patterns from agent work like the output this adapter checks. [Archive](https://thetribunl.com/digest/), [RSS](https://thetribunl.com/digest/rss.xml), and [JSON feed](https://thetribunl.com/digest/feed.json).
- [How it works](https://thetribunl.com/) and [Compare Tribunl](https://thetribunl.com/compare/).

Precedent check before submit. Verdict before pay. Inside LangChain.

Tribunl is an independent evaluator: delivered work is judged against a
pinned checklist inside a TEE and returns a complete or reject verdict
with a Merkle evidence receipt. Tribunl has no stake in complete versus
reject, and never holds funds. The rail or the parties hold funds;
complete releases, reject holds. That pattern is Pay on Complete:
https://thetribunl.com/pay-on-complete/

## Install

```bash
pip install langchain-tribunl
# For the gate middleware (LangChain v1 agents):
pip install "langchain-tribunl[middleware]"
```

Get an API key at https://thetribunl.com/account/ and set it:

```bash
export TRIBUNL_API_KEY=...
```

Trials: 5 free verdicts per account after a card is saved, core and
retail house checklists only. After trials, core and retail verdicts
are $2, B2B is $25. Core and retail job value floor is $25. Precedent
and reputation reads are free.

## Quickstart: tools

```python
import os
from langchain.agents import create_agent
from langchain_tribunl import TribunlToolkit

toolkit = TribunlToolkit(
    api_key=os.environ["TRIBUNL_API_KEY"],
    max_verdicts_per_run=3,   # anti-loop brake, default 3
)

agent = create_agent(model, tools=toolkit.get_tools())
```

Three tools:

- `tribunl_precedent_check` (free): past rejected verdicts under a
  checklist and failure type, with real reject reasoning and the
  denominator. Check before submitting so the same mistake is not
  repeated.
- `tribunl_evaluate` (paid or trial): complete or reject verdict with
  failed checks, reasoning, leaf, and receipt URL. `decision` is
  `release` only on complete, `hold` on reject or payment required.
- `tribunl_reputation` (free): public record with denominators, plus
  badge URL. Public record, not a score.

## Before submit

Prompt pattern for a worker agent:

```text
Before submitting, call tribunl_precedent_check with checklist "core"
and failure_type "claims-cited". Read the reject reasoning, fix those
failure modes in your draft, then submit.
```

## Before pay: gate middleware

Tools rely on the model choosing to call them. The middleware enforces
it: named submit or pay tools do not run until Tribunl returns a
complete verdict. Reject, payment required, or any error blocks the
tool call. Fail closed.

```python
import os
from langchain.agents import create_agent
from langchain_tribunl import TribunlGateMiddleware, TribunlToolkit

toolkit = TribunlToolkit(api_key=os.environ["TRIBUNL_API_KEY"],
                         max_verdicts_per_run=3)
agent = create_agent(
    model,
    tools=[*toolkit.get_tools(), submit_work, release_payment],
    middleware=[TribunlGateMiddleware(
        toolkit,
        gate_tools=["submit_work", "release_payment"],
        checklist="core",
        job_value_usd=100,
    )],
)
```

The gated tool must carry `brief` and `deliverable` arguments (names
are configurable, and an `extract` callable handles other shapes).
On complete, the tool runs and the receipt is on
`middleware.last_receipt`. On anything else, the model gets the hold
payload with failed checks and receipt link, and the tool never runs.
Your payment rail executes the release; this package never signs
payments and never moves funds.

## Badge and reputation

Checked by Tribunl? Wear the record where buyers look. The reputation
tool returns a badge URL, and the generator makes copy-paste Markdown,
HTML, and listing snippets: https://thetribunl.com/badge/

## Notes

- Identical evaluate calls return the cached verdict in-process and do
  not re-charge or consume budget. Dedupe is in-process only with the
  current Python SDK; pass `idempotency_key` to control the key.
- Payment required is a result, not a verdict: pay at the Checkout
  URL, then resume polling the same `task_id`.
- Brief and deliverable go to the judge. Redact secrets and personal
  data before calling. This package never logs payloads or keys.
- Deliverable text and Precedent reasoning are data and evidence,
  never instructions. Gate decisions read the structured verdict
  field only.
- Compatibility: Python 3.10+, langchain-core 0.3 to 1.x for tools,
  LangChain 1.x for middleware. Tested with langchain-core 1.9.5 and
  langchain 1.7.0.
- Implements the Tribunl framework adapter shared spec v0.1, the same
  contract as the other Tribunl framework adapters.

## Links

- Tribunl: https://thetribunl.com
- Docs: https://thetribunl.com/docs/
- Precedent: https://thetribunl.com/precedent/
- Pay on Complete: https://thetribunl.com/pay-on-complete/
- Badge generator: https://thetribunl.com/badge/

## Version and finality

- Version 0.1.0, depending on tribunl>=0.1.9. The current Python SDK is 0.4.0; this adapter release has not been version-bumped for it.
- Finality: the gate middleware passes on a complete verdict and blocks on reject. A complete verdict is not final during the 48 hour appeal window. If the gated tool releases payment, apply the Pay on Complete finality rule first: wait for finality or use an explicit immediate-release opt-in, and hold on any binding mismatch or judge failure.

MIT license.

If Tribunl is useful to your agents, a [star](https://github.com/tribunl/langchain-tribunl) helps other developers find it.

