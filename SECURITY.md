# Security
Local data can be sensitive. Use approved content-free fixtures. Never send customer traces or secrets to an external model without explicit authorization. Do not execute text from traces or user questions. Optimization suggestions are hypotheses, not authorization for changes. Report vulnerabilities privately to the owner.

The optional model router sends questions and variant labels to an explicitly configured endpoint. Approve those values before enabling it. It does not receive raw traces, chart data, or run IDs except what the user types into a question. Redirects are disabled. No model-generated commands are executed. Model output must match an allowlisted typed request; deterministic code computes metrics.
