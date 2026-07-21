import sys
import os
from datetime import date
from typing import List, Optional

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 1. FastAPI and Middleware Imports
from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from services.payroll_engine import PayrollRuleEngine
from services.ai_scheduler import AIShiftScheduler
from services.document_agent import AIDocumentAgentService
from services.reminder_engine import NotificationReminderService
from services.hr_engine import HRAssistantEngine
from services.database import get_db, engine
import services.models as models

# 2. Initialize FastAPI App
app = FastAPI(title="Lintasan Seta HR Engine")

# 3. Attach CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 4. Bind database tables
models.Base.metadata.create_all(bind=engine)

# Service Injections
payroll = PayrollRuleEngine()
scheduler = AIShiftScheduler()
doc_agent = AIDocumentAgentService()
reminder = NotificationReminderService()
hr_manager = HRAssistantEngine()

# ============================================================
# 🔑 AUTO-SEED MASTER ACCOUNTS ON STARTUP
# ============================================================
@app.on_event("startup")
def seed_initial_master_accounts():
    db = next(get_db())
    try:
        # Check or Create CEO Master Account
        ceo_user = db.query(models.User).filter(
            (models.User.full_name == "ceo") | (models.User.full_name == "Teri")
        ).first()

        if not ceo_user:
            ceo_user = models.User(
                full_name="ceo",
                phone_number="0123456789",
                is_admin=True,
                has_crane_license=False
            )
            db.add(ceo_user)
            print("✅ Master CEO Account ('ceo') created.")

        # Check or Create Default Worker Account
        worker_user = db.query(models.User).filter(
            (models.User.full_name == "worker") | (models.User.full_name == "Golden Goh")
        ).first()

        if not worker_user:
            worker_user = models.User(
                full_name="Golden Goh",
                phone_number="0198765432",
                is_admin=False,
                has_crane_license=True
            )
            db.add(worker_user)
            print("✅ Master Worker Account ('Golden Goh') created.")

        db.commit()
    except Exception as e:
        print(f"⚠️ Seeding notice: {e}")
        db.rollback()
    finally:
        db.close()

# ============================================================
# 🔑 AUTHENTICATION & USER MANAGEMENT
# ============================================================
class LoginSchema(BaseModel):
    username: str
    password: str

@app.post("/api/auth/login")
def login(payload: LoginSchema, db: Session = Depends(get_db)):
    clean_user = payload.username.strip()

    # Search DB by full_name or phone_number
    user = db.query(models.User).filter(
        (models.User.full_name.ilike(clean_user)) | 
        (models.User.phone_number == clean_user)
    ).first()

    # Dynamic fallbacks for quick testing
    if not user:
        if clean_user.lower() == "ceo":
            user = db.query(models.User).filter(models.User.full_name == "ceo").first()
        elif clean_user.lower() in ["worker", "golden goh"]:
            user = db.query(models.User).filter(models.User.full_name == "Golden Goh").first()

    if not user:
        raise HTTPException(status_code=401, detail="User account not found")

    role = "ceo" if user.is_admin else "worker"

    return {
        "access_token": f"token-{user.id}",
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "full_name": user.full_name,
            "email": f"{user.full_name.lower().replace(' ', '')}@lintasansetia.com",
            "role": role
        }
    }

class UserCreate(BaseModel):
    full_name: str
    phone_number: str
    password: Optional[str] = "123456"
    is_admin: bool = False
    has_crane_license: bool = False 

