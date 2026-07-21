from config.app_config import GLOBAL_UX_CONFIG

class NotificationReminderService:
    def __init__(self):
        # In a production run, you instantiate your Twilio Client here:
        # self.client = Client(account_sid, auth_token)
        pass

    def send_instant_ceo_alert(self, worker_name: str, request_type: str, detail: str) -> bool:
        """
        Builds the SMS payload template and pushes the transactional string 
        directly to the CEO's registered phone number gateway.
        """
        # 1. Grab target routing properties out of our isolated configuration mapping
        ceo_phone = GLOBAL_UX_CONFIG["CEO_TARGET_PHONE"]
        
        # 2. Format the message copy using values passed from our active API route
        sms_text = (
            f"🔔 *Lintasan Seta HR Update*\n\n"
            f"👤 Worker '{worker_name}' has just logged a new {request_type} request.\n"
            f"📊 Details: {detail}\n\n"
            f"Please log into the admin dashboard pane to evaluate."
        )
        
        # 3. Simulate network socket pipeline delivery
        print(f"\n--- [OUTBOUND SMS API TRANSACTION GATEWAY] ---")
        print(f"From: {GLOBAL_UX_CONFIG['TWILIO_MOCK_SENDER']}")
        print(f"To: {ceo_phone}")
        print(f"Message Content:\n{sms_text}")
        print(f"-----------------------------------------------\n")
        
        return True