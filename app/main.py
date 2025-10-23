from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, datetime

from . import crud, models, schemas, database, auth
from .database_mongo import mongodb
from .chat_service import chat_service
import uuid

app = FastAPI(title="VPS Management API (SQLite + MongoDB + JWT)")

# ------------------ CORS Middleware ------------------
# Allow requests from local HTML files (file:// protocol) and common dev servers
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development with local HTML files
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    allow_origin_regex=r"https?://.*|file://.*"  # Allow both http/https and file protocols
)
# -----------------------------------------------------

# initialize DB (create tables)
database.init_db()

# MongoDB startup/shutdown events
@app.on_event("startup")
async def startup_db():
    mongodb.connect_to_mongo()

@app.on_event("shutdown")
async def shutdown_db():
    mongodb.close_mongo_connection()

# ------------------ Health Check ------------------
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": date.today().isoformat()}

# ------------------ Auth Routes ------------------
@app.post("/signup", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
def signup(user_in: schemas.UserCreate, db: Session = Depends(auth.get_db)):
    existing_username = crud.get_user_by_username(db, user_in.username)
    if existing_username:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    existing_email = crud.get_user_by_email(db, user_in.email)
    if existing_email:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user = crud.create_user(db, user_in)
    return user

@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(auth.get_db)):
    user = auth.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/me", response_model=schemas.UserOut)
def read_profile(current_user: models.User = Depends(auth.get_current_user)):
    return current_user

# ------------------ Client Routes ------------------
@app.post("/clients", response_model=schemas.ClientOut, status_code=status.HTTP_201_CREATED)
def create_client(client_in: schemas.ClientCreate, db: Session = Depends(auth.get_db)):
    # Check if client with this email already exists
    existing = crud.get_client_by_email(db, client_in.email)
    if existing:
        raise HTTPException(status_code=400, detail="Client with this email already exists")
    return crud.create_client(db, client_in)

@app.get("/clients", response_model=List[schemas.ClientOut])
def read_clients(
    active: Optional[bool] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(auth.get_db)
):
    return crud.list_clients(db, skip=skip, limit=limit, active=active)

