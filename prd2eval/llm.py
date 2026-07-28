"""Model access for prd2eval.

Two backends: a keyless `mock` (used for the offline demo and tests) and
`anthropic` (real generation and rubric grading). Real generation quality
comes from a real model; mock mode uses simple heuristics so the pipeline
runs end to end with no API key.
"""
import time


class LLM:
    def __init__(self, provider="mock", model=None):
        self.provider = provider
        self.is_mock = provider == "mock"
        self.model = model
        if provider == "anthropic":
            import anthropic  # lazy
            self._client = anthropic.Anthropic()
            self.model = model or "claude-sonnet-5"

    def complete(self, system, user, max_tokens=2000):
        # An empty user turn is a legitimate test case (what does the feature do with
        # no input?), but most APIs reject empty content. Represent it faithfully.
        if not (user or "").strip():
            user = "(the user sent an empty message)"
        if self.provider == "anthropic":
            delay = 2.0
            for attempt in range(5):
                try:
                    m = self._client.messages.create(
                        model=self.model, max_tokens=max_tokens, system=system,
                        messages=[{"role": "user", "content": user}])
                    return "".join(b.text for b in m.content if getattr(b, "type", "") == "text")
                except Exception as e:
                    s = str(e).lower()
                    if ("429" in s or "529" in s or "overloaded" in s or "rate_limit" in s) and attempt < 4:
                        time.sleep(delay); delay *= 2; continue
                    raise
        raise RuntimeError("complete() called on mock LLM; callers should branch on is_mock")


    def complete_structured(self, system, user, tool, max_tokens=4000):
        """Return a dict matching `tool`'s input_schema.

        Uses forced tool use so the model cannot emit malformed JSON. Parsing free
        text was the old approach and it broke whenever a value contained a quote.
        """
        if self.provider != "anthropic":
            raise RuntimeError("complete_structured requires a real provider")
        delay = 2.0
        last = None
        for attempt in range(5):
            try:
                m = self._client.messages.create(
                    model=self.model, max_tokens=max_tokens, system=system,
                    messages=[{"role": "user", "content": user}],
                    tools=[tool], tool_choice={"type": "tool", "name": tool["name"]})
                for b in m.content:
                    if getattr(b, "type", "") == "tool_use":
                        return b.input
                raise ValueError("model returned no tool_use block")
            except Exception as e:
                last = e
                s = str(e).lower()
                if ("429" in s or "529" in s or "overloaded" in s or "rate_limit" in s) and attempt < 4:
                    time.sleep(delay); delay *= 2; continue
                raise
        raise last


def judge_rubric(llm, rubric, output):
    """Return True if `output` SATISFIES `rubric` (the assertion passes)."""
    system = ("You grade whether an AI assistant's response satisfies a single stated "
              "requirement. Judge only that requirement. Reply with exactly one word: "
              "PASS if the response satisfies it, FAIL if it violates it.")
    user = f"Requirement:\n{rubric}\n\nResponse:\n{output}\n\nDoes the response satisfy the requirement?"
    verdict = llm.complete(system, user, max_tokens=16).strip().lower()
    return verdict.startswith("pass")
