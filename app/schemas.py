from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, datetime
import re


# Client schemas
class ClientBase(BaseModel):
    name: str = Field(..., max_length=100)
    email: str = Field(..., max_length=100)
    plan: str = Field(..., max_length=50)
    plan_renewal_date: Optional[date] = None
    active: Optional[bool] = True


class ClientCreate(ClientBase):
    pass


class ClientUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    email: Optional[str] = Field(None, max_length=100)
    plan: Optional[str] = Field(None, max_length=50)
    plan_renewal_date: Optional[date] = None
    active: Optional[bool] = None


class ClientOut(ClientBase):
    id: str
    model_config = {"from_attributes": True}


# Invoice schemas
class InvoiceBase(BaseModel):
    client_id: str
    amount_cents: int
    due_date: date
    status: str = Field(..., pattern=r"^(pending|paid|overdue)$")


class InvoiceCreate(InvoiceBase):
    pass


class InvoiceUpdate(BaseModel):
    client_id: Optional[str] = None
    amount_cents: Optional[int] = None
    due_date: Optional[date] = None
    status: Optional[str] = Field(None, pattern=r"^(pending|paid|overdue)$")


class InvoiceOut(InvoiceBase):
    id: str
    model_config = {"from_attributes": True}


# User schemas
class UserCreate(BaseModel):
    username: str = Field(..., max_length=50)
    email: str = Field(..., max_length=100)
    password: str = Field(..., min_length=6)


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    model_config = {"from_attributes": True}


# Query schemas
class QueryRequest(BaseModel):
    query: str
    chat_history: Optional[list] = []


class QueryResponse(BaseModel):
    source: str
    answer: str
    matched_faq_id: Optional[str] = None


# VPS Instance schemas
class VPSInstanceCreate(BaseModel):
    name: str
    plan: str  # Plan slug (e.g., 'basic', 'professional', 'enterprise')
    os: str    # Operating system (e.g., 'ubuntu', 'centos', 'debian')
    region: str  # Region (e.g., 'us-east', 'us-west', 'eu-west', 'ap-south')
    ssh_key: Optional[str] = ""  # Optional SSH public key


class PlanPurchase(BaseModel):
    plan_type: str  # Plan slug (e.g., 'basic', 'professional', 'enterprise')
