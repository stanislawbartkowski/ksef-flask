"""Invoice schemas for request/response serialization."""
from marshmallow import Schema, fields, validate, validates, ValidationError
from datetime import date


class InvoiceSchema(Schema):
    """Schema for invoice serialization/deserialization."""
    
    id = fields.Int(dump_only=True)
    user_id = fields.Int(dump_only=True)
    
    # Invoice details
    invoice_number = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=50)
    )
    seller_nip = fields.Str(
        required=True,
        validate=validate.Length(equal=10)
    )
    buyer_nip = fields.Str(
        allow_none=True,
        validate=validate.Length(equal=10)
    )
    issue_date = fields.Date(required=True)
    
    # Amounts
    net_amount = fields.Decimal(
        required=True,
        places=2,
        validate=validate.Range(min=0)
    )
    vat_amount = fields.Decimal(
        required=True,
        places=2,
        validate=validate.Range(min=0)
    )
    gross_amount = fields.Decimal(
        required=True,
        places=2,
        validate=validate.Range(min=0)
    )
    
    # Status and KSeF integration
    status = fields.Str(dump_only=True)
    ksef_reference_number = fields.Str(dump_only=True)
    ksef_number = fields.Str(dump_only=True)
    
    # Timestamps
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    
    @validates("seller_nip")
    def validate_seller_nip(self, value: str) -> None:
        """Validate Polish NIP number format."""
        if not value.isdigit():
            raise ValidationError("NIP must contain only digits")
        
        if not _is_valid_nip(value):
            raise ValidationError("Invalid NIP checksum")
    
    @validates("buyer_nip")
    def validate_buyer_nip(self, value: str) -> None:
        """Validate Polish NIP number format for buyer."""
        if value is None:
            return
        
        if not value.isdigit():
            raise ValidationError("NIP must contain only digits")
        
        if not _is_valid_nip(value):
            raise ValidationError("Invalid NIP checksum")
    
    @validates("issue_date")
    def validate_issue_date(self, value: date) -> None:
        """Validate that issue date is not in the future."""
        if value > date.today():
            raise ValidationError("Issue date cannot be in the future")


class InvoiceListSchema(Schema):
    """Simplified schema for invoice list responses."""
    
    id = fields.Int()
    invoice_number = fields.Str()
    seller_nip = fields.Str()
    buyer_nip = fields.Str()
    issue_date = fields.Date()
    gross_amount = fields.Decimal(places=2)
    status = fields.Str()
    ksef_number = fields.Str()
    created_at = fields.DateTime()


def _is_valid_nip(nip: str) -> bool:
    """Validate Polish NIP checksum.
    
    Args:
        nip: 10-digit NIP number as string
    
    Returns:
        True if NIP checksum is valid
    """
    if len(nip) != 10:
        return False
    
    weights = [6, 5, 7, 2, 3, 4, 5, 6, 7]
    
    checksum = sum(int(nip[i]) * weights[i] for i in range(9)) % 11
    
    return checksum == int(nip[9])
