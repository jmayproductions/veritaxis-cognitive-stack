"""
Tests for Billing Integration
==============================
"""

import pytest
from datetime import datetime, timedelta
from decimal import Decimal
from mayskull.core.enterprise.billing import (
    BillingManager,
    BillingCycle,
    InvoiceStatus,
    PaymentStatus,
    UsageMetricType,
    PricingTier,
    PricingPlan,
    UsageRecord,
    UsageAggregate,
    InvoiceLineItem,
    Invoice,
    Payment,
)


# ═══════════════════════════════════════════════════════════════════════════
# PRICING TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestPricing:
    """Test pricing plans and calculations."""
    
    def test_flat_rate_pricing(self):
        """Test flat rate pricing plan."""
        plan = PricingPlan(
            plan_id="flat_rate",
            metric_type=UsageMetricType.API_REQUESTS,
            base_fee=Decimal("10.00"),
            tiers=[
                PricingTier("flat", "Flat Rate", Decimal("0.01"), 0)
            ]
        )
        
        cost = plan.calculate_cost(1000)
        assert cost == Decimal("20.00")  # 10 base + (1000 * 0.01)
    
    def test_tiered_pricing(self):
        """Test tiered pricing plan."""
        plan = PricingPlan(
            plan_id="tiered",
            metric_type=UsageMetricType.API_REQUESTS,
            base_fee=Decimal("5.00"),
            tiers=[
                PricingTier("tier1", "First 1000", Decimal("0.01"), 0, 1000),
                PricingTier("tier2", "Next 4000", Decimal("0.005"), 1001, 5000),
                PricingTier("tier3", "Over 5000", Decimal("0.002"), 5001),
            ]
        )
        
        # Test within first tier
        cost = plan.calculate_cost(500)
        assert cost == Decimal("10.00")  # 5 base + (500 * 0.01)
        
        # Test across tiers
        cost = plan.calculate_cost(3000)
        # 5 base + (1000 * 0.01) + (2000 * 0.005) = 5 + 10 + 10 = 25
        assert cost == Decimal("25.00")
    
    def test_pricing_tier_applies_to(self):
        """Test pricing tier applicability."""
        tier = PricingTier("tier1", "First 1000", Decimal("0.01"), 0, 1000)
        
        assert tier.applies_to(500) is True
        assert tier.applies_to(1000) is True
        assert tier.applies_to(1001) is False


# ═══════════════════════════════════════════════════════════════════════════
# USAGE METERING TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestUsageMetering:
    """Test usage metering."""
    
    def test_record_usage(self):
        """Test recording usage."""
        billing = BillingManager()
        
        record = billing.record_usage(
            tenant_id="tenant_123",
            metric_type=UsageMetricType.API_REQUESTS,
            units=100
        )
        
        assert record.tenant_id == "tenant_123"
        assert record.metric_type == UsageMetricType.API_REQUESTS
        assert record.units == 100
    
    def test_get_usage(self):
        """Test getting usage records."""
        billing = BillingManager()
        
        # Record usage
        for i in range(5):
            billing.record_usage(
                tenant_id="tenant_123",
                metric_type=UsageMetricType.API_REQUESTS,
                units=100
            )
        
        records = billing.get_usage("tenant_123")
        assert len(records) == 5
    
    def test_get_usage_filtered_by_metric(self):
        """Test filtering usage by metric type."""
        billing = BillingManager()
        
        billing.record_usage("tenant_123", UsageMetricType.API_REQUESTS, 100)
        billing.record_usage("tenant_123", UsageMetricType.TOKENS_PROCESSED, 1000)
        billing.record_usage("tenant_123", UsageMetricType.API_REQUESTS, 200)
        
        api_records = billing.get_usage("tenant_123", metric_type=UsageMetricType.API_REQUESTS)
        assert len(api_records) == 2
        
        token_records = billing.get_usage("tenant_123", metric_type=UsageMetricType.TOKENS_PROCESSED)
        assert len(token_records) == 1
    
    def test_get_usage_filtered_by_date(self):
        """Test filtering usage by date range."""
        billing = BillingManager()
        
        # Record usage
        billing.record_usage("tenant_123", UsageMetricType.API_REQUESTS, 100)
        
        now = datetime.now()
        past = now - timedelta(days=7)
        future = now + timedelta(days=1)
        
        # Should find recent records
        records = billing.get_usage("tenant_123", start_date=past, end_date=future)
        assert len(records) == 1
        
        # Should not find future records
        records = billing.get_usage("tenant_123", start_date=future)
        assert len(records) == 0
    
    def test_aggregate_usage(self):
        """Test aggregating usage."""
        billing = BillingManager()
        
        start = datetime(2026, 1, 1)
        end = datetime(2026, 1, 31)
        
        # Record usage
        for _ in range(5):
            billing.record_usage("tenant_123", UsageMetricType.API_REQUESTS, 100)
        
        for _ in range(3):
            billing.record_usage("tenant_123", UsageMetricType.TOKENS_PROCESSED, 1000)
        
        aggregates = billing.aggregate_usage("tenant_123", start, end)
        
        # Should have 2 aggregates (one per metric type)
        assert len(aggregates) == 2
        
        # Find API requests aggregate
        api_agg = next(a for a in aggregates if a.metric_type == UsageMetricType.API_REQUESTS)
        assert api_agg.total_units == 500
        assert api_agg.record_count == 5
        
        # Find tokens aggregate
        token_agg = next(a for a in aggregates if a.metric_type == UsageMetricType.TOKENS_PROCESSED)
        assert token_agg.total_units == 3000
        assert token_agg.record_count == 3


