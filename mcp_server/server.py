"""
MCP (Model Context Protocol) Server for VPS Management System
Handles database operations (SQLite and MongoDB) and LLM integration (Ollama)
"""
import asyncio
from typing import Dict, Any, List
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import os
import sys
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

# Add parent directory to path so we can import app modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# Import for SQLite database operations
from sqlalchemy.orm import Session
try:
    from app.database import SessionLocal
    from app import crud, models, schemas
    SQLITE_AVAILABLE = True
except ImportError as e:
    print(f"SQLite imports failed: {e}")
    SQLITE_AVAILABLE = False

# Import for MongoDB operations
try:
    from motor.motor_asyncio import AsyncIOMotorClient
    MONGO_AVAILABLE = True
except ImportError as e:
    print(f"MongoDB imports failed: {e}")
    MONGO_AVAILABLE = False

# Import for LLM (using Ollama)
try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError as e:
    print(f"Ollama imports failed: {e}")
    OLLAMA_AVAILABLE = False


class MCPRequest(BaseModel):
    operation: str  # 'query', 'insert', 'update', 'delete', 'llm', 'hybrid'
    source: str     # 'sqlite', 'mongodb', 'llm'
    collection: Optional[str] = None  # For MongoDB operations
    data: Optional[Dict[str, Any]] = None
    query: Optional[Dict[str, Any]] = None
    llm_prompt: Optional[str] = None


class MCPResponse(BaseModel):
    success: bool
    data: Any = None
    message: Optional[str] = None


