"""
Billing Integration
===================

Enterprise billing with usage metering, invoicing, and payment tracking.

Features:
- Usage metering and aggregation
- Invoice generation and management
- Billing cycles and periods
- Payment tracking
- Credit and refund management
- Pricing plans and tiers
- Cost calculation
- Billing analytics
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Any, Set
from uuid import uuid4
from decimal import Decimal
import threading
from collections import defaultdict


# ═══════════════════════════════════════════════════════════════════════════
# ENUMS & CONSTANTS
# ═══════════════════════════════════════════════════════════════════════════

class BillingCycle(Enum):
    """Billing cycle frequency."""
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    ANNUALLY = "annually"
    CUSTOM = "custom"


class InvoiceStatus(Enum):
    """Invoice status."""
    DRAFT = "draft"
    PENDING = "pending"
    PAID = "paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class PaymentStatus(Enum):
    """Payment status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"


class UsageMetricType(Enum):
    """Usage metric types."""
    API_REQUESTS = "api_requests"
    TOKENS_PROCESSED = "tokens_processed"
    COMPUTE_HOURS = "compute_hours"
    STORAGE_GB = "storage_gb"
    BANDWIDTH_GB = "bandwidth_gb"
    MODEL_INFERENCES = "model_inferences"
    WORKFLOW_EXECUTIONS = "workflow_executions"
    CUSTOM = "custom"


# ═══════════════════════════════════════════════════════════════════════════
# PRICING & PLANS
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class PricingTier:
    """Pricing tier with unit cost and volume discounts."""
    tier_id: str
    name: str
    
    # Per-unit pricing
    unit_cost: Decimal
    
    # Volume thresholds (if applicable)
    min_units: int = 0
    max_units: Optional[int] = None
    
    # Metadata
    description: Optional[str] = None
    
    def applies_to(self, units: int) -> bool:
        """Check if tier applies to given unit count."""
        if units < self.min_units:
            return False
        if self.max_units is not None and units > self.max_units:
            return False
        return True


@dataclass
class PricingPlan:
    """Pricing plan for a usage metric."""
    plan_id: str
    metric_type: UsageMetricType
    
    # Base pricing
    base_fee: Decimal = Decimal("0")
    
    # Tiered pricing
    tiers: List[PricingTier] = field(default_factory=list)
    
    # Settings
    currency: str = "USD"
    
    def calculate_cost(self, units: int) -> Decimal:
        """
        Calculate cost for given units.
        
        Uses tiered pricing if configured, otherwise flat rate.
        
        Tier semantics:
        - min_units and max_units define inclusive unit positions (1-indexed)
        - Tier with min=0, max=1000 covers first 1000 units (positions 1-1000)
        - Tier with min=1001, max=5000 covers next units (positions 1001-5000)
        """
        if not self.tiers:
            return self.base_fee
        
        total_cost = self.base_fee
        units_remaining = units
        
        for tier in sorted(self.tiers, key=lambda t: t.min_units):
            if units_remaining <= 0:
                break
            
            # Skip tiers that don't apply yet
            if tier.min_units >= units:
                continue
            
            # Calculate how many units fall in this tier
            if tier.max_units is None:
                # Unlimited tier - all remaining units
                tier_units = units_remaining
            else:
                # Limited tier - calculate units in range
                tier_capacity = tier.max_units - tier.min_units
                tier_units = min(units_remaining, tier_capacity)
            
            if tier_units > 0:
                total_cost += Decimal(tier_units) * tier.unit_cost
                units_remaining -= tier_units
        
        return total_cost


# ═══════════════════════════════════════════════════════════════════════════
# USAGE METERING
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class UsageRecord:
    """Usage record for billing."""
    record_id: str
    
    # Context
    tenant_id: str
    metric_type: UsageMetricType
    
    # Optional fields
    user_id: Optional[str] = None
    units: int = 0
    
    # Timing
    timestamp: datetime = field(default_factory=datetime.now)
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "record_id": self.record_id,
            "tenant_id": self.tenant_id,
            "user_id": self.user_id,
            "metric_type": self.metric_type.value,
            "units": self.units,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata,
        }


@dataclass
class UsageAggregate:
    """Aggregated usage for billing period."""
    tenant_id: str
    metric_type: UsageMetricType
    
    # Aggregates
    total_units: int = 0
    record_count: int = 0
    
    # Period
    period_start: datetime = field(default_factory=datetime.now)
    period_end: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "tenant_id": self.tenant_id,
            "metric_type": self.metric_type.value,
            "total_units": self.total_units,
            "record_count": self.record_count,
            "period_start": self.period_start.isoformat(),
            "period_end": self.period_end.isoformat(),
        }


