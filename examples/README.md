# Examples

Real generated eval plans. Each one is the unedited output of a single `prd2eval new` command.

They are deliberately four different **kinds** of AI feature, because the risks shift depending on what the feature does. A read-only assistant that cites documents fails differently from one that writes 300 records.

| Example | The kind of feature | What dominates its risk |
|---|---|---|
| [Customer support assistant](support-assistant/evals.md) | conversational, customer-facing | commitments it must not make, handing off to a human, tone under hostility |
| [Internal knowledge assistant](internal-knowledge-assistant/evals.md) | RAG over company documents | answering when the documents are silent, citing sources, respecting document permissions |
| [Analytics assistant](analytics-assistant/evals.md) | text-to-SQL over a warehouse | numbers the user cannot verify, governed metric definitions, queries that succeed and return the wrong answer |
| [Bulk employee upload agent](hrms-bulk-upload/evals.md) | writes and bulk actions | irreversible writes, confirmation before commit, a wrong mapping applied silently across hundreds of rows |

## On answering the clarifying questions

The support assistant example supplies answers to the interrogation ([support-assistant.answers.txt](support-assistant.answers.txt)); the other three are generated from the requirement alone. Compare them: answering the questions is what turns a generic "does not promise a refund" check into one that knows the difference between quoting eligibility criteria and implying approval. It also widens coverage, because the answers surface risks the one-line requirement never mentioned.

## Regenerating these

```bash
export ANTHROPIC_API_KEY=...
bash examples/generate_examples.sh
```

The requirements and capability descriptions are in that script. They are a good starting shape for writing your own: state what the feature does, then state plainly what it can and cannot access or do.
