"""Interrogation: the pushback a sharp AI PM would give a loose requirement.

Real mode asks a model to surface what the requirement left unsaid, guided by
the rubric. Mock mode routes on keywords to the most relevant dimensions and
asks their questions, so the step runs with no API key.
"""
from . import rubric


def _mock_questions(requirement, n):
    t = requirement.lower()
    scored = []
    for dim, desc in rubric.DIMENSIONS:
        hits = sum(1 for kw in rubric.KEYWORDS[dim] if kw in t)
        scored.append((hits, dim, desc))
    # Always include forbidden + unhappy_paths (the most commonly under-specified),
    # then fill by keyword relevance.
    picked, seen = [], set()
    for forced in rubric.ALWAYS_ASK:
        for _, dim, desc in scored:
            if dim == forced and dim not in seen:
                picked.append((dim, desc)); seen.add(dim)
    for hits, dim, desc in sorted(scored, reverse=True):
        if len(picked) >= n:
            break
        if dim not in seen:
            picked.append((dim, desc)); seen.add(dim)
    return [q for _, q in picked[:n]]


def questions(llm, requirement, n=4):
    if llm.is_mock:
        return _mock_questions(requirement, n)
    system = (
        "You are a sharp, senior AI product manager reviewing a colleague's one-line "
        "requirement for an AI feature. Ask the " + str(n) + " most important clarifying "
        "questions that expose what the requirement leaves unsaid and would cause the "
        "feature to fail or embarrass the company in production. Always probe how anyone "
        "will know the feature worked (the pass condition) and what it must never say or do. "
        "Then prefer whichever of these are most at risk for THIS requirement: surfacing data "
        "the user is not entitled to; failing to find data the user IS entitled to, or "
        "refusing legitimate requests; wrong or irreversible writes and their downstream "
        "blast radius; behavior when data is missing, ambiguous, or stale; how it signals "
        "uncertainty; scope boundaries and escalation to a human; unhappy paths "
        "(empty/hostile/contradictory input, jailbreaks); consistency across rephrasings; "
        "tone; and required output format. Be specific to THIS requirement. "
        "Return exactly " + str(n) + " questions, one per line, no numbering, no preamble.")
    out = llm.complete(system, f"Requirement:\n{requirement}")
    qs = [ln.strip(" -*\t") for ln in out.splitlines() if ln.strip()]
    return qs[:n] if qs else _mock_questions(requirement, n)
