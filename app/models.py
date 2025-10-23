from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Boolean, Float
from sqlalchemy.orm import relationship
from .database import Base
import uuid
from datetime import datetime


class Client(Base):
    __tablename__ = "clients"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    plan = Column(String(50), nullable=False)
    plan_renewal_date = Column(String(20))  # Format YYYY-MM-DD
    active = Column(Boolean, default=True)
    
    # Relationships
    invoices = relationship("Invoice", back_populates="client")


class Invoice(Base):
    __tablename__ = "invoices"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    client_id = Column(String(36), ForeignKey("clients.id"))
    amount_cents = Column(Integer)  # Amount in cents
    due_date = Column(String(20))  # Format YYYY-MM-DD
    status = Column(String(20), default="pending")  # pending/paid/overdue
    
    # Relationship
    client = relationship("Client", back_populates="invoices")


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)

    # Relationship to old task functionality (may be kept for admin tasks)
    # tasks = relationship("Task", back_populates="user")  # Can be removed if not needed


class VPSPlan(Base):
    __tablename__ = "vps_plans"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), unique=True, nullable=False)
    slug = Column(String(50), unique=True, nullable=False)
    cpu_cores = Column(Integer, nullable=False)
    ram_gb = Column(Float, nullable=False)
    storage_gb = Column(Integer, nullable=False)
    storage_type = Column(String(20), nullable=False)  # SSD, NVMe, etc.
    bandwidth_tb = Column(Float, nullable=False)
    price_usd_monthly = Column(Float, nullable=False)
    price_usd_annual = Column(Float)
    setup_fee_usd = Column(Float, default=0.0)
    locations = Column(Text)  # JSON array of available regions
    features = Column(Text)   # JSON array of plan features
    limitations = Column(Text) # JSON array of plan limitations
    target_audience = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)


class TechnicalSpec(Base):
    __tablename__ = "technical_specs"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    component_name = Column(String(100), nullable=False)  # CPU, RAM, Storage, Network
    specification = Column(String(200), nullable=False)    # vCPU, DDR4, NVMe SSD, etc.
    description = Column(Text)
    performance_metrics = Column(Text)       # JSON with benchmarks
    compatibility = Column(Text)            # Compatible components
    category = Column(String(50))            # Hardware, Software, Network
    created_at = Column(DateTime, default=datetime.utcnow)


class FAQ(Base):
    __tablename__ = "faq"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    category = Column(String(50))           # Billing, Technical, General
    tags = Column(Text)                     # JSON array of keywords
    popularity_score = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)


class TroubleshootingGuide(Base):
    __tablename__ = "troubleshooting"
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    problem_title = Column(String(200), nullable=False)
    problem_description = Column(Text)
    solution_steps = Column(Text, nullable=False)  # JSON array of steps
    difficulty_level = Column(String(20))        # Beginner, Intermediate, Advanced
    estimated_time_minutes = Column(Integer)
    required_tools = Column(Text)                 # JSON array
    related_faq_ids = Column(Text)                # JSON array of related FAQ IDs
    category = Column(String(50))                 # Network, Performance, Security
    tags = Column(Text)                           # JSON array of keywords
    created_at = Column(DateTime, default=datetime.utcnow)

