from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import declarative_base, relationship
import datetime

Base = declarative_base()

class User(Base):
    """
    Core profile management model defining corporate authorization levels.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(100), nullable=False)
    phone_number = Column(String(20), unique=True, index=True, nullable=False)
    is_admin = Column(Boolean, default=False)
    
    # ⚡ ADD THIS NEW COLUMN FIELD TO TRACK QUALIFICATIONS:
    has_crane_license = Column(Boolean, default=False) 
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    uploaded_documents = relationship("CompanyDocument", back_populates="uploader")


class CompanyDocument(Base):
    """
    Unified secure storage tracking both master company records and driver submission claims.
    """
    __tablename__ = "company_documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    document_type = Column(String(50), nullable=False)  # e.g., 'Driver IC', 'Medical Certificate', 'Fuel Receipt' [cite: 74]
    secure_url = Column(String(512), nullable=False)     # Secure cloud link
    
    # SYSTEM SEPARATION CRITERIA:
    # 'ADMIN_VAULT' (Lorry details, corporate profiles) vs 'WORKER_SUBMISSION' (Claims, MCs)
    document_category = Column(String(50), default="WORKER_SUBMISSION", nullable=False)

    # Audit tracking: Links to the specific user who uploaded the file [cite: 233]
    uploaded_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Link back to the user object
    uploader = relationship("User", back_populates="uploaded_documents")


from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Float, Date
# Keep your existing imports and User / CompanyDocument models untouched above!

class LeaveApplication(Base):
    """
    Data model managing leave balances, types, and approval states.
    """
    __tablename__ = "leave_applications"

    id = Column(Integer, primary_key=True, index=True)
    worker_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    leave_type = Column(String(50), nullable=False) # e.g., 'Annual', 'Medical (MC)', 'Unpaid'
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    total_days = Column(Integer, nullable=False)
    
    # Core lifecycle states: 'PENDING', 'APPROVED', 'REJECTED'
    status = Column(String(20), default="PENDING", nullable=False)
    
    # Optional foreign key linking to a doctor's note or MC receipt in company_documents
    supporting_document_id = Column(Integer, ForeignKey("company_documents.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class ClaimSubmission(Base):
    """
    Data model managing employee expenses, toll rates, and out-of-pocket tracking.
    """
    __tablename__ = "claim_submissions"

    id = Column(Integer, primary_key=True, index=True)
    worker_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    claim_type = Column(String(50), nullable=False) # e.g., 'Fuel', 'Toll', 'Maintenance'
    amount = Column(Float, nullable=False)
    
    status = Column(String(20), default="PENDING", nullable=False)
    
    # Mandatory link to uploaded receipt/invoice image file
    receipt_document_id = Column(Integer, ForeignKey("company_documents.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    