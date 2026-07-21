# Rule-based legal calculation engine
from config.app_config import GLOBAL_UX_CONFIG

class PayrollRuleEngine:
    def __init__(self, db_conn=None):
        self.db = db_conn

    def calculate_unpaid_leave_deduction(self, monthly_base_salary: float, total_working_days: int, unpaid_days_taken: int) -> float:
        """
        Calculates strict statutory deductions for unauthorized/unpaid leave.
        """
        if unpaid_days_taken <= 0:
            return 0.0
        
        # Standard Malaysian Employment Act base formula calculation
        daily_rate = monthly_base_salary / total_working_days
        deduction = daily_rate * unpaid_days_taken * GLOBAL_UX_CONFIG["MALAYSIAN_DAILY_DEDUCTION_MULTIPLIER"]
        
        return round(deduction, 2)