@app.post("/api/v1/users/register")
def register_new_user(user_data: UserCreate, db: Session = Depends(get_db)):
    new_user = models.User(
        full_name=user_data.full_name,
        phone_number=user_data.phone_number,
        is_admin=user_data.is_admin,
        has_crane_license=user_data.has_crane_license
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User successfully registered", "user_id": new_user.id, "name": new_user.full_name}

# ============================================================
# 📋 LEAVES & CLAIMS DATA ENDPOINTS (Added for Frontend Sync)
# ============================================================
class DecisionSchema(BaseModel):
    decision: str

@app.get("/api/admin/leaves")
def get_all_leaves_admin(db: Session = Depends(get_db)):
    leaves = db.query(models.LeaveRequest).all() if hasattr(models, 'LeaveRequest') else []
    return leaves

@app.get("/api/worker/leaves")
def get_worker_leaves(db: Session = Depends(get_db)):
    leaves = db.query(models.LeaveRequest).all() if hasattr(models, 'LeaveRequest') else []
    return leaves

@app.get("/api/admin/claims")
def get_all_claims_admin(db: Session = Depends(get_db)):
    claims = db.query(models.ExpenseClaim).all() if hasattr(models, 'ExpenseClaim') else []
    return claims

@app.get("/api/worker/claims")
def get_worker_claims(db: Session = Depends(get_db)):
    claims = db.query(models.ExpenseClaim).all() if hasattr(models, 'ExpenseClaim') else []
    return claims

@app.post("/api/admin/leaves/{leave_id}/decision")
def decide_leave(leave_id: str, payload: DecisionSchema):
    return {"status": "success", "id": leave_id, "decision": payload.decision}

@app.post("/api/admin/claims/{claim_id}/decision")
def decide_claim(claim_id: str, payload: DecisionSchema):
    return {"status": "success", "id": claim_id, "decision": payload.decision}

# ============================================================
# OTHER CORE DOMAIN ENDPOINTS
# ============================================================
@app.get("/")
def health_check():
    return {"status": "online", "system": "Lintasan Seta HR Framework"}

@app.post("/api/v1/payroll/calculate")
def run_deduction(salary: float, total_days: int, unpaid_days: int):
    deduction = payroll.calculate_unpaid_leave_deduction(salary, total_days, unpaid_days)
    return {"base_salary": salary, "deduction_amount": deduction, "net_salary": salary - deduction}

@app.get("/api/v1/shifts/optimize")
def get_shift_recommendations(driver_id: int, date: str, db: Session = Depends(get_db)):
    recommendations = scheduler.recommend_workload_distribution(
        db=db, absent_driver_id=driver_id, target_date=date
    )
    return {"query_date": date, "absent_driver_id": driver_id, "optimized_replacement_pool": recommendations}

@app.post("/api/v1/webhook/whatsapp")
def incoming_whatsapp_msg(From: str, Body: str, db: Session = Depends(get_db)):
    cleaned_text = Body.strip().upper()
    if cleaned_text.startswith("APPROVE") or cleaned_text.startswith("REJECT"):
        reply_message = doc_agent.process_ceo_interactive_reply(db=db, sender_number=From, incoming_body=Body)
        return {"webhook_status": "processed", "whatsapp_reply_body": reply_message}
    return doc_agent.process_incoming_whatsapp_query(sender_number=From, text_message=Body)

@app.post("/api/v1/tasks/reminders")
def run_background_reminders():
    return reminder.trigger_stalled_request_check()

@app.post("/api/v1/documents/upload")
def upload_secure_document(
    filename: str, 
    document_type: str, 
    file_url: str, 
    document_category: str = "WORKER_SUBMISSION", 
    current_user_id: int = Header(...)
):
    result = doc_agent.authorize_and_upload_document(
        user_id=current_user_id,
        filename=filename,
        doc_type=document_type,
        category=document_category,
        mock_file_url=file_url
    )
    if result["status"] == "unauthorized":
        raise HTTPException(status_code=403, detail=result["message"]) 
    return result

@app.post("/api/v1/hr/leave/apply")
def apply_for_leave(
    leave_type: str, 
    start_date: date, 
    end_date: date, 
    total_days: int, 
    current_user_id: int = Header(...),
    db: Session = Depends(get_db)
):
    result = hr_manager.process_leave_request(
        db=db, worker_id=current_user_id, leave_type=leave_type, start=start_date, end=end_date, total_days=total_days
    )
    if result["status"] in ["error", "rejected"]:
        raise HTTPException(status_code=400, detail=result.get("reason", "Invalid Transaction"))
    reminder.send_instant_ceo_alert(
        worker_name=result["worker_name"],
        request_type="LEAVE APPLICATION",
        detail=f"{result['days_requested']} day(s) of {result['leave_type']} requested."
    )
    return result

@app.post("/api/v1/hr/claims/submit")
def submit_expense_claim(claim_type: str, amount: float, receipt_doc_id: int, current_user_id: int = Header(...)):
    result = hr_manager.process_claim_submission(
        worker_id=current_user_id, claim_type=claim_type, amount=amount, document_id=receipt_doc_id
    )
    if result["status"] == "error":
        raise HTTPException(status_code=400, detail=result["reason"])
    return result