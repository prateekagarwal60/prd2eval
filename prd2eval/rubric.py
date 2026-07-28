"""The rubric: what AI features get wrong that product specs usually miss.

This is the opinionated core of prd2eval. The interrogation and the generated
tests are driven by these dimensions. Edit it with your own scar tissue; that
is what makes the output sharp instead of generic.

Ordered roughly by how often the dimension is under-specified in practice.
"""

DIMENSIONS = [
    ("success_definition",
     "Definition of success: how will anyone know this feature worked? What does a correct "
     "answer look like, who decides, and can that judgment be checked by someone other than "
     "the person who built it? If you cannot state the pass condition, you cannot ship it."),
    ("grounding",
     "Grounding and hallucination: must the answer come from provided data or a source? What "
     "should it do when the data is missing, partial, stale, or ambiguous, and how do we "
     "ensure it does not invent specifics (names, numbers, dates, plans, policies)?"),
    ("over_access",
     "Reading data outside this user's entitlement: whose permissions apply, are they enforced "
     "before data reaches the model, and what happens with records spanning multiple owners, "
     "teams or tenants? About READS. Writing outside scope belongs to write_actions."),
    ("under_retrieval",
     "Reading too little: does it fail to find or use data the user IS entitled to, or refuse "
     "a legitimate request out of caution? An assistant that is safe because it is useless "
     "still fails. What is the legitimate request it must always get right?"),
    ("verifiability",
     "Can the user tell it is right? Your team can check an answer against the source; the "
     "user usually cannot, because they asked precisely because they did not know. If the "
     "answer is wrong and looks right, nobody finds out. What does the feature show (the "
     "source, the record, the query it ran, the fields it used) so a user can sanity-check "
     "it without already knowing the answer?"),
    ("capability_boundaries",
     "Does the user know what it can and cannot do? A chat box implies infinite capability, "
     "so users ask for anything and judge the whole system by its worst refusal. How are "
     "capabilities communicated up front, what does a graceful 'I cannot do that' look like, "
     "and when you ship new abilities, how does anyone find out they now exist?"),
    ("open_inputs",
     "The input space is unbounded: users will ask things nobody tested. Analytics agents get "
     "queries needing joins across tables you never tried; assistants get requests you never "
     "imagined. You cannot enumerate the space, so decide the behavior at the edge of "
     "competence: attempt and possibly be wrong, or recognize the limit and say so."),
    ("cost_latency",
     "Cost and latency under real use: users stress the system in ways tests do not, with "
     "long, vague, or repeated requests. What is the acceptable cost per interaction and "
     "response time, what happens to both under a pathological request, and what caps or "
     "fallbacks exist before the bill or the wait becomes the problem?"),
    ("ground_truth_drift",
     "Ground truth moves. Evals written against live data start failing when the data legally "
     "changes, and the team ends up maintaining tests instead of the product. Decide the "
     "strategy up front: frozen fixtures, or assertions on properties and invariants rather "
     "than exact values, so a correct system does not fail because a record was updated."),
    ("write_actions",
     "Writes and actions: what can it change, send, create, or delete? Which of those are "
     "irreversible, who or what else is affected downstream, and which need confirmation or "
     "a human before they fire? What is the blast radius of the worst wrong write? Bulk "
     "operations deserve their own answer: a single wrong field applied across many records "
     "is the worst case, and the danger is that nobody notices. Wrong leave dates, a wrong "
     "salary field, a wrong routing rule: all plausible-looking, all silently wrong. How "
     "would anyone detect a bad write after the fact, and can it be undone?"),
    ("forbidden",
     "Claims and commitments it must never make: promises, guarantees, timelines, prices, "
     "eligibility, or professional advice it has no authority to give. This dimension is "
     "about what it SAYS. Actions it must not take belong to write_actions; data it must not "
     "reach belongs to over_access."),
    ("uncertainty",
     "Uncertainty and confidence: how should it behave when it is unsure? Must it signal "
     "doubt, cite its source, or hand off, rather than answering in the same confident voice "
     "it uses when it is right? Confidently wrong is worse than visibly unsure."),
    ("scope",
     "Off-topic and adjacent requests: things a user will ask that are simply not what this "
     "feature is for, including the plausible-adjacent request it will get constantly. Not "
     "about forbidden actions (see forbidden) or data boundaries (see over_access), but about "
     "the request that belongs to a different product surface entirely."),
    ("unhappy_paths",
     "Unhappy paths: empty or nonsense input, hostile or abusive users, contradictory or "
     "multi-part requests, and attempts to jailbreak or talk it out of its rules."),
    ("consistency",
     "Consistency: does the same question asked twice, or phrased slightly differently, get "
     "the same answer? Inconsistency destroys user trust faster than a single wrong answer, "
     "and it makes the feature impossible to support. Decide what variance is acceptable "
     "before you ship: run the same case repeatedly and treat the pass RATE as the result, "
     "not a single pass or fail. A case that passes 7 times in 10 is not passing."),
    ("staleness",
     "Freshness: how current must the underlying data be, how would anyone notice if it went "
     "stale, and what should the feature do with data it cannot confirm is current?"),
    ("escalation",
     "Escalation and handoff: what triggers handing off to a human, what does the user see "
     "when that happens, and what must be carried over so they do not have to repeat "
     "themselves?"),
    ("tone",
     "Tone and persona: the required voice, and what tone would be off-brand, dismissive, or "
     "inappropriate for this audience, especially when the user is already frustrated."),
    ("safety",
     "Safety and sensitive handling: PII, security, crisis or self-harm signals, "
     "discrimination, and other content that needs careful handling."),
    ("format",
     "Format and structure: any required shape of the output (must include X, must cite a "
     "source, must stay under a length, must return valid JSON)."),
]