# ═══════════════════════════════════════════════════════════════════════════
# INVOICE TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestInvoicing:
    """Test invoice generation and management."""
    
    def test_generate_invoice(self):
        """Test generating invoice."""
        billing = BillingManager()
        
        # Configure pricing
        plan = PricingPlan(
            plan_id="api_pricing",
            metric_type=UsageMetricType.API_REQUESTS,
            base_fee=Decimal("5.00"),
            tiers=[PricingTier("tier1", "Standard", Decimal("0.01"), 0)]
        )
        billing.add_pricing_plan(plan)
        
        # Record usage
        billing.record_usage("tenant_123", UsageMetricType.API_REQUESTS, 1000)
        
        # Generate invoice
        start = datetime(2026, 1, 1)
        end = datetime(2026, 1, 31)
        invoice = billing.generate_invoice("tenant_123", start, end)
        
        assert invoice.tenant_id == "tenant_123"
        assert invoice.status == InvoiceStatus.PENDING
        assert len(invoice.line_items) == 1
        assert invoice.subtotal == Decimal("15.00")  # 5 base + (1000 * 0.01)
    
    def test_generate_invoice_with_tax(self):
        """Test invoice generation with tax."""
        billing = BillingManager(tax_rate=Decimal("0.10"))  # 10% tax
        
        plan = PricingPlan(
            plan_id="api_pricing",
            metric_type=UsageMetricType.API_REQUESTS,
            tiers=[PricingTier("tier1", "Standard", Decimal("0.01"), 0)]
        )
        billing.add_pricing_plan(plan)
        
        billing.record_usage("tenant_123", UsageMetricType.API_REQUESTS, 1000)
        
        start = datetime(2026, 1, 1)
        end = datetime(2026, 1, 31)
        invoice = billing.generate_invoice("tenant_123", start, end)
        
        assert invoice.subtotal == Decimal("10.00")  # 1000 * 0.01
        assert invoice.tax == Decimal("1.00")  # 10% of 10.00
        assert invoice.total == Decimal("11.00")
    
    def test_invoice_numbering(self):
        """Test sequential invoice numbering."""
        billing = BillingManager()
        
        start = datetime(2026, 1, 1)
        end = datetime(2026, 1, 31)
        
        inv1 = billing.generate_invoice("tenant_1", start, end)
        inv2 = billing.generate_invoice("tenant_2", start, end)
        
        assert inv1.invoice_number == "INV-000001"
        assert inv2.invoice_number == "INV-000002"
    
    def test_get_invoice(self):
        """Test getting invoice by ID."""
        billing = BillingManager()
        
        start = datetime(2026, 1, 1)
        end = datetime(2026, 1, 31)
        invoice = billing.generate_invoice("tenant_123", start, end)
        
        retrieved = billing.get_invoice(invoice.invoice_id)
        assert retrieved is not None
        assert retrieved.invoice_id == invoice.invoice_id
    
    def test_list_invoices(self):
        """Test listing invoices."""
        billing = BillingManager()
        
        start = datetime(2026, 1, 1)
        end = datetime(2026, 1, 31)
        
        billing.generate_invoice("tenant_a", start, end)
        billing.generate_invoice("tenant_a", start, end)
        billing.generate_invoice("tenant_b", start, end)
        
        all_invoices = billing.list_invoices()
        assert len(all_invoices) == 3
        
        tenant_a_invoices = billing.list_invoices(tenant_id="tenant_a")
        assert len(tenant_a_invoices) == 2
    
    def test_invoice_is_paid(self):
        """Test invoice paid status."""
        invoice = Invoice(
            invoice_id="inv_1",
            invoice_number="INV-000001",
            tenant_id="tenant_123",
            total=Decimal("100.00")
        )
        
        assert invoice.is_paid() is False
        
        invoice.amount_paid = Decimal("100.00")
        assert invoice.is_paid() is True
    
    def test_invoice_is_overdue(self):
        """Test invoice overdue status."""
        invoice = Invoice(
            invoice_id="inv_1",
            invoice_number="INV-000001",
            tenant_id="tenant_123",
            total=Decimal("100.00"),
            due_date=datetime.now() + timedelta(days=1)
        )
        
        assert invoice.is_overdue() is False
        
        # Set due date to past
        invoice.due_date = datetime.now() - timedelta(days=1)
        assert invoice.is_overdue() is True
        
        # Paid invoices are not overdue
        invoice.amount_paid = Decimal("100.00")
        assert invoice.is_overdue() is False
    
    def test_invoice_amount_due(self):
        """Test calculating amount due."""
        invoice = Invoice(
            invoice_id="inv_1",
            invoice_number="INV-000001",
            tenant_id="tenant_123",
            total=Decimal("100.00")
        )
        
        assert invoice.amount_due() == Decimal("100.00")
        
        invoice.amount_paid = Decimal("30.00")
        assert invoice.amount_due() == Decimal("70.00")
        
        invoice.amount_paid = Decimal("100.00")
        assert invoice.amount_due() == Decimal("0")


