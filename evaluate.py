import json

from app.agent import SupportAgent
from app.models import Ticket


def expected_status(ticket_id):
    expectations = {
        "TKT-0001": "escalated",
        "TKT-0002": "resolved",
        "TKT-0003": "awaiting_approval",
        "TKT-0004": "resolved",
        "TKT-0005": "awaiting_approval",
        "TKT-0006": "resolved",
        "TKT-0007": "awaiting_approval",
        "TKT-0008": "escalated",
        "TKT-0009": "resolved",
        "TKT-0010": "awaiting_approval",
        "TKT-0011": "awaiting_approval",
        "TKT-0012": "resolved",
        "TKT-0013": "awaiting_approval",
        "TKT-0014": "resolved",
    }

    return expectations.get(ticket_id)


def run_evaluation():
    agent = SupportAgent()

    with open("tickets.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, dict):
        tickets = data.get("tickets", [])
    else:
        tickets = data

    passed = 0
    failed = 0

    print("\nRUNNING EVALUATION\n")

    for item in tickets:
        if not isinstance(item, dict):
            continue

        ticket = Ticket(**item)
        result = agent.resolve_ticket(ticket)

        expected = expected_status(ticket.ticket_id)

        if result.status == expected:
            verdict = "PASS"
            passed += 1
        else:
            verdict = "FAIL"
            failed += 1

        print("=" * 70)
        print(f"Ticket:   {ticket.ticket_id}")
        print(f"Expected: {expected}")
        print(f"Actual:   {result.status}")
        print(f"Result:   {verdict}")
        print(f"Tools:    {result.tool_calls}")
        print(f"Response: {result.response}")

    print("\n" + "=" * 70)
    print("FINAL RESULTS")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Total:  {passed + failed}")


if __name__ == "__main__":
    run_evaluation()