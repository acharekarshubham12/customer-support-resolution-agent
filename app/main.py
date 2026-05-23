import json

from fastapi import FastAPI, HTTPException

from app.agent import SupportAgent
from app.models import Ticket

app = FastAPI()
agent = SupportAgent()


@app.get("/")
def home():
    return {"message": "Support Resolution Agent"}


@app.post("/resolve")
def resolve_ticket(ticket: Ticket):
    try:
        result = agent.resolve_ticket(ticket)
        return result.dict()

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/resolve_from_file")
def resolve_from_file():
    try:
        with open("tickets.json", "r", encoding="utf-8") as f:
            tickets = json.load(f)

        results = []

        for item in tickets:
            ticket = Ticket(**item)
            result = agent.resolve_ticket(ticket)
            results.append(result.dict())

        return results

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))