@app.get("/clients/{client_id}", response_model=schemas.ClientOut)
def read_client(client_id: str, db: Session = Depends(auth.get_db)):
    client = crud.get_client(db, client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    return client

@app.put("/clients/{client_id}", response_model=schemas.ClientOut)
def update_client(client_id: str, client_in: schemas.ClientUpdate, db: Session = Depends(auth.get_db)):
    db_client = crud.get_client(db, client_id)
    if not db_client:
        raise HTTPException(status_code=404, detail="Client not found")
    return crud.update_client(db, db_client, client_in)

@app.delete("/clients/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(client_id: str, db: Session = Depends(auth.get_db)):
    client = crud.get_client(db, client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    crud.delete_client(db, client_id)
    return None

# ------------------ Invoice Routes ------------------
@app.post("/invoices", response_model=schemas.InvoiceOut, status_code=status.HTTP_201_CREATED)
def create_invoice(invoice_in: schemas.InvoiceCreate, db: Session = Depends(auth.get_db)):
    return crud.create_invoice(db, invoice_in)

@app.get("/invoices", response_model=List[schemas.InvoiceOut])
def read_invoices(
    client_id: Optional[str] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(auth.get_db)
):
    return crud.list_invoices(db, client_id=client_id, status=status, skip=skip, limit=limit)

@app.get("/invoices/{invoice_id}", response_model=schemas.InvoiceOut)
def read_invoice(invoice_id: str, db: Session = Depends(auth.get_db)):
    invoice = crud.get_invoice(db, invoice_id)
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice

@app.put("/invoices/{invoice_id}", response_model=schemas.InvoiceOut)
def update_invoice(invoice_id: str, invoice_in: schemas.InvoiceUpdate, db: Session = Depends(auth.get_db)):
    db_invoice = crud.get_invoice(db, invoice_id)
    if not db_invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return crud.update_invoice(db, db_invoice, invoice_in)

@app.delete("/invoices/{invoice_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_invoice(invoice_id: str, db: Session = Depends(auth.get_db)):
    invoice = crud.get_invoice(db, invoice_id)
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    crud.delete_invoice(db, invoice_id)
    return None

# ------------------ Chat Routes ------------------
@app.post("/chat")
async def chat_endpoint(client_id: str, message: str):
    """Chat endpoint that integrates with the chatbot"""
    session_id = str(uuid.uuid4())  # Generate a session ID for this interaction
    response = await chat_service.handle_chat_message(client_id, session_id, message)
    return {"response": response}

@app.post("/query", response_model=schemas.QueryResponse)
async def query_endpoint(payload: schemas.QueryRequest):
    """Query endpoint that mimics the copy folder implementation"""
    from .database_mongo import mongodb
    import re

    q = payload.query.strip()
    if not q:
        raise HTTPException(status_code=400, detail="Empty query")

    chat_history = payload.chat_history or []

    # This is a simplified version that calls the existing chat service
    # with minimal client_id for compatibility
    session_id = str(uuid.uuid4())
    response = await chat_service.handle_chat_message("default_client", session_id, q)
    
    # Return in the format expected by the frontend
    return schemas.QueryResponse(
        source="chat_service", 
        answer=response, 
        matched_faq_id="default"
    )

# ------------------ VPS Instance Routes ------------------

@app.post("/vps/instances/", status_code=status.HTTP_201_CREATED)
def create_vps_instance(
    instance_data: schemas.VPSInstanceCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(auth.get_db)
):
    """Create a new VPS instance"""
    # Validate plan exists
    plan = db.query(models.VPSPlan).filter(models.VPSPlan.slug == instance_data.plan).first()
    if not plan:
        raise HTTPException(status_code=400, detail="Invalid plan specified")
    
    # Create VPS instance record 
    # Note: Since there's no VPSInstance model, we'll create a simple response
    # In a real application, you'd have a VPSInstance model in the database
    instance = {
        "id": str(uuid.uuid4()),
        "name": instance_data.name,
        "plan": instance_data.plan,
        "os": instance_data.os,
        "region": instance_data.region,
        "status": "pending",  # New instances start as pending
        "created_at": datetime.now().isoformat(),
        "ssh_key": instance_data.ssh_key,
        # Other fields would be added as needed
    }
    
    # In a real implementation, you would:
    # 1. Create a VPS instance record in database
    # 2. Provision the actual VPS on your infrastructure
    # 3. Return the instance details
    
    return instance

@app.get("/vps/instances")
def get_vps_instances(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(auth.get_db)
):
    """Get user's VPS instances"""
    # In a real implementation, this would query the VPS instances table
    # For now, return mock data to allow the frontend to work
    instances = [
        {
            "id": str(uuid.uuid4()),
            "name": "my-first-server",
            "ip_address": "192.168.1.100",
            "status": "running",
            "plan": "basic",
            "region": "us-east",
            "created_at": datetime.now().isoformat(),
            "resources": {
                "cpu": "1 vCPU",
                "ram": "2GB",
                "storage": "30GB SSD",
                "bandwidth": "1TB"
            }
        }
    ]
    
    return instances

@app.post("/vps/instances/{instance_id}/{action}")
def manage_vps_instance(
    instance_id: str,
    action: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(auth.get_db)
):
    """Manage VPS instance (start/stop/restart)"""
    # Validate action
    valid_actions = ["start", "stop", "restart"]
    if action not in valid_actions:
        raise HTTPException(status_code=400, detail=f"Invalid action. Valid actions: {valid_actions}")
    
    # In a real implementation, this would:
    # 1. Validate the instance belongs to the user
    # 2. Perform the requested action on the VPS
    # 3. Update the status in the database
    
    return {
        "id": instance_id,
        "action": action,
        "status": "success",
        "message": f"Instance {action} command processed"
    }

@app.delete("/vps/instances/{instance_id}")
def delete_vps_instance(
    instance_id: str,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(auth.get_db)
):
    """Delete a VPS instance"""
    # In a real implementation, this would:
    # 1. Validate the instance belongs to the user
    # 2. Terminate the actual VPS on your infrastructure
    # 3. Remove the record from the database
    
    return {"id": instance_id, "status": "deleted", "message": "Instance deleted successfully"}

@app.post("/vps/plans/purchase", status_code=status.HTTP_201_CREATED)
def purchase_vps_plan(
    plan_data: schemas.PlanPurchase,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(auth.get_db)
):
    """Purchase a VPS plan"""
    # Validate plan exists
    plan = db.query(models.VPSPlan).filter(models.VPSPlan.slug == plan_data.plan_type).first()
    if not plan:
        raise HTTPException(status_code=400, detail="Invalid plan specified")
    
    # Create invoice for the purchase
    # In a real implementation, you would charge the user's payment method
    invoice_data = schemas.InvoiceCreate(
        client_id=str(uuid.uuid4())[:8],  # Using a placeholder client_id
        amount_cents=int(plan.price_usd_monthly * 100),  # Convert to cents
        due_date=date.today().isoformat(),
        status="paid"  # Assuming immediate payment for demo
    )
    
    # Create invoice in database
    invoice = crud.create_invoice(db, invoice_data)
    
    # In a real implementation, you would also:
    # 1. Update user's subscription status
    # 2. Link the subscription to the user account
    # 3. Process the payment using a payment processor
    
    return {
        "plan_type": plan_data.plan_type,
        "status": "purchased",
        "invoice_id": invoice.id,
        "amount": plan.price_usd_monthly
    }

# Close chat service on shutdown
@app.on_event("shutdown")
async def shutdown_event():
    try:
        await chat_service.close()
    except Exception as e:
        print(f"Error closing chat service: {e}")

@app.get("/chat/session/{session_id}")
async def get_chat_session(session_id: str):
    """Get chat session from MongoDB"""
    # This would query MongoDB for the chat session
    # For now return a placeholder
    return {"session_id": session_id, "messages": []}