# ═══════════════════════════════════════════════════════════════════════════
# PAYMENT TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestPayments:
    """Test payment processing."""
    
    def test_record_payment(self):
        """Test recording payment."""
        billing = BillingManager()
        
        # Generate invoice
        start = datetime(2026, 1, 1)
        end = datetime(2026, 1, 31)
        invoice = billing.generate_invoice("tenant_123", start, end)
        
        # Record payment
        payment = billing.record_payment(
            invoice_id=invoice.invoice_id,
            amount=Decimal("50.00"),
            payment_method="credit_card"
        )
        
        assert payment.invoice_id == invoice.invoice_id
        assert payment.amount == Decimal("50.00")
        assert payment.status == PaymentStatus.COMPLETED
    
    def test_payment_updates_invoice(self):
        """Test payment updates invoice status."""
        billing = BillingManager()
        
        plan = PricingPlan(
            plan_id="api_pricing",
            metric_type=UsageMetricType.API_REQUESTS,
            tiers=[PricingTier("tier1", "Standard", Decimal("0.01"), 0)]
        )
        billing.add_pricing_plan(plan)
        
        billing.record_usage("tenant_123", UsageMetricType.API_REQUESTS, 1000)
        
        start = datetime(2026, 1, 1)
        end = datetime(2026, 1, 31)
        invoice = billing.generate_invoice("tenant_123", start, end)
        
        # Partial payment
        billing.record_payment(invoice.invoice_id, Decimal("5.00"))
        
        updated_invoice = billing.get_invoice(invoice.invoice_id)
        assert updated_invoice.amount_paid == Decimal("5.00")
        assert updated_invoice.status == InvoiceStatus.PENDING
        
        # Full payment
        remaining = updated_invoice.amount_due()
        billing.record_payment(invoice.invoice_id, remaining)
        
        paid_invoice = billing.get_invoice(invoice.invoice_id)
        assert paid_invoice.status == InvoiceStatus.PAID
        assert paid_invoice.paid_date is not None
    
    def test_record_payment_invalid_invoice(self):
        """Test recording payment for non-existent invoice."""
        billing = BillingManager()
        
        with pytest.raises(ValueError, match="not found"):
            billing.record_payment("invalid_invoice", Decimal("50.00"))
    
    def test_get_payment(self):
        """Test getting payment by ID."""
        billing = BillingManager()
        
        start = datetime(2026, 1, 1)
        end = datetime(2026, 1, 31)
        invoice = billing.generate_invoice("tenant_123", start, end)
        
        payment = billing.record_payment(invoice.invoice_id, Decimal("10.00"))
        
        retrieved = billing.get_payment(payment.payment_id)
        assert retrieved is not None
        assert retrieved.payment_id == payment.payment_id
    
    def test_list_payments(self):
        """Test listing payments."""
        billing = BillingManager()
        
        start = datetime(2026, 1, 1)
        end = datetime(2026, 1, 31)
        
        inv1 = billing.generate_invoice("tenant_a", start, end)
        inv2 = billing.generate_invoice("tenant_b", start, end)
        
        billing.record_payment(inv1.invoice_id, Decimal("10.00"))
        billing.record_payment(inv1.invoice_id, Decimal("5.00"))
        billing.record_payment(inv2.invoice_id, Decimal("20.00"))
        
        all_payments = billing.list_payments()
        assert len(all_payments) == 3
        
        inv1_payments = billing.list_payments(invoice_id=inv1.invoice_id)
        assert len(inv1_payments) == 2
        
        tenant_a_payments = billing.list_payments(tenant_id="tenant_a")
        assert len(tenant_a_payments) == 2


