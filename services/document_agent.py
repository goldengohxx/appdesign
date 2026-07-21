from sqlalchemy.orm import Session
from config.app_config import GLOBAL_UX_CONFIG
from typing import Dict, Any

class AIDocumentAgentService:
    def __init__(self, db_session=None):
        self.db = db_session

    def authorize_and_upload_document(self, user_id: int, filename: str, doc_type: str, category: str, mock_file_url: str) -> Dict[str, Any]:
        """
        Context-aware security validator permitting workers to upload personal claim assets
        while completely locking down the corporate vault from illicit updates.
        """
        # Mock database user cache for Lintasan Seta users [cite: 23]
        mock_user_db = {
            1: {"id": 1, "name": "CEO Teri Yong", "is_admin": True},
            2: {"id": 2, "name": "Driver Ali", "is_admin": False}
        }
        
        current_user = mock_user_db.get(user_id)
        if not current_user:
            return {"status": "unauthorized", "message": "User profile not found in system storage."}

        # CRITICAL SECURITY BOUNDARY RULE ENFORCEMENT:
        # If the destination targets the core admin asset cache, verify admin status flags explicitly
        if category == "ADMIN_VAULT" and not current_user["is_admin"]:
            return {
                "status": "unauthorized",
                "message": GLOBAL_UX_CONFIG["UNAUTHORIZED_MSG"]
            }

        # Otherwise, if it's a standard worker submission (Claim / MC), allow the transaction to clear
        print(f"[DB COMMIT] {category} Asset '{filename}' stored under account: {current_user['name']}")
        
        return {
            "status": "success",
            "message": f"Successfully registered '{filename}' under category {category}.",
            "document_metadata": {
                "filename": filename,
                "type": doc_type,
                "category": category,
                "uploader_name": current_user["name"],
                "owner_id": user_id
            }
        }

    def process_ceo_interactive_reply(self, db: Session, sender_number: str, incoming_body: str) -> str:
        """
        Parses inbound transaction flags from whitelisted executive lines 
        and updates target database row states dynamically.
        """
        # 1. Security Check: Block execution if the message isn't from an authorized line
        if sender_number not in GLOBAL_UX_CONFIG["AUTHORIZED_ADMIN_NUMBERS"]:
            return GLOBAL_UX_CONFIG["UNAUTHORIZED_MSG"]

        # 2. Normalize text spacing to prevent command parsing errors
        clean_msg = incoming_body.strip().upper()
        words = clean_msg.split()

        if len(words) < 2:
            return GLOBAL_UX_CONFIG["INVALID_COMMAND_MSG"]

        command = words[0]       # Extracts "APPROVE" or "REJECT"
        try:
            target_id = int(words[1]) # Extracts the database ID (e.g., 1)
        except ValueError:
            return GLOBAL_UX_CONFIG["INVALID_COMMAND_MSG"]

        # 3. Locate the targeted leave entry inside the database tables
        from services.models import LeaveApplication
        application = db.query(LeaveApplication).filter(LeaveApplication.id == target_id).first()
        
        if not application:
            return f"❌ System Error: Leave Application ID {target_id} could not be found in the database."

        # 4. State Management Machine Tier
        if command == "APPROVE":
            application.status = "APPROVED"
            db.commit()
            return GLOBAL_UX_CONFIG["APPROVAL_SUCCESS_MSG"].format(app_id=target_id)
            
        elif command == "REJECT":
            application.status = "REJECTED"
            db.commit()
            return GLOBAL_UX_CONFIG["REJECTION_SUCCESS_MSG"].format(app_id=target_id)

        # Catch-all if someone types a non-supported flag word
        return GLOBAL_UX_CONFIG["INVALID_COMMAND_MSG"]