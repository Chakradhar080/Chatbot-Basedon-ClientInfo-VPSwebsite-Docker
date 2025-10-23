from sqlalchemy.orm import Session
from . import models, schemas
from passlib.context import CryptContext
from typing import List, Optional

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ---------------- Client CRUD ----------------
def create_client(db: Session, client_in: schemas.ClientCreate) -> models.Client:
    db_client = models.Client(**client_in.dict())
    db.add(db_client)
    db.commit()
    db.refresh(db_client)
    return db_client


def get_client(db: Session, client_id: str) -> Optional[models.Client]:
    return db.query(models.Client).filter(models.Client.id == client_id).first()


def list_clients(db: Session, skip: int = 0, limit: int = 100, active: Optional[bool] = None) -> List[models.Client]:
    q = db.query(models.Client)
    if active is not None:
        q = q.filter(models.Client.active == active)
    return q.offset(skip).limit(limit).all()


def update_client(db: Session, db_client: models.Client, client_in: schemas.ClientUpdate) -> models.Client:
    data = client_in.dict(exclude_unset=True)
    for key, value in data.items():
        setattr(db_client, key, value)
    db.add(db_client)
    db.commit()
    db.refresh(db_client)
    return db_client


def delete_client(db: Session, client_id: str) -> None:
    db_client = db.query(models.Client).filter(models.Client.id == client_id).first()
    if db_client:
        db.delete(db_client)
        db.commit()


def get_client_by_email(db: Session, email: str) -> Optional[models.Client]:
    return db.query(models.Client).filter(models.Client.email == email).first()


# ---------------- Invoice CRUD ----------------
def create_invoice(db: Session, invoice_in: schemas.InvoiceCreate) -> models.Invoice:
    db_invoice = models.Invoice(**invoice_in.dict())
    db.add(db_invoice)
    db.commit()
    db.refresh(db_invoice)
    return db_invoice


def get_invoice(db: Session, invoice_id: str) -> Optional[models.Invoice]:
    return db.query(models.Invoice).filter(models.Invoice.id == invoice_id).first()


def list_invoices(db: Session, client_id: Optional[str] = None, status: Optional[str] = None, skip: int = 0, limit: int = 100) -> List[models.Invoice]:
    q = db.query(models.Invoice)
    if client_id:
        q = q.filter(models.Invoice.client_id == client_id)
    if status:
        q = q.filter(models.Invoice.status == status)
    return q.offset(skip).limit(limit).all()


def update_invoice(db: Session, db_invoice: models.Invoice, invoice_in: schemas.InvoiceUpdate) -> models.Invoice:
    data = invoice_in.dict(exclude_unset=True)
    for key, value in data.items():
        setattr(db_invoice, key, value)
    db.add(db_invoice)
    db.commit()
    db.refresh(db_invoice)
    return db_invoice


def delete_invoice(db: Session, invoice_id: str) -> None:
    db_invoice = db.query(models.Invoice).filter(models.Invoice.id == invoice_id).first()
    if db_invoice:
        db.delete(db_invoice)
        db.commit()


# ---------------- User CRUD ----------------
def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email).first()


def create_user(db: Session, user_in: schemas.UserCreate) -> models.User:
    # Truncate password to 72 bytes if needed (bcrypt limitation)
    password = user_in.password
    if len(password.encode('utf-8')) > 72:
        password = password[:72]  # Truncate to first 72 characters
    hashed = pwd_context.hash(password)
    db_user = models.User(username=user_in.username, email=user_in.email, hashed_password=hashed)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
