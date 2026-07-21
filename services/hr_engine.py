from sqlalchemy.orm import Session
from services.models import User, LeaveApplication
from datetime import date
from typing import Dict, Any

class HRAssistantEngine:
    def __init__(self):
        pass

    def process_leave_request(self, db: Session, worker_id: int, leave_type: str, start: date, end: date, total_days: int) -> Dict[str, Any]:
        """
        Validates real database record parameters and registers persistent leave tracks.
        """
        # 1. Look up the employee profile entry directly from our users table
        worker = db.query(User).filter(User.id == worker_id).first()
        if not worker:
            return {"status": "error", "reason": "Target worker profile does not exist."}
            
        # 2. Hardcoded logic fallback for statutory allocation limits (MVP phase)
        # In a later step, this will query a dedicated 'leave_balances' table
        max_allowed_annual = 14
        
        # Calculate historical approved leave days taken by this specific driver
        accumulated_days_taken = db.query(LeaveApplication).filter(
            LeaveApplication.worker_id == worker_id,
            LeaveApplication.leave_type == "Annual",
            LeaveApplication.status == "APPROVED"
        ).count() # Simply counting entries for basic threshold validation
        
        available_balance = max_allowed_annual - accumulated_days_taken
        
        if leave_type == "Annual" and total_days > available_balance:
            return {
                "status": "rejected",
                "reason": f"Insufficient leave balance. Requested {total_days} days, but you only have {available_balance} remaining."
            }

        # 3. Security check passed: Build a real row instance mapping to the database shape
        new_application = LeaveApplication(
            worker_id=worker_id,
            leave_type=leave_type,
            start_date=start,
            end_date=end,
            total_days=total_days,
            status="PENDING" # Stays in review pool until CEO alters it
        )
        
        # 4. Commit transaction to PostgreSQL vault securely
        db.add(new_application)
        db.commit()
        db.refresh(new_application) # Fetches the auto-incremented database ID
        
        return {
            "status": "success",
            "application_id": new_application.id,
            "worker_name": worker.full_name,
            "leave_type": new_application.leave_type,
            "days_requested": new_application.total_days,
            "approval_state": new_application.status
        }