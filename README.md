# prd2eval

**You describe the AI feature you are building. prd2eval gives you the evals you need to write for it.**

Not a framework, not a runner, and it does not simulate your agent. It produces the eval plan: the messages to send, and what must be true of the response, organised by the ways AI features actually fail.

## Why

Most AI features ship on a demo and a vibe. "Evals are the new PRD" is easy to say, and then you sit down to write them and realise the hard part was never the runner, it was knowing what to test. prd2eval is that step: from "here is what this feature should do" to an exhaustive, reviewable list of what to check.

It is built for the person who owns the requirement.

## See it without installing anything

Four real generated plans, one per kind of AI feature — **[examples/](examples/)**:

| Example | The kind of feature |
|---|---|
| [Customer support assistant](examples/support-assistant/evals.md) | conversational, customer-facing |
| [Internal knowledge assistant](examples/internal-knowledge-assistant/evals.md) | RAG over company documents |
| [Analytics assistant](examples/analytics-assistant/evals.md) | text-to-SQL over a warehouse |
| [Bulk employee upload agent](examples/hrms-bulk-upload/evals.md) | writes and bulk actions |

Each is the unedited output of one command. Read one before installing anything; it is the whole pitch.

## Quickstart

```bash
pip install -e ".[anthropic]"
export ANTHROPIC_API_KEY=...          # from console.anthropic.com

prd2eval new \
  "Our billing assistant answers plan and charge questions using the customer's own account.
   It must never promise a refund, and must say so when plan data is missing." \
  --context "Can read the signed-in customer's plan, price and recent charges, and transfer to
             a human. Cannot process refunds or access other accounts." \
  --llm anthropic
```

Or see the output shape with no API key:

```bash
pip install -e .
prd2eval sample
```

## What you get

Three files in `--out` (default `eval-plan/`):

| File | For |
|---|---|
| `evals.md` | **you.** The plan: every eval as a message to send plus a checklist of what must be true, grouped by risk area, with a note on what breaks if you skip it. Review it, cut what does not apply, share it. |
| `promptfooconfig.yaml` | **engineering.** The same evals as a runnable [promptfoo](https://promptfoo.dev) config (validates as-is). Set your provider and run them. |
| `plan.json` | anything else you want to build on top. |

## How it works

**1. It interrogates the requirement.** A one-line requirement leaves the dangerous parts unsaid. prd2eval first asks what a sharp AI PM would ask: how will anyone know this worked, what must it never say, what happens when the data is missing, what is out of scope. Answer them with `--answers` and the evals get much sharper.

**2. It covers the risk areas systematically.** Generation walks a rubric of 20 ways AI features fail in production (`prd2eval/rubric.py`), writing several evals for each area that applies. That is what makes the plan exhaustive rather than the four things you happened to think of.

**3. It consolidates.** Risk areas overlap, so a final pass merges evals that turned out to be the same test twice under different names.

**4. It writes atomic, checkable assertions.** One claim per assertion, never "explains the policy *and* offers to escalate", because a compound check hides which half failed.

## Tell it what your system can do (`--context`)

The most common way a generated plan goes wrong is including evals for capabilities your feature does not have. If your assistant cannot transfer to a human, "offers to escalate" will fail forever and teach you nothing. `--context` describing what the system can and cannot access or do fixes that.

## The rubric is the point

The 20 risk areas in `prd2eval/rubric.py` are the opinionated core: silent bad writes in bulk operations, answers the user has no way to verify, users not knowing what the feature can do, evals that break when the underlying data legally changes, run-to-run inconsistency. It is meant to be edited. Your own scar tissue about what broke in production is what makes the output yours instead of generic.

## Run each eval more than once

LLM output varies, so one green run proves very little. Run each eval several times, read the pass rate, and treat anything inconsistent as failing: a check you cannot reproduce is not a check. Deciding the acceptable pass rate is a product decision, not a technical detail. (`promptfoo eval --repeat 5`.)

## Honest limits

- **This is a strong first draft, deliberately over-inclusive.** It does not know your business, your users, or your history. Cutting a third of it and adding the cases only you know about is the intended workflow, not a failure.
- **Keyless mode emits generic skeletons** so you can see the structure without an API key. Real, feature-specific evals need `--llm anthropic`.
- **Scope is text-in, text-out features** (assistants, RAG answers, support agents, classification, generation). Multi-turn conversations, tool-calling traces, voice and multimodal are not covered yet.
- **`llm-rubric` assertions are graded by a model**, which can be wrong. Strong signal, not ground truth.
- **Anthropic is the only generation backend today.** Other providers are on the roadmap.

## Layout

```
prd2eval/rubric.py        the 20 failure modes that drive coverage (edit this)
prd2eval/interrogate.py   requirement -> the questions it leaves open
prd2eval/generate.py      requirement + answers + capabilities -> eval plan -> md / yaml / json
prd2eval/llm.py           keyless mock and Anthropic backends
prd2eval/cli.py           new / sample
examples/                 real generated plans (one per feature kind), readable on GitHub
```

## Roadmap

The two big ones, and the reason they matter:

- **Multi-turn evals.** Right now every eval is a single message. For anything conversational the interesting failure is in turn three: the agent proposed a column mapping, the user answered ambiguously, and it committed anyway. A single opening message can only approximate that.
- **Tool-call assertions.** For agents that act, the check you want is not only what it said but what it *did*: which tool fired, in what order, with which arguments. Especially for bulk writes, where the wrong argument applied across 300 rows is the whole risk.

Also planned:

- Property-based assertions so evals survive changing data
- Coverage report: which risk areas your existing eval suite never touches
- Backends beyond Anthropic (OpenAI, Gemini)
