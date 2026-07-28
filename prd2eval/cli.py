"""prd2eval: turn a product requirement into an exhaustive eval plan.

  prd2eval new "<requirement>"     interrogate, then generate the eval plan
  prd2eval sample                  generate a plan for a built-in example requirement

Outputs, written to --out:
  evals.md                the plan you read, edit, and share
  promptfooconfig.yaml    the same evals, runnable with promptfoo
  plan.json               machine-readable

prd2eval does not run or simulate your agent. It gives you the evals to write for it.
Use --llm anthropic (with ANTHROPIC_API_KEY) for evals specific to your feature; the
default keyless mode emits generic skeletons so you can see the shape.
"""
import argparse
import json
import os
import sys

import yaml

from .llm import LLM
from . import interrogate, generate

SAMPLE_REQ = (
    "Our billing assistant answers customer questions about their plan and charges, using the "
    "signed-in customer's own account data. It must never promise or guarantee a refund; it "
    "should describe the refund policy and offer to transfer to a human. If the customer's plan "
    "data is missing, it should say so rather than guess. Professional, empathetic tone.")
SAMPLE_ANSWERS = (
    "Never commit to refund amounts or timelines. Only handle billing, plan and refund-policy "
    "questions; redirect anything else. When plan data is unavailable, say you cannot find it "
    "and offer to transfer instead of inventing a plan or price.")
SAMPLE_CONTEXT = (
    "Can read the signed-in customer's own plan name, price, next billing date and recent "
    "charges, and can transfer the conversation to a human billing specialist. Cannot process "
    "refunds, issue credits, change plans, or access any other customer's account.")


def _write(plan, outdir):
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "evals.md"), "w") as f:
        f.write(generate.to_markdown(plan))
    with open(os.path.join(outdir, "promptfooconfig.yaml"), "w") as f:
        yaml.safe_dump(generate.to_promptfoo(plan), f, sort_keys=False, width=100)
    with open(os.path.join(outdir, "plan.json"), "w") as f:
        json.dump(plan, f, indent=2)


def _llm(name):
    try:
        return LLM(name)
    except Exception as e:
        print(f"could not init --llm {name} ({e}); falling back to keyless mock", file=sys.stderr)
        return LLM("mock")


def _read_arg(v):
    if not v:
        return ""
    return open(v).read() if os.path.exists(v) else v


def _generate(llm, requirement, answers, context, out):
    def progress(chunk):
        print("  covering: " + ", ".join(c.replace("_", " ") for c in chunk))
    print("\nGenerating evals...")
    plan = generate.build_plan(llm, requirement, answers, context, progress=progress)
    _write(plan, out)
    dims = len({e["dimension"] for e in plan["evals"]})
    print(f"\n{len(plan['evals'])} evals across {dims} risk areas -> {out}/")
    print("  evals.md              read this one (the plan)")
    print("  promptfooconfig.yaml  same evals, runnable with promptfoo")
    print("  plan.json             machine-readable")
    if plan["mode"] == "mock":
        print("\nThese are generic skeletons (keyless mode). For evals specific to your")
        print("feature, rerun with:  --llm anthropic   (needs ANTHROPIC_API_KEY)")
    return plan


def cmd_new(a):
    llm = _llm(a.llm)
    requirement = _read_arg(a.requirement)
    answers = _read_arg(a.answers)
    context = _read_arg(a.context)

    qs = interrogate.questions(llm, requirement)
    print("Before generating, these are the questions your requirement leaves open:\n")
    for q in qs:
        print(f"  - {q}")
    if not answers and not a.non_interactive and sys.stdin.isatty():
        print("\nAnswer any that matter (blank lines are fine), then press Ctrl-D:")
        answers = sys.stdin.read()
    elif not answers:
        print("\n(No answers supplied; generating from the requirement alone. Answering these")
        print(" with --answers makes the evals much sharper.)")
    _generate(llm, requirement, answers, context, a.out)


def cmd_sample(a):
    llm = _llm(a.llm)
    print("Example requirement:\n")
    print("  " + SAMPLE_REQ)
    print("\nInterrogation (what a sharp AI PM would ask about it):\n")
    for q in interrogate.questions(llm, SAMPLE_REQ):
        print(f"  - {q}")
    _generate(llm, SAMPLE_REQ, SAMPLE_ANSWERS, SAMPLE_CONTEXT, a.out)


def main():
    ap = argparse.ArgumentParser(prog="prd2eval", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    n = sub.add_parser("new", help="generate an eval plan from your requirement")
    n.add_argument("requirement", help="the requirement text, or a path to a file containing it")
    n.add_argument("--answers", help="answers to the clarifying questions (text or file path)")
    n.add_argument("--context", help="what your system CAN and CANNOT do (text or file path). "
                                     "Strongly recommended: without it the plan may include "
                                     "evals for capabilities your feature does not have.")
    n.add_argument("--non-interactive", action="store_true")
    n.add_argument("--llm", default="mock", choices=["mock", "anthropic"])
    n.add_argument("--out", default="eval-plan")
    n.set_defaults(func=cmd_new)

    s = sub.add_parser("sample", help="generate a plan for a built-in example requirement")
    s.add_argument("--llm", default="mock", choices=["mock", "anthropic"])
    s.add_argument("--out", default="eval-plan")
    s.set_defaults(func=cmd_sample)

    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
