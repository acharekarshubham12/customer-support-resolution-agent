from typing import List, Optional
from pydantic import BaseModel


class Ticket(BaseModel):
    ticket_id: str
    subject: str
    body: str
    customer_email: Optional[str] = None


class Plan(BaseModel):
    path: str
    needs_kb: bool
    needs_order_lookup: bool
    needs_human_approval: bool
    reason: str
    order_id: Optional[str] = None


class KBResult(BaseModel):
    source: str
    content: str
    score: float


class OrderResult(BaseModel):
    found: bool
    data: Optional[dict] = None
    error: Optional[str] = None


class AgentResponse(BaseModel):
    ticket_id: str
    status: str
    response: str
    tool_calls: List[str]
    approval_required: bool = False
    approval_draft: Optional[str] = None