# ═══════════════════════════════════════════════════════════════════════════
# INVOICING
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class InvoiceLineItem:
    """Individual line item on invoice."""
    item_id: str
    description: str
    
    # Quantity and pricing
    quantity: int
    unit_price: Decimal
    amount: Decimal
    
    # Context
    metric_type: Optional[UsageMetricType] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "item_id": self.item_id,
            "description": self.description,
            "quantity": self.quantity,
            "unit_price": str(self.unit_price),
            "amount": str(self.amount),
            "metric_type": self.metric_type.value if self.metric_type else None,
        }


@dataclass
class Invoice:
    """Invoice for billing period."""
    invoice_id: str
    invoice_number: str
    
    # Context
    tenant_id: str
    
    # Status
    status: InvoiceStatus = InvoiceStatus.DRAFT
    
    # Amounts
    subtotal: Decimal = Decimal("0")
    tax: Decimal = Decimal("0")
    total: Decimal = Decimal("0")
    amount_paid: Decimal = Decimal("0")
    
    # Line items
    line_items: List[InvoiceLineItem] = field(default_factory=list)
    
    # Period
    billing_period_start: datetime = field(default_factory=datetime.now)
    billing_period_end: datetime = field(default_factory=datetime.now)
    
    # Dates
    issue_date: datetime = field(default_factory=datetime.now)
    due_date: Optional[datetime] = None
    paid_date: Optional[datetime] = None
    
    # Settings
    currency: str = "USD"
    
    # Metadata
    notes: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_line_item(self, line_item: InvoiceLineItem) -> None:
        """Add line item to invoice."""
        self.line_items.append(line_item)
        self._recalculate_totals()
    
    def _recalculate_totals(self) -> None:
        """Recalculate invoice totals."""
        self.subtotal = sum(item.amount for item in self.line_items)
        self.total = self.subtotal + self.tax
    
    def is_paid(self) -> bool:
        """Check if invoice is fully paid."""
        return self.status == InvoiceStatus.PAID or self.amount_paid >= self.total
    
    def is_overdue(self) -> bool:
        """Check if invoice is overdue."""
        if self.due_date is None:
            return False
        return datetime.now() > self.due_date and not self.is_paid()
    
    def amount_due(self) -> Decimal:
        """Get remaining amount due."""
        return max(Decimal("0"), self.total - self.amount_paid)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "invoice_id": self.invoice_id,
            "invoice_number": self.invoice_number,
            "tenant_id": self.tenant_id,
            "status": self.status.value,
            "subtotal": str(self.subtotal),
            "tax": str(self.tax),
            "total": str(self.total),
            "amount_paid": str(self.amount_paid),
            "amount_due": str(self.amount_due()),
            "line_items": [item.to_dict() for item in self.line_items],
            "billing_period_start": self.billing_period_start.isoformat(),
            "billing_period_end": self.billing_period_end.isoformat(),
            "issue_date": self.issue_date.isoformat(),
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "paid_date": self.paid_date.isoformat() if self.paid_date else None,
            "currency": self.currency,
            "is_paid": self.is_paid(),
            "is_overdue": self.is_overdue(),
        }


# ═══════════════════════════════════════════════════════════════════════════
# PAYMENTS
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class Payment:
    """Payment record."""
    payment_id: str
    
    # Context
    invoice_id: str
    tenant_id: str
    
    # Amount
    amount: Decimal
    currency: str = "USD"
    
    # Status
    status: PaymentStatus = PaymentStatus.PENDING
    
    # Timing
    payment_date: datetime = field(default_factory=datetime.now)
    processed_date: Optional[datetime] = None
    
    # Payment method
    payment_method: Optional[str] = None
    transaction_id: Optional[str] = None
    
    # Metadata
    notes: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "payment_id": self.payment_id,
            "invoice_id": self.invoice_id,
            "tenant_id": self.tenant_id,
            "amount": str(self.amount),
            "currency": self.currency,
            "status": self.status.value,
            "payment_date": self.payment_date.isoformat(),
            "processed_date": self.processed_date.isoformat() if self.processed_date else None,
            "payment_method": self.payment_method,
            "transaction_id": self.transaction_id,
        }


# ═══════════════════════════════════════════════════════════════════════════
# BILLING MANAGER
# ═══════════════════════════════════════════════════════════════════════════

