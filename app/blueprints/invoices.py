"""Invoices blueprint for KSeF invoice management."""
from flask import Blueprint, request, current_app
from flask_restful import Api, Resource
from flask_jwt_extended import jwt_required, get_jwt_identity
from typing import Dict, Any

from app.schemas.invoice import InvoiceSchema, InvoiceListSchema
from app.errors import NotFoundError, ValidationError, KSeFError
from app.models.invoice import Invoice
from app.extensions import db, cache
from app.utils.ksef_client import KSeFClient

invoices_bp = Blueprint("invoices", __name__)
api = Api(invoices_bp)

# Schema instances
invoice_schema = InvoiceSchema()
invoice_list_schema = InvoiceListSchema(many=True)


class InvoiceList(Resource):
    """Invoice list and creation endpoint."""
    
    @jwt_required()
    def get(self):
        """Get paginated list of invoices for current user.
        
        Query params:
            page: Page number (default: 1)
            per_page: Items per page (default: 20, max: 100)
            status: Filter by invoice status
        
        Returns:
            JSON response with paginated invoice list
        """
        current_user_id = get_jwt_identity()
        
        # Parse query parameters
        page = request.args.get("page", 1, type=int)
        per_page = min(request.args.get("per_page", 20, type=int), 100)
        status = request.args.get("status")
        
        # Build query
        query = Invoice.query.filter_by(user_id=current_user_id)
        
        if status:
            query = query.filter_by(status=status)
        
        # Execute paginated query
        pagination = query.order_by(Invoice.created_at.desc()).paginate(
            page=page, 
            per_page=per_page,
            error_out=False
        )
        
        return {
            "items": invoice_list_schema.dump(pagination.items),
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total_pages": pagination.pages,
                "total_items": pagination.total,
                "has_next": pagination.has_next,
                "has_prev": pagination.has_prev
            }
        }, 200
    
    @jwt_required()
    def post(self):
        """Create a new invoice.
        
        Returns:
            JSON response with created invoice data
        """
        current_user_id = get_jwt_identity()
        json_data = request.get_json()
        
        if not json_data:
            raise ValidationError("No input data provided")
        
        # Validate input
        data = invoice_schema.load(json_data)
        
        # Create invoice
        invoice = Invoice(
            user_id=current_user_id,
            invoice_number=data["invoice_number"],
            seller_nip=data["seller_nip"],
            buyer_nip=data.get("buyer_nip"),
            issue_date=data["issue_date"],
            net_amount=data["net_amount"],
            vat_amount=data["vat_amount"],
            gross_amount=data["gross_amount"],
            status="draft"
        )
        
        db.session.add(invoice)
        db.session.commit()
        
        current_app.logger.info(f"Invoice {invoice.id} created by user {current_user_id}")
        
        return invoice_schema.dump(invoice), 201


class InvoiceDetail(Resource):
    """Single invoice operations endpoint."""
    
    @jwt_required()
    def get(self, invoice_id: int):
        """Get invoice details by ID.
        
        Args:
            invoice_id: Invoice database ID
        
        Returns:
            JSON response with invoice data
        """
        current_user_id = get_jwt_identity()
        
        invoice = Invoice.query.filter_by(
            id=invoice_id, 
            user_id=current_user_id
        ).first()
        
        if not invoice:
            raise NotFoundError("Invoice", invoice_id)
        
        return invoice_schema.dump(invoice), 200
    
    @jwt_required()
    def put(self, invoice_id: int):
        """Update invoice by ID.
        
        Args:
            invoice_id: Invoice database ID
        
        Returns:
            JSON response with updated invoice data
        """
        current_user_id = get_jwt_identity()
        json_data = request.get_json()
        
        if not json_data:
            raise ValidationError("No input data provided")
        
        invoice = Invoice.query.filter_by(
            id=invoice_id, 
            user_id=current_user_id
        ).first()
        
        if not invoice:
            raise NotFoundError("Invoice", invoice_id)
        
        if invoice.status != "draft":
            raise ValidationError("Only draft invoices can be modified")
        
        # Validate and update
        data = invoice_schema.load(json_data, partial=True)
        
        for key, value in data.items():
            setattr(invoice, key, value)
        
        db.session.commit()
        
        return invoice_schema.dump(invoice), 200
    
    @jwt_required()
    def delete(self, invoice_id: int):
        """Delete invoice by ID.
        
        Args:
            invoice_id: Invoice database ID
        
        Returns:
            Empty response with 204 status
        """
        current_user_id = get_jwt_identity()
        
        invoice = Invoice.query.filter_by(
            id=invoice_id, 
            user_id=current_user_id
        ).first()
        
        if not invoice:
            raise NotFoundError("Invoice", invoice_id)
        
        if invoice.status not in ("draft", "rejected"):
            raise ValidationError("Only draft or rejected invoices can be deleted")
        
        db.session.delete(invoice)
        db.session.commit()
        
        current_app.logger.info(f"Invoice {invoice_id} deleted by user {current_user_id}")
        
        return "", 204


