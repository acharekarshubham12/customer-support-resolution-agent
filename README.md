# Customer Support Resolution Agent

## Overview

This project implements a planner-driven customer support resolution agent for handling customer support tickets using explicit task decomposition, retrieval over a knowledge base, mock order lookup, human approval checkpoints, and graceful failure handling.

The goal was to build a practical support workflow agent rather than a single prompt chatbot.

---

## Architecture

```mermaid
flowchart TD

A[Customer Support Ticket] --> B[Planner]

B --> C{Decompose Request}

C -->|Policy / FAQ needed| D[Knowledge Base Retriever]
C -->|Order info needed| E[Mock Order API]
C -->|Consequential action| F[Human Approval Check]

D --> G[Support Agent]
E --> G

G --> H{Decision}

H -->|Resolved| I[Final Support Response]
H -->|Approval Required| F
H -->|Insufficient Info / Failure| J[Escalate to Human]

F --> K[Awaiting Approval]
```

---

## Project Structure

```text
support_resolution_pack/
├── app/
│   ├── __init__.py
│   ├── agent.py
│   ├── llm.py
│   ├── main.py
│   ├── models.py
│   ├── planner.py
│   ├── prompts.py
│   ├── retriever.py
│   └── tools.py
│
├── tests/
│   └── test_agent.py
│
├── knowledge_base/
├── order_api.py
├── orders.json
├── tickets.json
├── evaluate.py
├── run.py
├── requirements.txt
├── README.md
└── demo_transcript.md
```

---

## Core Components

### Planner (`app/planner.py`)
The planner explicitly decomposes incoming tickets into sub-tasks.

It determines:

- whether knowledge base retrieval is needed
- whether order lookup is needed
- whether human approval is required
- whether the request should be escalated

Example output:

```python
Plan(
    path="refund",
    needs_kb=True,
    needs_order_lookup=True,
    needs_human_approval=True
)
```

This satisfies the assignment requirement that the agent must not be a single mega-prompt.

---

### Tools (`app/tools.py`)

The agent uses separate tools:

#### 1. Knowledge Base Search
Used for:

- returns
- shipping policy
- warranty
- account help
- product care

Implemented with:

- sentence-transformers
- FAISS vector search

---

#### 2. Order Lookup Tool
Queries the mock order API.

Example:

```http
GET /orders/ORD-10002
```

Used for:

- shipping status
- order validation
- refund workflows
- cancellation workflows

Failure handling includes:

- timeout
- 404 missing order
- transient API errors
- unexpected exceptions

This satisfies the realistic failure mode requirement.

---

#### 3. Human Approval Checkpoint
Used before consequential actions:

- refunds
- cancellations
- store credit

Instead of executing automatically, the agent returns:

```json
{
  "status": "awaiting_approval"
}
```

This satisfies the human-in-the-loop requirement.

---

## Agent Flow

Example workflow:

1. Ticket received
2. Planner classifies intent
3. Required tools are selected
4. Tool outputs are collected
5. Human approval triggered if needed
6. Final response generated
7. Escalation if insufficient confidence

---

## Setup Instructions

### 1. Create virtual environment

```bash
python -m venv venv
```

Activate:

Windows:

```bash
venv\Scripts\activate
```

---

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

---

### 3. Install Ollama

Install Ollama locally.

Pull model:

```bash
ollama pull llama3
```

---

## Run Application

Single command:

```bash
python run.py
```

This starts:

- mock order API
- support agent API

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

---

## Evaluation Harness

Run:

```bash
python evaluate.py
```

This executes scripted support scenarios with explicit PASS / FAIL reporting.

Example:

```text
Ticket: TKT-0002
Expected: resolved
Actual: resolved
Result: PASS
```

Final result:

```text
Passed: 14
Failed: 0
```

This satisfies the evaluation harness requirement.

---

## Design Tradeoffs

### Local LLM vs Hosted API
Used local Ollama instead of OpenAI / hosted APIs.

Pros:

- no paid dependency
- fully offline
- easier reproducibility

Tradeoff:

- less reliable structured outputs than hosted models

Mitigation:

- deterministic planner overrides for critical workflows

---

### Safety First vs Aggressive Automation
Refunds and cancellations are not automatically executed.

Instead:

- approval required
- ambiguous cases escalated

Tradeoff:

Lower automation rate, higher safety.

This was intentional.

---

### Lightweight Retrieval
Used:

- sentence-transformers
- FAISS

instead of heavier orchestration frameworks.

Reason:

- simpler
- fewer dependencies
- faster local setup

Tradeoff:

less flexible retrieval pipeline.

---

## What I Would Do With More Time

If extending this further:

- Docker packaging
- stronger structured response validation
- multi-turn ticket memory
- better intent classification
- confidence scoring
- richer evaluation metrics
- approval UI instead of placeholder checkpoint
- async tool orchestration
- production logging / monitoring

---

## Final Notes

The implementation prioritizes:

- explicit planning
- tool-based execution
- graceful failure handling
- human safety checkpoints
- reproducible evaluation

over fully autonomous execution.