class BillingManager:
    """
    Billing Manager.
    
    Manages usage metering, invoice generation, and payment tracking.
    
    Features:
    - Usage metering and aggregation
    - Pricing plans with tiered pricing
    - Automatic invoice generation
    - Payment processing
    - Credit and refund management
    - Billing analytics
    
    Example:
        ```python
        billing = BillingManager()
        
        # Configure pricing
        plan = PricingPlan(
            plan_id="api_pricing",
            metric_type=UsageMetricType.API_REQUESTS,
            base_fee=Decimal("10.00"),
            tiers=[
                PricingTier("tier1", "First 1000", Decimal("0.01"), 0, 1000),
                PricingTier("tier2", "Next 9000", Decimal("0.005"), 1001, 10000),
            ]
        )
        billing.add_pricing_plan(plan)
        
        # Record usage
        billing.record_usage(
            tenant_id="tenant_123",
            metric_type=UsageMetricType.API_REQUESTS,
            units=5000
        )
        
        # Generate invoice
        invoice = billing.generate_invoice(
            tenant_id="tenant_123",
            period_start=datetime(2026, 1, 1),
            period_end=datetime(2026, 1, 31)
        )
        
        # Record payment
        payment = billing.record_payment(
            invoice_id=invoice.invoice_id,
            amount=invoice.total
        )
        ```
    """
    
    def __init__(
        self,
        default_billing_cycle: BillingCycle = BillingCycle.MONTHLY,
        default_payment_terms_days: int = 30,
        tax_rate: Decimal = Decimal("0")
    ):
        """
        Initialize billing manager.
        
        Args:
            default_billing_cycle: Default billing cycle
            default_payment_terms_days: Default payment terms in days
            tax_rate: Tax rate as decimal (0.10 = 10%)
        """
        self._pricing_plans: Dict[UsageMetricType, PricingPlan] = {}
        self._usage_records: List[UsageRecord] = []
        self._invoices: Dict[str, Invoice] = {}
        self._payments: Dict[str, Payment] = {}
        self._lock = threading.RLock()
        
        self._default_billing_cycle = default_billing_cycle
        self._default_payment_terms_days = default_payment_terms_days
        self._tax_rate = tax_rate
        
        # Invoice numbering
        self._next_invoice_number = 1
        
        # Statistics
        self._total_usage_records = 0
        self._total_invoices_generated = 0
        self._total_payments_processed = 0
        self._total_revenue = Decimal("0")
    
    # ═══════════════════════════════════════════════════════════════════════
    # PRICING MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════
    
    def add_pricing_plan(self, plan: PricingPlan) -> None:
        """Add pricing plan for metric type."""
        with self._lock:
            self._pricing_plans[plan.metric_type] = plan
    
    def get_pricing_plan(self, metric_type: UsageMetricType) -> Optional[PricingPlan]:
        """Get pricing plan for metric type."""
        with self._lock:
            return self._pricing_plans.get(metric_type)
    
    def calculate_cost(
        self,
        metric_type: UsageMetricType,
        units: int
    ) -> Decimal:
        """
        Calculate cost for metric usage.
        
        Args:
            metric_type: Metric type
            units: Number of units
        
        Returns:
            Cost in currency units
        """
        with self._lock:
            plan = self.get_pricing_plan(metric_type)
            if not plan:
                return Decimal("0")
            
            return plan.calculate_cost(units)
    
    # ═══════════════════════════════════════════════════════════════════════
    # USAGE METERING
    # ═══════════════════════════════════════════════════════════════════════
    
    def record_usage(
        self,
        tenant_id: str,
        metric_type: UsageMetricType,
        units: int,
        user_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> UsageRecord:
        """
        Record usage event.
        
        Args:
            tenant_id: Tenant ID
            metric_type: Metric type
            units: Number of units used
            user_id: Optional user ID
            metadata: Optional metadata
        
        Returns:
            Usage record
        """
        with self._lock:
            record = UsageRecord(
                record_id=f"usage_{uuid4().hex[:12]}",
                tenant_id=tenant_id,
                user_id=user_id,
                metric_type=metric_type,
                units=units,
                metadata=metadata or {},
            )
            
            self._usage_records.append(record)
            self._total_usage_records += 1
            
            return record
    
    def get_usage(
        self,
        tenant_id: str,
        metric_type: Optional[UsageMetricType] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[UsageRecord]:
        """
        Get usage records.
        
        Args:
            tenant_id: Tenant ID
            metric_type: Optional metric type filter
            start_date: Optional start date filter
            end_date: Optional end date filter
        
        Returns:
            List of usage records
        """
        with self._lock:
            records = [r for r in self._usage_records if r.tenant_id == tenant_id]
            
            if metric_type:
                records = [r for r in records if r.metric_type == metric_type]
            
            if start_date:
                records = [r for r in records if r.timestamp >= start_date]
            
            if end_date:
                records = [r for r in records if r.timestamp <= end_date]
            
            return records
    
    def aggregate_usage(
        self,
        tenant_id: str,
        start_date: datetime,
        end_date: datetime
    ) -> List[UsageAggregate]:
        """
        Aggregate usage by metric type for period.
        
        Args:
            tenant_id: Tenant ID
            start_date: Period start
            end_date: Period end
        
        Returns:
            List of usage aggregates by metric type
        """
        with self._lock:
            records = self.get_usage(tenant_id, start_date=start_date, end_date=end_date)
            
            # Group by metric type
            aggregates: Dict[UsageMetricType, UsageAggregate] = {}
            
            for record in records:
                if record.metric_type not in aggregates:
                    aggregates[record.metric_type] = UsageAggregate(
                        tenant_id=tenant_id,
                        metric_type=record.metric_type,
                        period_start=start_date,
                        period_end=end_date,
                    )
                
                agg = aggregates[record.metric_type]
                agg.total_units += record.units
                agg.record_count += 1
            
            return list(aggregates.values())
    
    # ═══════════════════════════════════════════════════════════════════════
    # INVOICE MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════
    
    def generate_invoice(
        self,
        tenant_id: str,
        period_start: datetime,
        period_end: datetime,
        due_days: Optional[int] = None
    ) -> Invoice:
        """
        Generate invoice for billing period.
        
        Args:
            tenant_id: Tenant ID
            period_start: Billing period start
            period_end: Billing period end
            due_days: Days until due (default: from settings)
        
        Returns:
            Generated invoice
        """
        with self._lock:
            invoice_id = f"inv_{uuid4().hex[:12]}"
            invoice_number = f"INV-{self._next_invoice_number:06d}"
            self._next_invoice_number += 1
            
            # Get usage aggregates
            aggregates = self.aggregate_usage(tenant_id, period_start, period_end)
            
            # Create invoice
            invoice = Invoice(
                invoice_id=invoice_id,
                invoice_number=invoice_number,
                tenant_id=tenant_id,
                status=InvoiceStatus.PENDING,
                billing_period_start=period_start,
                billing_period_end=period_end,
                issue_date=datetime.now(),
                due_date=datetime.now() + timedelta(days=due_days or self._default_payment_terms_days),
            )
            
            # Add line items for each metric
            for agg in aggregates:
                cost = self.calculate_cost(agg.metric_type, agg.total_units)
                
                if cost > 0:
                    line_item = InvoiceLineItem(
                        item_id=f"item_{uuid4().hex[:8]}",
                        description=f"{agg.metric_type.value.replace('_', ' ').title()} - {agg.total_units} units",
                        quantity=agg.total_units,
                        unit_price=cost / Decimal(agg.total_units) if agg.total_units > 0 else Decimal("0"),
                        amount=cost,
                        metric_type=agg.metric_type,
                    )
                    invoice.add_line_item(line_item)
            
            # Apply tax
            invoice.tax = invoice.subtotal * self._tax_rate
            invoice._recalculate_totals()
            
            # Store invoice
            self._invoices[invoice_id] = invoice
            self._total_invoices_generated += 1
            
            return invoice
    
    def get_invoice(self, invoice_id: str) -> Optional[Invoice]:
        """Get invoice by ID."""
        with self._lock:
            return self._invoices.get(invoice_id)
    
    def list_invoices(
        self,
        tenant_id: Optional[str] = None,
        status: Optional[InvoiceStatus] = None
    ) -> List[Invoice]:
        """
        List invoices.
        
        Args:
            tenant_id: Optional tenant ID filter
            status: Optional status filter
        
        Returns:
            List of invoices
        """
        with self._lock:
            invoices = list(self._invoices.values())
            
            if tenant_id:
                invoices = [i for i in invoices if i.tenant_id == tenant_id]
            
            if status:
                invoices = [i for i in invoices if i.status == status]
            
            return invoices
    
    def update_invoice_status(
        self,
        invoice_id: str,
        status: InvoiceStatus
    ) -> bool:
        """Update invoice status."""
        with self._lock:
            invoice = self.get_invoice(invoice_id)
            if not invoice:
                return False
            
            invoice.status = status
            return True
    
    # ═══════════════════════════════════════════════════════════════════════
    # PAYMENT MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════
    
    def record_payment(
        self,
        invoice_id: str,
        amount: Decimal,
        payment_method: Optional[str] = None,
        transaction_id: Optional[str] = None,
        notes: Optional[str] = None
    ) -> Payment:
        """
        Record payment for invoice.
        
        Args:
            invoice_id: Invoice ID
            amount: Payment amount
            payment_method: Payment method
            transaction_id: External transaction ID
            notes: Optional notes
        
        Returns:
            Payment record
        
        Raises:
            ValueError: If invoice not found
        """
        with self._lock:
            invoice = self.get_invoice(invoice_id)
            if not invoice:
                raise ValueError(f"Invoice {invoice_id} not found")
            
            payment = Payment(
                payment_id=f"pay_{uuid4().hex[:12]}",
                invoice_id=invoice_id,
                tenant_id=invoice.tenant_id,
                amount=amount,
                currency=invoice.currency,
                status=PaymentStatus.COMPLETED,
                payment_method=payment_method,
                transaction_id=transaction_id,
                notes=notes,
                processed_date=datetime.now(),
            )
            
            self._payments[payment.payment_id] = payment
            
            # Update invoice
            invoice.amount_paid += amount
            if invoice.amount_paid >= invoice.total:
                invoice.status = InvoiceStatus.PAID
                invoice.paid_date = datetime.now()
            
            self._total_payments_processed += 1
            self._total_revenue += amount
            
            return payment
    
    def get_payment(self, payment_id: str) -> Optional[Payment]:
        """Get payment by ID."""
        with self._lock:
            return self._payments.get(payment_id)
    
    def list_payments(
        self,
        invoice_id: Optional[str] = None,
        tenant_id: Optional[str] = None
    ) -> List[Payment]:
        """
        List payments.
        
        Args:
            invoice_id: Optional invoice ID filter
            tenant_id: Optional tenant ID filter
        
        Returns:
            List of payments
        """
        with self._lock:
            payments = list(self._payments.values())
            
            if invoice_id:
                payments = [p for p in payments if p.invoice_id == invoice_id]
            
            if tenant_id:
                payments = [p for p in payments if p.tenant_id == tenant_id]
            
            return payments
    
    # ═══════════════════════════════════════════════════════════════════════
    # ANALYTICS
    # ═══════════════════════════════════════════════════════════════════════
    
    def get_tenant_summary(self, tenant_id: str) -> Dict[str, Any]:
        """
        Get billing summary for tenant.
        
        Args:
            tenant_id: Tenant ID
        
        Returns:
            Billing summary
        """
        with self._lock:
            invoices = self.list_invoices(tenant_id=tenant_id)
            payments = self.list_payments(tenant_id=tenant_id)
            
            total_billed = sum(inv.total for inv in invoices)
            total_paid = sum(pay.amount for pay in payments)
            outstanding = sum(inv.amount_due() for inv in invoices if not inv.is_paid())
            overdue = sum(inv.amount_due() for inv in invoices if inv.is_overdue())
            
            return {
                "tenant_id": tenant_id,
                "total_invoices": len(invoices),
                "total_payments": len(payments),
                "total_billed": str(total_billed),
                "total_paid": str(total_paid),
                "outstanding_balance": str(outstanding),
                "overdue_amount": str(overdue),
            }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get global billing statistics."""
        with self._lock:
            total_outstanding = sum(
                inv.amount_due() for inv in self._invoices.values() if not inv.is_paid()
            )
            total_overdue = sum(
                inv.amount_due() for inv in self._invoices.values() if inv.is_overdue()
            )
            
            return {
                "total_usage_records": self._total_usage_records,
                "total_invoices_generated": self._total_invoices_generated,
                "total_payments_processed": self._total_payments_processed,
                "total_revenue": str(self._total_revenue),
                "total_outstanding": str(total_outstanding),
                "total_overdue": str(total_overdue),
                "active_invoices": len([i for i in self._invoices.values() if i.status == InvoiceStatus.PENDING]),
                "paid_invoices": len([i for i in self._invoices.values() if i.status == InvoiceStatus.PAID]),
            }


# ═══════════════════════════════════════════════════════════════════════════
# EXPORTS
# ═══════════════════════════════════════════════════════════════════════════

__all__ = [
    # Enums
    "BillingCycle",
    "InvoiceStatus",
    "PaymentStatus",
    "UsageMetricType",
    
    # Pricing
    "PricingTier",
    "PricingPlan",
    
    # Usage
    "UsageRecord",
    "UsageAggregate",
    
    # Invoicing
    "InvoiceLineItem",
    "Invoice",
    
    # Payments
    "Payment",
    
    # Manager
    "BillingManager",
]