class InvoiceSend(Resource):
    """Send invoice to KSeF endpoint."""
    
    @jwt_required()
    def post(self, invoice_id: int):
        """Send invoice to KSeF system.
        
        Args:
            invoice_id: Invoice database ID
        
        Returns:
            JSON response with KSeF submission result
        """
        current_user_id = get_jwt_identity()
        
        invoice = Invoice.query.filter_by(
            id=invoice_id, 
            user_id=current_user_id
        ).first()
        
        if not invoice:
            raise NotFoundError("Invoice", invoice_id)
        
        if invoice.status != "draft":
            raise ValidationError("Only draft invoices can be sent to KSeF")
        
        # Send to KSeF
        ksef_client = KSeFClient()
        
        try:
            result = ksef_client.send_invoice(invoice.to_ksef_format())
            
            # Update invoice status
            invoice.status = "sent"
            invoice.ksef_reference_number = result.get("referenceNumber")
            db.session.commit()
            
            current_app.logger.info(
                f"Invoice {invoice_id} sent to KSeF with reference {invoice.ksef_reference_number}"
            )
            
            return {
                "message": "Invoice sent successfully",
                "ksef_reference_number": invoice.ksef_reference_number
            }, 200
            
        except Exception as e:
            current_app.logger.error(f"KSeF submission failed: {str(e)}")
            raise KSeFError(f"Failed to send invoice to KSeF: {str(e)}")


class InvoiceStatus(Resource):
    """Check invoice status in KSeF."""
    
    @jwt_required()
    @cache.cached(timeout=60, query_string=True)
    def get(self, invoice_id: int):
        """Get invoice status from KSeF.
        
        Args:
            invoice_id: Invoice database ID
        
        Returns:
            JSON response with KSeF status
        """
        current_user_id = get_jwt_identity()
        
        invoice = Invoice.query.filter_by(
            id=invoice_id, 
            user_id=current_user_id
        ).first()
        
        if not invoice:
            raise NotFoundError("Invoice", invoice_id)
        
        if not invoice.ksef_reference_number:
            return {"status": invoice.status, "ksef_status": None}, 200
        
        # Check KSeF status
        ksef_client = KSeFClient()
        
        try:
            ksef_status = ksef_client.get_invoice_status(invoice.ksef_reference_number)
            
            # Update local status if changed
            if ksef_status.get("status") == "accepted" and invoice.status != "accepted":
                invoice.status = "accepted"
                invoice.ksef_number = ksef_status.get("ksefNumber")
                db.session.commit()
            
            return {
                "status": invoice.status,
                "ksef_status": ksef_status
            }, 200
            
        except Exception as e:
            current_app.logger.error(f"KSeF status check failed: {str(e)}")
            raise KSeFError(f"Failed to check invoice status: {str(e)}")


api.add_resource(InvoiceList, "/")
api.add_resource(InvoiceDetail, "/<int:invoice_id>")
api.add_resource(InvoiceSend, "/<int:invoice_id>/send")
api.add_resource(InvoiceStatus, "/<int:invoice_id>/status")
