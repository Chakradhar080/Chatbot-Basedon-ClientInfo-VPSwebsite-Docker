#!/usr/bin/env python3
"""
Script to insert dummy data for VPS servers, plans, billing, etc.
"""

import os
import sys
import uuid
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

# Add parent directory to path so we can import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, engine, Base
from app import crud, models, schemas

def get_db() -> Session:
    """Get database session"""
    db = SessionLocal()
    try:
        return db
    except Exception as e:
        print(f"Error getting database session: {e}")
        raise

def insert_dummy_data():
    """Insert dummy data for VPS servers, plans, billing, etc."""
    print("Initializing database and inserting dummy data...")
    
    # Initialize database tables
    from app.database import engine, Base
    Base.metadata.create_all(bind=engine)
    
    db = get_db()
    
    try:
        # Insert VPS Plans
        vps_plans = [
            {
                "name": "Basic VPS",
                "slug": "basic",
                "cpu_cores": 1,
                "ram_gb": 2.0,
                "storage_gb": 30,
                "storage_type": "SSD",
                "bandwidth_tb": 1.0,
                "price_usd_monthly": 5.99,
                "price_usd_annual": 59.99,
                "setup_fee_usd": 0.0,
                "locations": '["us-east", "us-west", "eu-west"]',
                "features": '["1 vCPU", "2GB RAM", "30GB SSD", "1TB Bandwidth", "1 IP Address"]',
                "limitations": '["No backups", "Standard support"]',
                "target_audience": "Personal/Small Projects"
            },
            {
                "name": "Professional VPS",
                "slug": "professional",
                "cpu_cores": 2,
                "ram_gb": 4.0,
                "storage_gb": 60,
                "storage_type": "SSD",
                "bandwidth_tb": 3.0,
                "price_usd_monthly": 14.99,
                "price_usd_annual": 149.99,
                "setup_fee_usd": 0.0,
                "locations": '["us-east", "us-west", "eu-west", "ap-south"]',
                "features": '["2 vCPU", "4GB RAM", "60GB SSD", "3TB Bandwidth", "2 IP Addresses", "Daily backups"]',
                "limitations": '["Standard support"]',
                "target_audience": "Small Business"
            },
            {
                "name": "Enterprise VPS",
                "slug": "enterprise",
                "cpu_cores": 4,
                "ram_gb": 8.0,
                "storage_gb": 120,
                "storage_type": "NVMe",
                "bandwidth_tb": 5.0,
                "price_usd_monthly": 29.99,
                "price_usd_annual": 299.99,
                "setup_fee_usd": 5.0,
                "locations": '["us-east", "us-west", "eu-west", "ap-south", "sa-east"]',
                "features": '["4 vCPU", "8GB RAM", "120GB NVMe", "5TB Bandwidth", "4 IP Addresses", "Hourly backups", "Premium support"]',
                "limitations": '[]',
                "target_audience": "Business/Enterprise"
            }
        ]
        
        for plan_data in vps_plans:
            existing_plan = db.query(models.VPSPlan).filter(models.VPSPlan.slug == plan_data["slug"]).first()
            if not existing_plan:
                plan = models.VPSPlan(**plan_data)
                db.add(plan)
                print(f"Inserted VPS Plan: {plan_data['name']}")
        
        # Insert sample clients
        sample_clients = [
            {
                "name": "John Doe",
                "email": "john.doe@example.com",
                "plan": "professional",
                "plan_renewal_date": (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"),
                "active": True
            },
            {
                "name": "Jane Smith",
                "email": "jane.smith@example.com",
                "plan": "basic",
                "plan_renewal_date": (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"),
                "active": True
            },
            {
                "name": "Bob Johnson",
                "email": "bob.johnson@example.com",
                "plan": "enterprise",
                "plan_renewal_date": (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"),
                "active": True
            }
        ]
        
        for client_data in sample_clients:
            # Check if client with this email already exists
            existing_client = db.query(models.Client).filter(models.Client.email == client_data["email"]).first()
            if not existing_client:
                client = models.Client(**client_data)
                db.add(client)
                print(f"Inserted Client: {client_data['name']}")
        
        # Insert sample invoices
        sample_invoices = [
            {
                "client_id": str(db.query(models.Client).filter(models.Client.email == "john.doe@example.com").first().id) if db.query(models.Client).filter(models.Client.email == "john.doe@example.com").first() else str(uuid.uuid4()),
                "amount_cents": 1499,  # $14.99
                "due_date": datetime.now().strftime("%Y-%m-%d"),
                "status": "paid"
            },
            {
                "client_id": str(db.query(models.Client).filter(models.Client.email == "jane.smith@example.com").first().id) if db.query(models.Client).filter(models.Client.email == "jane.smith@example.com").first() else str(uuid.uuid4()),
                "amount_cents": 599,  # $5.99
                "due_date": (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%d"),
                "status": "pending"
            },
            {
                "client_id": str(db.query(models.Client).filter(models.Client.email == "bob.johnson@example.com").first().id) if db.query(models.Client).filter(models.Client.email == "bob.johnson@example.com").first() else str(uuid.uuid4()),
                "amount_cents": 2999,  # $29.99
                "due_date": (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d"),
                "status": "paid"
            }
        ]
        
        for invoice_data in sample_invoices:
            invoice = models.Invoice(**invoice_data)
            db.add(invoice)
            print(f"Inserted Invoice for client ID: {invoice_data['client_id'][:8]}...")

        # Insert sample FAQs
        sample_faqs = [
            {
                "question": "How do I reset my VPS root password?",
                "answer": "You can reset your VPS root password through the control panel. Go to your VPS dashboard, select your server, and click on the 'Access' tab. There you'll find the option to reset your password.",
                "category": "Technical",
                "tags": '["password", "access", "reset"]'
            },
            {
                "question": "What are the available regions for VPS deployment?",
                "answer": "We currently offer VPS servers in the following regions: US East, US West, EU West, AP South, and SA East. You can select any of these during VPS creation.",
                "category": "Technical",
                "tags": '["regions", "location", "deployment"]'
            },
            {
                "question": "How often do you backup my data?",
                "answer": "Backup frequency depends on your plan. The Basic plan includes no automatic backups, Professional plan includes daily backups, and Enterprise plan includes hourly backups. We recommend taking manual snapshots for critical data.",
                "category": "Billing",
                "tags": '["backup", "snapshot", "data"]'
            },
            {
                "question": "What payment methods do you accept?",
                "answer": "We accept all major credit cards (Visa, MasterCard, American Express) and PayPal. You can also use cryptocurrency for billing.",
                "category": "Billing",
                "tags": '["payment", "credit card", "paypal", "crypto"]'
            }
        ]
        
        for faq_data in sample_faqs:
            existing_faq = db.query(models.FAQ).filter(models.FAQ.question == faq_data["question"]).first()
            if not existing_faq:
                faq = models.FAQ(**faq_data)
                db.add(faq)
                print(f"Inserted FAQ: {faq_data['question'][:50]}...")

        # Insert sample troubleshooting guides
        sample_troubleshooting = [
            {
                "problem_title": "VPS not responding to SSH",
                "problem_description": "Unable to connect to VPS server via SSH",
                "solution_steps": '["Check if the server is running", "Verify SSH key or password", "Check firewall settings", "Confirm SSH service is running on the server"]',
                "difficulty_level": "Beginner",
                "estimated_time_minutes": 10,
                "required_tools": '["SSH client", "Control panel access"]',
                "related_faq_ids": '[]',
                "category": "Network",
                "tags": '["ssh", "connection", "access"]'
            },
            {
                "problem_title": "High CPU usage on VPS",
                "problem_description": "VPS showing high CPU usage in monitoring",
                "solution_steps": '["Check running processes with htop/top", "Identify resource-heavy applications", "Optimize application configuration", "Consider upgrading your VPS plan if needed"]',
                "difficulty_level": "Intermediate",
                "estimated_time_minutes": 20,
                "required_tools": '["SSH access", "System monitoring tools"]',
                "related_faq_ids": '[]',
                "category": "Performance",
                "tags": '["cpu", "performance", "optimization"]'
            }
        ]
        
        for guide_data in sample_troubleshooting:
            existing_guide = db.query(models.TroubleshootingGuide).filter(models.TroubleshootingGuide.problem_title == guide_data["problem_title"]).first()
            if not existing_guide:
                guide = models.TroubleshootingGuide(**guide_data)
                db.add(guide)
                print(f"Inserted Troubleshooting Guide: {guide_data['problem_title'][:50]}...")

        # Insert sample technical specifications
        sample_specs = [
            {
                "component_name": "CPU",
                "specification": "vCPU",
                "description": "Virtual CPU cores allocated to your VPS",
                "performance_metrics": '{"single_core_score": 2000, "multi_core_score": 4000}',
                "compatibility": '["Intel", "AMD", "ARM"]',
                "category": "Hardware"
            },
            {
                "component_name": "RAM",
                "specification": "DDR4",
                "description": "Random Access Memory for your VPS",
                "performance_metrics": '{"bandwidth": "25.6 GB/s", "latency": "15ns"}',
                "compatibility": '["All operating systems"]',
                "category": "Hardware"
            },
            {
                "component_name": "Storage",
                "specification": "NVMe SSD",
                "description": "High-performance NVMe Solid State Drive",
                "performance_metrics": '{"read_speed": "3500 MB/s", "write_speed": "3000 MB/s", "iops": 50000}',
                "compatibility": '["Linux", "Windows"]',
                "category": "Hardware"
            }
        ]
        
        for spec_data in sample_specs:
            existing_spec = db.query(models.TechnicalSpec).filter(models.TechnicalSpec.component_name == spec_data["component_name"]).first()
            if not existing_spec:
                spec = models.TechnicalSpec(**spec_data)
                db.add(spec)
                print(f"Inserted Technical Spec: {spec_data['component_name']}")

        # Insert a sample user (admin)
        sample_user = {
            "username": "admin",
            "email": "admin@vps.example.com",
            "hashed_password": "$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW"  # Password: secret
        }
        
        existing_user = db.query(models.User).filter(models.User.username == sample_user["username"]).first()
        if not existing_user:
            user = models.User(**sample_user)
            db.add(user)
            print(f"Inserted User: {sample_user['username']}")

        # Commit all changes
        db.commit()
        print("All dummy data inserted successfully!")
        
    except Exception as e:
        print(f"Error inserting dummy data: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    insert_dummy_data()