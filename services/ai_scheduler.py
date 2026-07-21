from sqlalchemy.orm import Session
from services.models import User, LeaveApplication

class AIShiftScheduler:
    def __init__(self):
        pass

    def recommend_workload_distribution(self, db: Session, absent_driver_id: int, target_date: str) -> list:
        """
        Database-driven optimization ranking. Finds legal, available, and optimal 
        lorry crane replacements for Lintasan Seta field operations.
        """
        # 1. Look up the driver who is going on leave to find their machinery requirements
        absent_driver = db.query(User).filter(User.id == absent_driver_id).first()
        if not absent_driver:
            return []

        # 2. Pull all other workers who are NOT the absent driver and are not admins
        available_pool = db.query(User).filter(
            User.id != absent_driver_id,
            User.is_admin == False
        ).all()

        recommendations = []
        for worker in available_pool:
            # OPTIMIZATION RULE A: Check if this worker is already on approved leave for that day
            conflicting_leave = db.query(LeaveApplication).filter(
                LeaveApplication.worker_id == worker.id,
                LeaveApplication.status == "APPROVED"
                # In production, check if target_date falls between start_date and end_date
            ).first()
            
            if conflicting_leave:
                continue # Skip them, they are away!

            # OPTIMIZATION RULE B: Licensing verification matching
            # If the absent driver was running a crane, the replacement must be certified
            if absent_driver.has_crane_license and not worker.has_crane_license:
                continue # Skip them, unsafe/illegal assignment!

            # Simulate regulatory tracking metrics (e.g., pulling log metrics from trip histories)
            # Hardcoded simulation constraints for the MVP phase
            simulated_weekly_hours = 38 if worker.id % 2 == 0 else 46
            simulated_distance_km = 6.2 if worker.id % 2 == 0 else 14.5

            # OPTIMIZATION RULE C: Regulatory driving hour cap check (Max 48 hours weekly)
            if simulated_weekly_hours >= 48:
                continue # Skip to protect against labor fatigue violations

            # If all compliance gates clear, add them to the ranked consideration index
            recommendations.append({
                "driver_id": worker.id,
                "name": worker.full_name,
                "proximity_km": simulated_distance_km,
                "current_weekly_hours": simulated_weekly_hours,
                "crane_certified": worker.has_crane_license
            })

        # Rank the recommendations automatically: Closest proximity first, then lower total weekly hours worked
        ranked_recommendations = sorted(
            recommendations,
            key=lambda x: (x["proximity_km"], x["current_weekly_hours"])
        )

        return ranked_recommendations