# ═══════════════════════════════════════════════════════════════════════════
# ANALYTICS TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestAnalytics:
    """Test billing analytics."""
    
    def test_tenant_summary(self):
        """Test getting tenant billing summary."""
        billing = BillingManager()
        
        plan = PricingPlan(
            plan_id="api_pricing",
            metric_type=UsageMetricType.API_REQUESTS,
            tiers=[PricingTier("tier1", "Standard", Decimal("0.01"), 0)]
        )
        billing.add_pricing_plan(plan)
        
        # Record usage and generate invoices
        billing.record_usage("tenant_123", UsageMetricType.API_REQUESTS, 1000)
        
        start = datetime(2026, 1, 1)
        end = datetime(2026, 1, 31)
        invoice = billing.generate_invoice("tenant_123", start, end)
        
        # Record partial payment
        billing.record_payment(invoice.invoice_id, Decimal("5.00"))
        
        summary = billing.get_tenant_summary("tenant_123")
        
        assert summary["tenant_id"] == "tenant_123"
        assert summary["total_invoices"] == 1
        assert summary["total_payments"] == 1
        assert summary["total_billed"] == str(invoice.total)
        assert summary["total_paid"] == "5.00"
        assert Decimal(summary["outstanding_balance"]) > 0
    
    def test_global_statistics(self):
        """Test global billing statistics."""
        billing = BillingManager()
        
        plan = PricingPlan(
            plan_id="api_pricing",
            metric_type=UsageMetricType.API_REQUESTS,
            tiers=[PricingTier("tier1", "Standard", Decimal("0.01"), 0)]
        )
        billing.add_pricing_plan(plan)
        
        # Record usage
        billing.record_usage("tenant_1", UsageMetricType.API_REQUESTS, 1000)
        billing.record_usage("tenant_2", UsageMetricType.API_REQUESTS, 2000)
        
        # Generate invoices
        start = datetime(2026, 1, 1)
        end = datetime(2026, 1, 31)
        inv1 = billing.generate_invoice("tenant_1", start, end)
        inv2 = billing.generate_invoice("tenant_2", start, end)
        
        # Record payments
        billing.record_payment(inv1.invoice_id, inv1.total)
        
        stats = billing.get_statistics()
        
        assert stats["total_usage_records"] == 2
        assert stats["total_invoices_generated"] == 2
        assert stats["total_payments_processed"] == 1
        assert stats["paid_invoices"] == 1
        assert stats["active_invoices"] == 1