class MCPDatabase:
    def __init__(self):
        self.mongo_client = None
        self.mongo_db = None
        self.setup_mongo_connection()
    
    def setup_mongo_connection(self):
        if MONGO_AVAILABLE:
            try:
                mongo_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017/vps_mcp_db")
                self.mongo_client = AsyncIOMotorClient(mongo_url)
                self.mongo_db = self.mongo_client.get_database()
                print("MongoDB connected successfully")
            except Exception as e:
                print(f"Failed to connect to MongoDB: {e}")
                self.mongo_client = None
                self.mongo_db = None
        else:
            print("MongoDB not available")
    
    def get_db_session(self) -> Session:
        """Get SQLite database session"""
        if SQLITE_AVAILABLE and SessionLocal:
            return SessionLocal()
        else:
            raise Exception("SQLite not available")
    
    async def query_mongo(self, collection_name: str, query: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Query MongoDB collection"""
        if not MONGO_AVAILABLE or not self.mongo_db:
            return [{"error": "MongoDB not available"}]
        
        try:
            collection = self.mongo_db[collection_name]
            if query is None:
                query = {}
            cursor = collection.find(query)
            results = []
            async for document in cursor:
                # Convert ObjectId to string
                if "_id" in document:
                    document["_id"] = str(document["_id"])
                results.append(document)
            return results
        except Exception as e:
            return [{"error": str(e)}]
    
    async def insert_mongo(self, collection_name: str, data: Dict[str, Any]) -> str:
        """Insert data into MongoDB collection"""
        if not MONGO_AVAILABLE or not self.mongo_db:
            return "MongoDB not available"
        
        try:
            collection = self.mongo_db[collection_name]
            result = await collection.insert_one(data)
            return str(result.inserted_id)
        except Exception as e:
            return str(e)
    
    async def update_mongo(self, collection_name: str, query: Dict[str, Any], update_data: Dict[str, Any]) -> int:
        """Update documents in MongoDB collection"""
        if not MONGO_AVAILABLE or not self.mongo_db:
            return 0
        
        try:
            collection = self.mongo_db[collection_name]
            result = await collection.update_many(query, {"$set": update_data})
            return result.modified_count
        except Exception as e:
            print(f"Error updating MongoDB: {e}")
            return 0
    
    async def delete_mongo(self, collection_name: str, query: Dict[str, Any]) -> int:
        """Delete documents from MongoDB collection"""
        if not MONGO_AVAILABLE or not self.mongo_db:
            return 0
        
        try:
            collection = self.mongo_db[collection_name]
            result = await collection.delete_many(query)
            return result.deleted_count
        except Exception as e:
            print(f"Error deleting from MongoDB: {e}")
            return 0


class MCPHandler:
    
    def handle_sqlite_operation(self, operation: str, table: str, data: Dict[str, Any] = None, query: Dict[str, Any] = None):
        """Handle SQLite operations"""
        if not SQLITE_AVAILABLE:
            return {"error": "SQLite not available"}
        
        try:
            db_session = self.db.get_db_session()
        except Exception as e:
            return {"error": f"Failed to get database session: {e}"}
        
        try:
            if table == "clients":
                if operation == "query":
                    if query and "id" in query:
                        client = crud.get_client(db_session, query["id"])
                        return client.__dict__ if client else None
                    else:
                        active = query.get("active") if query else None
                        clients = crud.list_clients(db_session, active=active)
                        return [client.__dict__ for client in clients]
                elif operation == "insert":
                    client_schema = schemas.ClientCreate(**data)
                    client = crud.create_client(db_session, client_schema)
                    return client.__dict__
                elif operation == "update":
                    if not data or "id" not in data:
                        return {"error": "Client ID required for update"}
                    client_id = data.pop("id")
                    client = crud.get_client(db_session, client_id)
                    if client:
                        client_update = schemas.ClientUpdate(**{k: v for k, v in data.items() if v is not None})
                        updated_client = crud.update_client(db_session, client, client_update)
                        return updated_client.__dict__
                    else:
                        return {"error": "Client not found"}
                elif operation == "delete":
                    client_id = query["id"] if query and "id" in query else (data["id"] if data and "id" in data else None)
                    if client_id:
                        client = crud.get_client(db_session, client_id)
                        if client:
                            crud.delete_client(db_session, client_id)
                            return {"message": "Client deleted successfully"}
                        else:
                            return {"error": "Client not found"}
                    else:
                        return {"error": "Client ID required for delete"}
            
            elif table == "invoices":
                if operation == "query":
                    client_id = query.get("client_id") if query else None
                    status = query.get("status") if query else None
                    invoices = crud.list_invoices(db_session, client_id=client_id, status=status)
                    return [invoice.__dict__ for invoice in invoices]
                elif operation == "insert":
                    invoice_schema = schemas.InvoiceCreate(**data)
                    invoice = crud.create_invoice(db_session, invoice_schema)
                    return invoice.__dict__
                elif operation == "update":
                    if not data or "id" not in data:
                        return {"error": "Invoice ID required for update"}
                    invoice_id = data.pop("id")
                    invoice = crud.get_invoice(db_session, invoice_id)
                    if invoice:
                        invoice_update = schemas.InvoiceUpdate(**{k: v for k, v in data.items() if v is not None})
                        updated_invoice = crud.update_invoice(db_session, invoice, invoice_update)
                        return updated_invoice.__dict__
                    else:
                        return {"error": "Invoice not found"}
                elif operation == "delete":
                    invoice_id = query["id"] if query and "id" in query else (data["id"] if data and "id" in data else None)
                    if invoice_id:
                        invoice = crud.get_invoice(db_session, invoice_id)
                        if invoice:
                            crud.delete_invoice(db_session, invoice_id)
                            return {"message": "Invoice deleted successfully"}
                        else:
                            return {"error": "Invoice not found"}
                    else:
                        return {"error": "Invoice ID required for delete"}
                        
        except Exception as e:
            return {"error": str(e)}
        finally:
            if 'db_session' in locals():
                db_session.close()
    
    async def handle_mongo_operation(self, operation: str, collection: str, data: Dict[str, Any] = None, query: Dict[str, Any] = None):
        """Handle MongoDB operations"""
        if operation == "query":
            return await self.db.query_mongo(collection, query)
        elif operation == "insert":
            result_id = await self.db.insert_mongo(collection, data)
            return {"inserted_id": result_id}
        elif operation == "update":
            updated_count = await self.db.update_mongo(collection, query, data)
            return {"updated_count": updated_count}
        elif operation == "delete":
            deleted_count = await self.db.delete_mongo(collection, query)
            return {"deleted_count": deleted_count}
        else:
            return {"error": f"Unknown MongoDB operation: {operation}"}
    
    def __init__(self):
        self.db = MCPDatabase()
        
        # Initialize Ollama (if available)
        if OLLAMA_AVAILABLE:
            try:
                # Get model from environment variable, default to 'llama3'
                self.ollama_model = os.getenv("OLLAMA_MODEL", "llama3")
                # Get host from environment variable
                ollama_host = os.getenv("OLLAMA_HOST", "127.0.0.1:11434")
                self.ollama_client = ollama.Client(host=ollama_host)
                # Check if Ollama server is running by making a test request
                self.ollama_client.chat(model=self.ollama_model, messages=[{'role': 'user', 'content': 'test'}], options={'num_predict': 1, 'temperature': 0.3})
                print(f"Ollama configured successfully with model '{self.ollama_model}' at {ollama_host}")
            except Exception as e:
                print(f"Failed to configure Ollama: {e}")
                self.ollama_model = None
                self.ollama_client = None
        else:
            print("Ollama not available")
            self.ollama_model = None
            self.ollama_client = None
        
        # Create a thread pool executor for blocking Ollama calls
        self.ollama_executor = ThreadPoolExecutor(max_workers=5)
    
    async def handle_llm_request(self, prompt: str):
        """Handle LLM request using Ollama with timeout handling for GPU limitations"""
        if not OLLAMA_AVAILABLE or not self.ollama_model:
            error_msg = "Ollama not configured or not available"
            print(f"DEBUG: {error_msg}")  # Add debug logging
            return {"error": error_msg}
        
        try:
            # Run the Ollama call in a thread pool to avoid blocking the async event loop
            loop = asyncio.get_event_loop()
            # Prepare the Ollama call for ChatGPT-style responses
            ollama_params = {
                'model': self.ollama_model,
                'messages': [{
                    'role': 'system',
                    'content': '''You are an expert VPS management assistant. 
                    - ONLY provide information about VPS services, hosting, server management, billing, and technical support 
                    - NEVER provide information about other topics (jokes, personal advice, general knowledge, etc.)
                    - If asked about off-topic subjects, politely redirect to VPS-related services
                    - Focus on being concise, professional, and accurate
                    - Use bullet points for clarity
                    - Always stay within your VPS knowledge domain
                    - When in doubt about relevancy, err on the side of VPS services'''
                }, {
                    'role': 'user', 
                    'content': prompt
                }],
                'options': {
                    'temperature': 0.2,        # More deterministic for consistent responses
                    'num_predict': 400,        # Adjusted for comprehensive responses while being concise
                    'top_p': 0.7,              # Lower for more focused responses
                    'top_k': 15,               # Lower for more focused responses  
                    'repeat_penalty': 1.2,     # Higher to avoid repetitive text
                    'num_ctx': 2048,           # Increased for better context handling
                    'num_batch': 4,            # Smaller batch for GPU limitations
                    'num_keep': 4,             # Maintain some context
                    'num_thread': 2,           # Limit threads to avoid GPU overload
                    'num_gpu': 1,              # Use GPU if available but limit
                    'main_gpu': 0,             # Use main GPU
                    'low_vram': True,          # Optimize for lower VRAM
                    'f16_kv': True,            # Use half precision to save memory
                    'vocab_only': False,
                    'use_mmap': True,
                    'use_mlock': False
                },
                'keep_alive': '5m',           # Shorter keep-alive for GPU limitations
                'stream': False               # Non-streaming for more reliable response
            }
            
            if not hasattr(self, 'ollama_client') or self.ollama_client is None:
                error_msg = "Ollama client not properly initialized"
                print(f"DEBUG: {error_msg}")
                return {"error": error_msg}
            
            # Add timeout logic with asyncio.wait_for to handle GPU timeouts
            try:
                response = await asyncio.wait_for(
                    loop.run_in_executor(
                        self.ollama_executor,
                        lambda params=ollama_params: self.ollama_client.chat(**params)
                    ),
                    timeout=90.0  # 90 second timeout to account for slower GPU processing
                )
                result_content = response['message']['content']
                if result_content and result_content.strip():
                    return {"response": result_content}
                else:
                    return {"error": "Ollama returned empty response"}
            except asyncio.TimeoutError:
                error_msg = "Ollama request timed out (GPU may be slow to process)"
                print(f"DEBUG: {error_msg}")
                return {"error": error_msg}
                
        except Exception as e:
            error_msg = f"Error in Ollama request: {str(e)}"
            print(f"DEBUG: {error_msg}")  # Add debug logging
            return {"error": error_msg}
    
    def extract_entities_from_prompt(self, prompt: str) -> dict:
        """Extract entities like client names, IDs, invoice info from a prompt with improved topic detection"""
        import re
        
        entities = {}
        
        # Look for potential client IDs (UUID like)
        client_id_pattern = r'[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}'
        client_ids = re.findall(client_id_pattern, prompt.lower())
        if client_ids:
            entities['client_ids'] = client_ids
        
        # Look for potential client names (words that might be names)
        if any(keyword in prompt.lower() for keyword in ['client', 'customer', 'name', 'email']):
            # Extract potential names (sequences of 2+ capitalized words)
            names = re.findall(r'\b[A-Z][a-z]+\s[A-Z][a-z]+\b', prompt)
            if names:
                entities['names'] = names
        
        # Look for invoice related keywords
        if any(keyword in prompt.lower() for keyword in ['invoice', 'billing', 'payment', 'due', 'amount', 'cost']):
            entities['invoice_related'] = True
        
        # Topic classification to improve guardrails
        # Define VPS-specific terminology to prevent off-topic responses
        vps_keywords = [
            'vps', 'server', 'virtual', 'hosting', 'cloud', 'cpu', 'ram', 'storage', 'bandwidth', 'ssd', 
            'nvme', 'dedicated', 'root', 'ssh', 'console', 'console access', 'remote', 'vnc', 'os', 'operating system',
            'linux', 'windows', 'ubuntu', 'centos', 'debian', 'centos', 'redhat', 'suse', 'almalinux', 'rocky linux',
            'control panel', 'cpanel', 'plesk', 'vesta', 'webmin', 'ispconfig', 'webuzo', 'froxlor', 'sentora',
            'backup', 'snapshot', 'snapshot', 'recovery', 'restore', 'disaster', 'protection', 'availability',
            'uptime', 'downtime', 'monitoring', 'metrics', 'performance', 'resource', 'load', 'memory',
            'network', 'firewall', 'security', 'port', 'open', 'close', 'whitelist', 'blacklist', 'vps hosting'
        ]
        
        # Check if the query is related to VPS topics
        prompt_lower = prompt.lower()
        entities['vps_related'] = any(keyword in prompt_lower for keyword in vps_keywords)
        
        # Improved plan-related keyword detection
        plan_related_keywords = [
            'plan', 'pricing', 'price', 'cost', 'subscription', 'renew', 'upgrade', 'purchase', 
            'buy', 'plan type', 'monthly', 'annual', 'compare', 'recommend', 'choose', 'get', 'order',
            'package', 'tariff', 'rate', 'fee', 'payment', 'payment method', 'credit card', 'paypal',
            'vps plan', 'vps pricing', 'vps cost', 'vps package', 'vps subscription'
        ]
        
        if any(keyword in prompt_lower for keyword in plan_related_keywords):
            entities['plan_related'] = True
        elif 'vps' in prompt_lower and any(keyword in prompt_lower for keyword in ['buy', 'purchase', 'plan', 'pricing', 'price', 'cost', 'compare', 'recommend', 'choose', 'get', 'order', 'subscription', 'monthly', 'annual']):
            entities['plan_related'] = True
            
        # Add guardrail topics to identify off-topic queries
        general_conversation_keywords = [
            'how are you', 'what are you', 'what do you do', 'what is your name', 
            'where are you from', 'what do you like', 'tell me about yourself', 'can you help',
            'hello', 'hi', 'hey', 'greetings', 'good morning', 'good evening', 'good afternoon'
        ]
        entities['general_conversation'] = any(keyword in prompt_lower for keyword in general_conversation_keywords)
        
        # Add security/off-topic detection
        off_topic_keywords = [
            'joke', 'jokes', 'funny', 'comedy', 'poem', 'story', 'movie', 'music', 'game',
            'personal', 'private', 'secret', 'confidential', 'off topic', 'random', 'anything else',
            'unrelated', 'different', 'switch topic', 'change subject'
        ]
        entities['off_topic'] = any(keyword in prompt_lower for keyword in off_topic_keywords)
        
        return entities
    
    def search_faq_in_db(self, prompt: str):
        """Search FAQ table for similar questions with improved relevance filtering and faster execution"""
        if not SQLITE_AVAILABLE:
            return []
        
        db_session = None
        try:
            db_session = self.db.get_db_session()
            # Search for FAQs that match the prompt
            from app.models import FAQ
            import re
            
            # Check if the prompt is VPS-related to improve relevance
            vps_keywords = [
                'vps', 'server', 'virtual', 'hosting', 'cloud', 'cpu', 'ram', 'storage', 'bandwidth', 'ssd', 
                'nvme', 'dedicated', 'root', 'ssh', 'console', 'console access', 'remote', 'vnc', 'os', 'operating system',
                'linux', 'windows', 'ubuntu', 'centos', 'debian', 'centos', 'redhat', 'suse', 'almalinux', 'rocky linux',
                'control panel', 'cpanel', 'plesk', 'vesta', 'webmin', 'ispconfig', 'webuzo', 'froxlor', 'sentora',
                'backup', 'snapshot', 'recovery', 'restore', 'disaster', 'protection', 'availability',
                'uptime', 'downtime', 'monitoring', 'metrics', 'performance', 'resource', 'load', 'memory',
                'network', 'firewall', 'security', 'port', 'billing', 'payment', 'plan', 'pricing', 'price', 'cost'
            ]
            
            prompt_lower = prompt.lower()
            is_vps_related = any(keyword in prompt_lower for keyword in vps_keywords)
            
            # Prioritize exact word matches from the prompt for better relevance
            words = re.findall(r'\b\w{4,}\b', prompt_lower)  # Get meaningful words (4+ chars)
            
            # Build a more targeted query using OR conditions for better performance
            from sqlalchemy import or_
            
            # First, try to find FAQs with exact matches to important keywords
            faq_results = []
            if words:
                # Search for FAQs that match multiple important keywords
                for word in words[:2]:  # Limit to first 2 important words to improve speed
                    faq_matches = db_session.query(FAQ).filter(
                        or_(
                            FAQ.question.ilike(f"%{word}%"),
                            FAQ.answer.ilike(f"%{word}%")
                        )
                    ).limit(3).all()
                    
                    for faq in faq_matches:
                        if faq not in faq_results:  # Avoid duplicates
                            faq_results.append(faq)
                        if len(faq_results) >= 5:  # Limit total results
                            break
                    if len(faq_results) >= 5:
                        break
            
            # If still no good matches and it's VPS related, try a broader search
            if not faq_results and is_vps_related:
                faq_results = db_session.query(FAQ).filter(
                    or_(
                        FAQ.question.ilike(f"%{prompt}%"),
                        FAQ.answer.ilike(f"%{prompt}%")
                    )
                ).limit(3).all()
            
            results = []
            for faq in faq_results:
                results.append({
                    "question": faq.question,
                    "answer": faq.answer,
                    "category": faq.category
                })
            
            return results
        except Exception as e:
            return []
        finally:
            if db_session:
                db_session.close()
    
    async def handle_hybrid_request(self, prompt: str):
        """Handle requests by checking DB first, then LLM if needed - optimized version"""
        # First, try to extract entities from the prompt
        entities = self.extract_entities_from_prompt(prompt)
        
        db_results = []
        
        # Run database queries concurrently for better performance
        import asyncio
        
        async def search_clients():
            results = []
            # If we found potential client IDs, look them up
            if entities.get('client_ids') and SQLITE_AVAILABLE:
                db_session = None
                try:
                    db_session = self.db.get_db_session()
                    from app.models import Client
                    for client_id in entities['client_ids']:
                        client = db_session.query(Client).filter(Client.id == client_id).first()
                        if client:
                            client_dict = {c.name: getattr(client, c.name) for c in client.__table__.columns}
                            results.append({
                                "type": "client",
                                "data": client_dict
                            })
                except Exception:
                    pass
                finally:
                    if db_session:
                        db_session.close()
            
            # If we found potential names, look them up
            if entities.get('names') and SQLITE_AVAILABLE:
                db_session = None
                try:
                    db_session = self.db.get_db_session()
                    from sqlalchemy import func
                    from app.models import Client
                    for name in entities['names']:
                        client = db_session.query(Client).filter(
                            func.lower(Client.name).contains(name.lower())
                        ).first()
                        if client:
                            client_dict = {c.name: getattr(client, c.name) for c in client.__table__.columns}
                            results.append({
                                "type": "client",
                                "data": client_dict
                            })
                except Exception:
                    pass
                finally:
                    if db_session:
                        db_session.close()
            return results
        
        async def search_invoices():
            results = []
            if entities.get('invoice_related') and SQLITE_AVAILABLE:
                db_session = None
                try:
                    db_session = self.db.get_db_session()
                    from app.models import Invoice, Client
                    import re
                    # If prompt contains specific amount information
                    amount_matches = re.findall(r'\d+', prompt)
                    for amount in amount_matches:
                        if len(amount) >= 3:  # Likely an amount in cents
                            invoices = db_session.query(Invoice).filter(Invoice.amount_cents == int(amount)).limit(3).all()
                            for invoice in invoices:
                                client = db_session.query(Client).filter(Client.id == invoice.client_id).first()
                                invoice_dict = {c.name: getattr(invoice, c.name) for c in invoice.__table__.columns}
                                client_dict = {c.name: getattr(client, c.name) for c in client.__table__.columns} if client else {}
                                results.append({
                                    "type": "invoice",
                                    "data": {
                                        **invoice_dict,
                                        "client": client_dict
                                    }
                                })
                except Exception:
                    pass
                finally:
                    if db_session:
                        db_session.close()
            return results
        
        async def search_vps_plans():
            results = []
            # Only search for VPS plans if the query is truly VPS-related
            if entities.get('plan_related') and SQLITE_AVAILABLE:
                db_session = None
                try:
                    db_session = self.db.get_db_session()
                    from app.models import VPSPlan
                    
                    # Extract actual query to determine if it's truly VPS-related
                    actual_query = prompt
                    if 'A user asked: "' in prompt:
                        try:
                            actual_query = prompt.split('A user asked: "', 1)[1].split('"')[0]
                        except:
                            actual_query = prompt
                    
                    # Check if it's VPS-related
                    vps_related_terms = ['vps', 'plan', 'pricing', 'price', 'cost', 'buy', 'purchase', 'plans', 'package', 'subscription', 'monthly', 'annual', 'vps plan', 'vps pricing', 'vps cost']
                    is_vps_query = any(term in actual_query.lower() for term in vps_related_terms)
                    
                    if is_vps_query:
                        # Search for VPS plans
                        plans = db_session.query(VPSPlan).limit(5).all()  # Limit for performance
                        
                        relevant_plans = []
                        for plan in plans:
                            plan_dict = {c.name: getattr(plan, c.name) for c in plan.__table__.columns}
                            relevant_plans.append(plan_dict)
                        
                        if relevant_plans:
                            results.append({
                                "type": "vps_plan",
                                "data": relevant_plans
                            })
                except Exception:
                    pass
                finally:
                    if db_session:
                        db_session.close()
            return results
        
        # Execute database searches concurrently
        client_results, invoice_results, plan_results = await asyncio.gather(
            search_clients(), search_invoices(), search_vps_plans(), return_exceptions=True
        )
        
        # Handle potential exceptions from gather
        if not isinstance(client_results, Exception):
            db_results.extend(client_results)
        if not isinstance(invoice_results, Exception):
            db_results.extend(invoice_results)
        if not isinstance(plan_results, Exception):
            db_results.extend(plan_results)
        
        # Search FAQ for common questions (only if query is VPS-related)
        user_query = prompt
        if 'A user asked: "' in prompt and '"' in prompt.split('A user asked: "', 1)[1]:
            try:
                user_query = prompt.split('A user asked: "', 1)[1].split('"')[0]
            except:
                pass
        
        # Determine if the query is VPS-related to decide if we should search FAQs
        entities = self.extract_entities_from_prompt(user_query)
        is_vps_related = entities.get('vps_related', False)
        
        if is_vps_related or not entities.get('off_topic', False):
            faq_results = self.search_faq_in_db(user_query)
            if faq_results:
                db_results.append({
                    "type": "faq",
                    "data": faq_results
                })
        
        # If we found DB results, handle them
        if db_results:
            # Determine response based on result types
            has_vps_plans = any(result['type'] == 'vps_plan' for result in db_results)
            has_faqs = any(result['type'] == 'faq' for result in db_results)
            has_client_info = any(result['type'] == 'client' for result in db_results)
            has_invoice_info = any(result['type'] == 'invoice' for result in db_results)
            
            # Prepare concise, relevant information based on result types
            response_parts = []
            
            if has_vps_plans:
                for result in db_results:
                    if result['type'] == 'vps_plan':
                        plans = result['data']
                        for plan in plans[:2]:  # Limit to 2 plans
                            features_str = plan.get('features', '[]')
                            try:
                                import ast
                                features_list = ast.literal_eval(features_str) if isinstance(features_str, str) else features_str
                                if isinstance(features_list, list):
                                    features = ', '.join(features_list[:4])
                                else:
                                    features = str(features_list)[:50]
                            except (ValueError, SyntaxError):
                                features = str(features_str)[:50]
                            
                            plan_info = (
                                f"**{plan.get('name', 'N/A')}** - ${plan.get('price_usd_monthly', 'N/A')}/month\n"
                                f"  • CPU: {plan.get('cpu_cores', 'N/A')} cores, RAM: {plan.get('ram_gb', 'N/A')}GB\n"
                                f"  • Storage: {plan.get('storage_gb', 'N/A')}GB {plan.get('storage_type', 'N/A')}\n"
                                f"  • Bandwidth: {plan.get('bandwidth_tb', 'N/A')}TB\n"
                                f"  • Features: {features}"
                            )
                            response_parts.append(plan_info)
            
            if has_faqs:
                for result in db_results:
                    if result['type'] == 'faq':
                        faqs = result['data']
                        for faq in faqs[:2]:  # Limit to 2 FAQs
                            response_parts.append(f"Q: {faq['question']}\nA: {faq['answer']}")
            
            if has_client_info:
                for result in db_results:
                    if result['type'] == 'client':
                        client = result['data']
                        client_info = f"Client: {client.get('name', 'N/A')}, Plan: {client.get('plan', 'N/A')}, Status: {'Active' if client.get('active', True) else 'Inactive'}"
                        response_parts.append(client_info)
            
            if has_invoice_info:
                for result in db_results:
                    if result['type'] == 'invoice':
                        invoice = result['data']
                        client_info = invoice.get('client', {})
                        client_name = client_info.get('name', 'N/A') if client_info else 'N/A'
                        invoice_info = f"Invoice: ${invoice.get('amount_cents', 0)/100:.2f}, Status: {invoice.get('status', 'N/A')}, For: {client_name}"
                        response_parts.append(invoice_info)
            
            info_text = "\n\n".join(response_parts)
            
            # Use LLM to frame a focused, concise response based on the found information
            if info_text.strip():
                llm_prompt = f"Based on this information, respond concisely to the user query '{prompt}': {info_text}"
                llm_response = await self.handle_llm_request(llm_prompt)
                
                if isinstance(llm_response, dict) and "response" in llm_response:
                    return {
                        "source": "database",
                        "data": llm_response["response"],
                        "message": "Information found and response framed by LLM."
                    }
                else:
                    # If LLM fails, return the information directly
                    return {
                        "source": "database",
                        "data": info_text,
                        "message": "Found relevant information in the database."
                    }
            else:
                # If somehow we have results but no text, return generic message
                return {
                    "source": "database",
                    "data": "I found information in our database related to your query.",
                    "message": "Generic database result."
                }
        
        # If no DB results found, fall back to LLM
        else:
            # Check if query is off-topic or general conversation
            if entities.get('off_topic', False):
                return {
                    "source": "llm",
                    "data": "I'm a VPS management assistant and can only help with VPS-related questions. Please ask a question related to VPS services, hosting, or server management.",
                    "message": "Off-topic query detected"
                }
            elif entities.get('general_conversation', False) and not entities.get('vps_related', False):
                return {
                    "source": "llm", 
                    "data": "I'm a VPS management assistant. I can help you with VPS-related questions such as server plans, billing, technical support, and account management. What would you like to know about your VPS?",
                    "message": "General conversation detected, redirected to VPS assistance"
                }
            
            # Use Ollama to directly answer the user's query
            llm_response = await self.handle_llm_request(prompt)
            
            if isinstance(llm_response, dict) and "error" in llm_response:
                error_msg = llm_response["error"]
                if "timeout" in error_msg.lower() or "gpu" in error_msg.lower():
                    return {
                        "source": "database_or_timeout", 
                        "data": [],
                        "message": "Using local database information since LLM service is slow - no specific information found in database"
                    }
                else:
                    return {
                        "source": "llm_error", 
                        "error": error_msg,
                        "message": f"LLM processing failed: {error_msg}"
                    }
            
            return {
                "source": "llm",
                "data": llm_response.get("response", ""),
                "message": "Answer generated by LLM based on user query"
            }
    
    async def process_request(self, request: MCPRequest) -> MCPResponse:
        """Process MCP request and return response"""
        try:
            if request.source == "sqlite":
                result = self.handle_sqlite_operation(
                    operation=request.operation,
                    table=request.collection,
                    data=request.data,
                    query=request.query
                )
                return MCPResponse(success=True, data=result)
            
            elif request.source == "mongodb":
                result = await self.handle_mongo_operation(
                    operation=request.operation,
                    collection=request.collection,
                    data=request.data,
                    query=request.query
                )
                return MCPResponse(success=True, data=result)
            
            elif request.source == "llm":
                if request.llm_prompt:
                    # Check if this is a hybrid request by looking at the operation
                    if request.operation == "hybrid":
                        result = await self.handle_hybrid_request(request.llm_prompt)
                    else:
                        result = await self.handle_llm_request(request.llm_prompt)
                    return MCPResponse(success=True, data=result)
                else:
                    return MCPResponse(success=False, message="LLM prompt is required")
            
            else:
                return MCPResponse(success=False, message=f"Unknown source: {request.source}")
        
        except Exception as e:
            return MCPResponse(success=False, message=str(e))


# Initialize the MCP handler
mcp_handler = MCPHandler()

app = FastAPI(
    title="MCP Server for VPS Management System",
    timeout=15.0  # Set faster timeout
)

@app.post("/mcp", response_model=MCPResponse)
async def mcp_endpoint(request: MCPRequest):
    """Main MCP endpoint"""
    return await mcp_handler.process_request(request)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

# Shutdown event to properly close connections
@app.on_event("shutdown")
def shutdown_event():
    # Close MongoDB connection if available
    if mcp_handler.db.mongo_client:
        mcp_handler.db.mongo_client.close()
    # Shutdown the Ollama executor
    if hasattr(mcp_handler, 'ollama_executor'):
        mcp_handler.ollama_executor.shutdown(wait=True)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)