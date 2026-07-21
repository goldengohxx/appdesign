# config/app_config.py

GLOBAL_UX_CONFIG = {
    # ------------------ Security & Access ------------------
    "AUTHORIZED_ADMIN_NUMBERS": ["+60123136690", "+60123139301"], # Whitelisted CEO/Admin phones
    
    # ------------------ WhatsApp Document Agent ------------------
    "SEARCH_STARTING_MSG": "🔍 *AI Agent:* Searching the system vault for: '{query}'...",
    "DOCUMENT_FOUND_MSG": "📄 *Document Found!*\n\n🏷️ *Filename:* {filename}\n📦 *Type:* {file_type}\n📎 *Link:* {download_url}\n\n_You can now forward this directly to your client._",
    "NOT_FOUND_MSG": "❌ *AI Agent:* Could not find a matching driver IC or vehicle insurance matching '{query}'.",
    "UNAUTHORIZED_MSG": "🚫 *Security Alert:* You do not have permission to access the system document vault.",
    
    # ------------------ Notification Engine ------------------
    "HOURS_BEFORE_LEAVE_REMINDER": 24, # Adjust the nagging delay easily
    "HOURS_BEFORE_CLAIM_REMINDER": 48,
    "CEO_PENDING_ALERT_SMS": "⏳ [REMINDER] Lintasan Seta HR: You have {count} pending requests waiting for review.",
    "DRIVER_STATUS_UPDATE_PUSH": "📢 Your {request_type} submitted on {date} has been updated to: {status}.",
    
    # ⚡ ADD THESE TWO LINES FOR THE SMS ENGINE TO WORK:
    "CEO_TARGET_PHONE": "+60123136690",  # The CEO's active phone number to alert
    "TWILIO_MOCK_SENDER": "+1234567890", # The corporate gateway number
    
    # ------------------ WhatsApp Interactive Approval System ------------------
    "APPROVAL_SUCCESS_MSG": "✅ Leave Application ID {app_id} has been successfully APPROVED by the CEO.",
    "REJECTION_SUCCESS_MSG": "❌ Leave Application ID {app_id} has been REJECTED.",
    "INVALID_COMMAND_MSG": "⚠️ Invalid command structure. Please reply with either 'APPROVE [ID]' or 'REJECT [ID]'.",
    
    # ------------------ Core Payroll Engine ------------------
    "MALAYSIAN_DAILY_DEDUCTION_MULTIPLIER": 1.0, # Formula modifier based on Employment Act guidelines
}