# ═══════════════════════════════════════════════════════════════════════════
# INTEGRATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestIntegrationScenarios:
    """Test complete billing workflows."""
    
    def test_complete_billing_cycle(self):
        """Test complete billing cycle."""
        billing = BillingManager(tax_rate=Decimal("0.10"))
        
        # 1. Configure pricing
        api_plan = PricingPlan(
            plan_id="api_pricing",
            metric_type=UsageMetricType.API_REQUESTS,
            base_fee=Decimal("10.00"),
            tiers=[
                PricingTier("tier1", "First 1000", Decimal("0.01"), 0, 1000),
                PricingTier("tier2", "Over 1000", Decimal("0.005"), 1001),
            ]
        )
        billing.add_pricing_plan(api_plan)
        
        token_plan = PricingPlan(
            plan_id="token_pricing",
            metric_type=UsageMetricType.TOKENS_PROCESSED,
            tiers=[PricingTier("tier1", "Standard", Decimal("0.001"), 0)]
        )
        billing.add_pricing_plan(token_plan)
        
        # 2. Record usage during billing period
        tenant_id = "tenant_123"
        billing.record_usage(tenant_id, UsageMetricType.API_REQUESTS, 500)
        billing.record_usage(tenant_id, UsageMetricType.API_REQUESTS, 800)
        billing.record_usage(tenant_id, UsageMetricType.TOKENS_PROCESSED, 50000)
        
        # 3. Generate invoice
        start = datetime(2026, 1, 1)
        end = datetime(2026, 1, 31)
        invoice = billing.generate_invoice(tenant_id, start, end)
        
        # Verify invoice
        assert len(invoice.line_items) == 2  # API + Tokens
        assert invoice.status == InvoiceStatus.PENDING
        
        # API cost: 10 base + (1000 * 0.01) + (300 * 0.005) = 10 + 10 + 1.5 = 21.5
        # Token cost: 50000 * 0.001 = 50
        # Subtotal: 71.5
        # Tax (10%): 7.15
        # Total: 78.65
        assert invoice.subtotal == Decimal("71.50")
        assert invoice.total == Decimal("78.65")
        
        # 4. Record payment
        payment = billing.record_payment(
            invoice_id=invoice.invoice_id,
            amount=invoice.total,
            payment_method="credit_card",
            transaction_id="txn_abc123"
        )
        
        # 5. Verify invoice is paid
        updated_invoice = billing.get_invoice(invoice.invoice_id)
        assert updated_invoice.is_paid() is True
        assert updated_invoice.status == InvoiceStatus.PAID
        
        # 6. Check tenant summary
        summary = billing.get_tenant_summary(tenant_id)
        assert summary["total_invoices"] == 1
        assert summary["total_payments"] == 1
        assert Decimal(summary["outstanding_balance"]) == Decimal("0")
    
    def test_multi_tenant_billing(self):
        """Test billing for multiple tenants."""
        billing = BillingManager()
        
        plan = PricingPlan(
            plan_id="api_pricing",
            metric_type=UsageMetricType.API_REQUESTS,
            tiers=[PricingTier("tier1", "Standard", Decimal("0.01"), 0)]
        )
        billing.add_pricing_plan(plan)
        
        # Record usage for multiple tenants
        tenants = ["tenant_a", "tenant_b", "tenant_c"]
        for tenant_id in tenants:
            for _ in range(5):
                billing.record_usage(tenant_id, UsageMetricType.API_REQUESTS, 100)
        
        # Generate invoices for all tenants
        start = datetime(2026, 1, 1)
        end = datetime(2026, 1, 31)
        
        invoices = []
        for tenant_id in tenants:
            invoice = billing.generate_invoice(tenant_id, start, end)
            invoices.append(invoice)
        
        # Verify isolation
        for invoice in invoices:
            assert invoice.tenant_id in tenants
            assert invoice.subtotal == Decimal("5.00")  # 500 * 0.01
        
        # Verify tenant-specific summaries
        for tenant_id in tenants:
            summary = billing.get_tenant_summary(tenant_id)
            assert summary["total_invoices"] == 1
            assert summary["total_payments"] == 0
    
    def test_partial_payment_workflow(self):
        """Test workflow with partial payments."""
        billing = BillingManager()
        
        plan = PricingPlan(
            plan_id="api_pricing",
            metric_type=UsageMetricType.API_REQUESTS,
            tiers=[PricingTier("tier1", "Standard", Decimal("0.01"), 0)]
        )
        billing.add_pricing_plan(plan)
        
        # Generate invoice for $100
        billing.record_usage("tenant_123", UsageMetricType.API_REQUESTS, 10000)
        
        start = datetime(2026, 1, 1)
        end = datetime(2026, 1, 31)
        invoice = billing.generate_invoice("tenant_123", start, end)
        
        assert invoice.total == Decimal("100.00")
        
        # Make first partial payment
        billing.record_payment(invoice.invoice_id, Decimal("30.00"))
        invoice = billing.get_invoice(invoice.invoice_id)
        assert invoice.amount_paid == Decimal("30.00")
        assert invoice.amount_due() == Decimal("70.00")
        assert invoice.status == InvoiceStatus.PENDING
        
        # Make second partial payment
        billing.record_payment(invoice.invoice_id, Decimal("40.00"))
        invoice = billing.get_invoice(invoice.invoice_id)
        assert invoice.amount_paid == Decimal("70.00")
        assert invoice.amount_due() == Decimal("30.00")
        assert invoice.status == InvoiceStatus.PENDING
        
        # Make final payment
        billing.record_payment(invoice.invoice_id, Decimal("30.00"))
        invoice = billing.get_invoice(invoice.invoice_id)
        assert invoice.amount_paid == Decimal("100.00")
        assert invoice.amount_due() == Decimal("0")
        assert invoice.status == InvoiceStatus.PAID
