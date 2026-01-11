"""Invoice model for KSeF invoices."""
from datetime import datetime, date
from decimal import Decimal
from typing import Optional, Dict, Any

from app.extensions import db


class Invoice(db.Model):
    """Invoice model for KSeF e-invoices."""
    
    __tablename__ = "invoices"
    
    id: int = db.Column(db.Integer, primary_key=True)
    user_id: int = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    
    # Invoice details
    invoice_number: str = db.Column(db.String(50), nullable=False)
    seller_nip: str = db.Column(db.String(10), nullable=False, index=True)
    buyer_nip: Optional[str] = db.Column(db.String(10), nullable=True, index=True)
    issue_date: date = db.Column(db.Date, nullable=False)
    
    # Amounts
    net_amount: Decimal = db.Column(db.Numeric(12, 2), nullable=False)
    vat_amount: Decimal = db.Column(db.Numeric(12, 2), nullable=False)
    gross_amount: Decimal = db.Column(db.Numeric(12, 2), nullable=False)
    
    # Status tracking
    status: str = db.Column(
        db.String(20), 
        default="draft", 
        nullable=False,
        index=True
    )  # draft, sent, accepted, rejected
    
    # KSeF integration
    ksef_reference_number: Optional[str] = db.Column(db.String(100), nullable=True, index=True)
    ksef_number: Optional[str] = db.Column(db.String(100), nullable=True, unique=True)
    
    # Timestamps
    created_at: datetime = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at: datetime = db.Column(
        db.DateTime, 
        default=datetime.utcnow, 
        onupdate=datetime.utcnow,
        nullable=False
    )
    
    # Relationships
    user = db.relationship("User", back_populates="invoices")
    
    def __repr__(self) -> str:
        return f"<Invoice {self.invoice_number}>"
    
    def to_ksef_format(self) -> Dict[str, Any]:
        """Convert invoice to KSeF XML-compatible format.
        
        Returns:
            Dictionary with invoice data in KSeF format
        """
        return {
            "invoiceNumber": self.invoice_number,
            "seller": {
                "nip": self.seller_nip
            },
            "buyer": {
                "nip": self.buyer_nip
            } if self.buyer_nip else None,
            "issueDate": self.issue_date.isoformat(),
            "amounts": {
                "net": str(self.net_amount),
                "vat": str(self.vat_amount),
                "gross": str(self.gross_amount)
            }
        }