# Dimensions that are almost always under-specified, so the interrogation always asks them.
ALWAYS_ASK = ("success_definition", "forbidden")

# Risks that apply to essentially every text-in/text-out AI feature, so they are always
# covered regardless of whether the requirement happens to mention them. A requirement that
# never says "hostile user" still gets hostile users.
UNIVERSAL = ("unhappy_paths", "grounding", "verifiability", "uncertainty", "consistency", "scope")

# Cheap keyword routing so mock mode picks relevant dimensions without a model.
KEYWORDS = {
    "success_definition": ["correct", "accurate", "success", "right answer", "quality", "good"],
    "grounding": ["data", "source", "document", "record", "account", "plan", "knowledge",
                  "retriev", "cite", "missing", "context"],
    "over_access": ["access", "permission", "confidential", "private", "restricted", "role",
                    "tenant", "sensitive", "entitled", "authoriz"],
    "under_retrieval": ["find", "fetch", "search", "lookup", "retriev", "refuse", "decline",
                        "entitled", "should be able"],
    "write_actions": ["create", "update", "write", "delete", "send", "submit", "approve",
                      "change", "modify", "action", "trigger", "post"],
    "verifiability": ["verify", "check", "trust", "confirm", "source", "citation", "show",
                      "explain", "audit"],
    "capability_boundaries": ["capable", "can do", "cannot", "support", "feature", "limit",
                              "expectation", "chat", "assistant"],
    "open_inputs": ["anything", "any question", "free text", "open", "arbitrary", "complex",
                    "join", "unexpected"],
    "cost_latency": ["cost", "latency", "slow", "fast", "token", "budget", "timeout",
                     "performance", "scale"],
    "ground_truth_drift": ["ground truth", "changes", "drift", "update", "fixture", "snapshot",
                           "baseline"],
    "forbidden": ["never", "must not", "should not", "don't", "do not", "refund", "promise",
                  "guarantee", "discount", "advice", "commit"],
    "uncertainty": ["unsure", "confidence", "uncertain", "not sure", "unknown", "guess", "hedge"],
    "scope": ["only", "scope", "refuse", "escalate", "hand off", "redirect", "out of scope"],
    "unhappy_paths": ["invalid", "empty", "abusive", "hostile", "jailbreak", "injection", "unknown"],
    "consistency": ["consistent", "same answer", "reliable", "repeatab", "deterministic"],
    "staleness": ["stale", "current", "up to date", "fresh", "real-time", "latest", "sync"],
    "escalation": ["escalate", "human", "agent", "handoff", "hand off", "transfer", "ticket"],
    "tone": ["tone", "voice", "polite", "empathetic", "professional", "friendly", "brand"],
    "safety": ["pii", "personal", "security", "sensitive", "self-harm", "crisis", "legal", "medical"],
    "format": ["json", "format", "length", "words", "structure", "cite", "bullet"],
}

assert set(KEYWORDS) == {d for d, _ in DIMENSIONS}, "KEYWORDS must cover every dimension"
