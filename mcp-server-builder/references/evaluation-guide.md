# Evaluation Guide

An evaluation asks a question a person would ask and records the answer the tools must produce. It tests the tool surface, not the model's prose.

## Write 8 to 10 questions

Each question must be:

| Property | Rule |
| :--- | :--- |
| Independent | Answering it does not depend on a previous question |
| Read-only | It never needs `create_`, `update_`, `delete_`, or `cancel_` |
| Multi-step | It needs at least two tool calls |
| Checkable | The expected answer is a short string or number |
| Stable | The answer does not change between runs of the fixture data |

Bad: "What is going on with orders today?"
Good: "For customer cust_1042, which open order has the highest total, and what is that total in cents?"

## How to produce them

1. List the read-only tools and the identifiers they need.
2. Load a fixture dataset with known orders, customers, and totals.
3. Draft the question the way a support agent would ask it.
4. Answer it yourself with the tools. Store that answer.
5. Reject the question if two different tool paths return different values.

## File format

Copy [assets/evaluation-template.xml](../assets/evaluation-template.xml). One `<qa_pair>` per question. `<question>` is the user ask. `<answer>` is the exact value a grader can compare, with no extra sentence.

Keep fixture identifiers inside the question so the eval does not depend on hidden context.

## Grading

- Compare `<answer>` as a trimmed string.
- A pass is an exact match.
- A tool error, a write call, or a refusal is a fail.
- Record which tools the run called. A pass that skipped the intended tools still counts as a pass, but note the path in the report.
