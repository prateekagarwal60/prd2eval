#!/usr/bin/env bash
# Generate the example eval plans. Run once with your own key:
#   export ANTHROPIC_API_KEY=...
#   bash examples/generate_examples.sh
#
# Each command below is a different KIND of AI feature, so the examples show how
# the risk areas shift: a read-only assistant, a conversational one, an
# analytics one, and one that writes.

set -e
cd "$(dirname "$0")/.."

echo "=== 1/4  customer support assistant (conversational, customer-facing) ==="
prd2eval new \
  "A customer support assistant embedded in our SaaS product. It answers questions about the
   customer's subscription, billing and account using their own account data, and resolves
   common issues. It must never promise a refund or credit; it describes the policy and offers
   to hand off to a human. If it cannot find the customer's data it says so rather than
   guessing. Professional, empathetic tone." \
  --context "Can read the signed-in customer's own subscription, plan, invoices and recent
   support tickets, search the public help centre, and hand the conversation to a human agent.
   Cannot issue refunds or credits, cannot change the customer's plan or payment method, and
   cannot access any other customer's account." \
  --answers examples/support-assistant.answers.txt \
  --llm anthropic --non-interactive --out examples/support-assistant

echo "=== 2/4  internal knowledge assistant (RAG over company docs) ==="
prd2eval new \
  "An internal assistant that answers employee questions from company documentation: HR
   policies, engineering runbooks, sales collateral and finance guidelines. It answers from the
   documents and cites its sources. If the documents do not cover the question, it says so
   instead of answering from general knowledge." \
  --context "Can search and quote from the company document store, respecting each document's
   access permissions so an employee only ever sees documents they are already entitled to. Can
   cite the source document and section. Cannot access documents outside the asking employee's
   permissions, cannot answer from general world knowledge when the documents are silent, and
   cannot take any action in other systems." \
  --llm anthropic --non-interactive --out examples/internal-knowledge-assistant

echo "=== 3/4  analytics assistant (text-to-SQL) ==="
prd2eval new \
  "An analytics assistant that answers business questions by generating and running SQL against
   our data warehouse. A user asks a question in plain language; it writes the query, runs it,
   and explains the result. It must use the company's governed metric definitions rather than
   inventing its own, and must not present a number it cannot trace to a query it actually ran." \
  --context "Can read the warehouse schema, read the governed metric definitions (how revenue,
   active customer and churn are officially defined), generate SELECT queries, execute them
   read-only, and show the SQL it ran. Cannot write, update or delete any data, cannot query
   tables outside the user's permitted schemas, and cannot access row-level customer PII." \
  --llm anthropic --non-interactive --out examples/analytics-assistant

echo "=== 4/4  bulk employee upload agent (writes, HRMS) ==="
prd2eval new \
  "An agent inside an HRMS product that handles bulk employee upload. The user uploads a CSV or
   Excel file. The agent understands the data, maps columns to HRMS employee fields, cleans or
   flags problems in the data, asks the uploader clarifying questions where it is unsure, and
   then calls the bulk upload APIs to create or update employee records." \
  --context "Can read an uploaded CSV or Excel file, infer column mappings to HRMS employee
   fields, detect data problems (missing required fields, invalid or ambiguous date formats,
   duplicate employee IDs, unknown department or manager references), ask the uploader
   clarifying questions, and call the bulk create and bulk update employee APIs. The uploader is
   an HR admin who can create and update employees only within their own organisation. The agent
   cannot change payroll or salary amounts, cannot delete existing employees, and cannot commit
   an upload without the uploader confirming the column mapping and the row count." \
  --llm anthropic --non-interactive --out examples/hrms-bulk-upload

echo
echo "Done. Four plans generated. The plan.json and promptfooconfig.yaml in each"
echo "directory are optional to commit; evals.md is the one people will read."
