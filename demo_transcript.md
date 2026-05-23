# Demo Transcript

This document shows example runs of the customer support resolution agent, including planning decisions, tool usage, autonomous resolution, and the human approval checkpoint.

---

## 1. API Running (Swagger UI)

The application is started with:

```bash
python run.py
```

Swagger interface:

![Swagger UI](screenshots/swagger_home.png)

This demonstrates:

- FastAPI application is running
- `/resolve` endpoint is available
- `/resolve_from_file` endpoint is available
- API is ready for interactive testing

---

## 2. Example Run: Autonomous Resolution

### Input
Customer asks for shipment status.

Request:

```json
{
  "ticket_id": "TKT-DEMO-1",
  "subject": "Where is my order?",
  "body": "Where is my order ORD-10002?",
  "customer_email": "mark.vermeer@example.com"
}
```

Screenshot:

![Resolved Demo](screenshots/resolved_demo.png)

### Planner Reasoning
Planner classified the request as:

- path = shipping
- needs_order_lookup = True
- needs_kb = False
- needs_human_approval = False

### Tool Calls
Agent selected:

- `order_lookup`

### Outcome
Autonomous resolution.

Response status:

```json
"status": "resolved"
```

This demonstrates:

- explicit planning
- tool selection
- successful external API lookup
- autonomous customer response generation

---

## 3. Example Run: Human Approval Checkpoint

### Input
Customer requests refund.

Request:

```json
{
  "ticket_id": "TKT-DEMO-2",
  "subject": "Refund request",
  "body": "I want a refund for order ORD-10004",
  "customer_email": "emma.devries@example.com"
}
```

Screenshot:

![Approval Demo](screenshots/approval_demo.png)

### Planner Reasoning
Planner classified the request as:

- path = refund
- needs_order_lookup = True
- needs_kb = True
- needs_human_approval = True

### Tool Calls
Agent selected:

- `knowledge_base_search`
- `order_lookup`
- `human_approval`

### Outcome
Refund execution paused.

Response:

```json
"status": "awaiting_approval"
```

This demonstrates:

- explicit decomposition
- multi-tool orchestration
- human-in-the-loop safety checkpoint

---

## 4. Evaluation Harness

Evaluation command:

```bash
python evaluate.py
```

Screenshot:

![Evaluation Results](screenshots/evaluation_results.png)

Final output:

```text
Passed: 14
Failed: 0
```

This demonstrates:

- scripted test scenarios
- expected outcome validation
- pass/fail reporting
- repeatable evaluation workflow

---

## Summary

Demonstrated capabilities:

- planner-based task decomposition
- knowledge base retrieval
- external order API integration
- graceful failure handling
- human approval checkpoint
- automated evaluation harness