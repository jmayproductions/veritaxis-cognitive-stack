"""
Financial Flow Tracer

Based on techniques from "The Medici Conspiracy" investigation.

Analyzes financial flows to detect:
- Shell company layering
- Beneficial ownership concealment
- Offshore account networks
- Round-tripping (circular money flows)
- Invoice fraud (under/over-valuation)
- Cash transaction patterns
- Tax haven exploitation
- Wire transfer chains

Applications:
- Money laundering detection
- Art-based value transfer
- Tax evasion investigation
- Sanctions evasion tracking
- Corruption proceeds tracing
- Asset recovery operations
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Set, Tuple
from enum import Enum
from decimal import Decimal


class EntityType(Enum):
    """Types of financial entities"""
    INDIVIDUAL = "individual"
    COMPANY = "company"
    SHELL_COMPANY = "shell_company"
    TRUST = "trust"
    FOUNDATION = "foundation"
    BANK = "bank"
    PAYMENT_PROCESSOR = "payment_processor"
    UNKNOWN = "unknown"


class JurisdictionRisk(Enum):
    """Jurisdiction risk levels"""
    LOW_RISK = "low_risk"
    MODERATE_RISK = "moderate_risk"
    HIGH_RISK = "high_risk"
    TAX_HAVEN = "tax_haven"
    SECRECY_JURISDICTION = "secrecy_jurisdiction"


class TransactionType(Enum):
    """Types of financial transactions"""
    WIRE_TRANSFER = "wire_transfer"
    CASH = "cash"
    CHECK = "check"
    CRYPTOCURRENCY = "cryptocurrency"
    ASSET_TRANSFER = "asset_transfer"
    LOAN = "loan"
    INVESTMENT = "investment"
    PAYMENT = "payment"
    UNKNOWN = "unknown"


class LaunderingIndicator(Enum):
    """Money laundering indicators"""
    SHELL_COMPANY_LAYER = "shell_company_layering"
    ROUND_TRIPPING = "round_tripping"
    STRUCTURING = "structuring"  # Breaking up large amounts
    RAPID_MOVEMENT = "rapid_movement"
    TAX_HAVEN_ROUTING = "tax_haven_routing"
    NOMINEE_DIRECTOR = "nominee_director"
    BEARER_SHARES = "bearer_shares"
    INVOICE_FRAUD = "invoice_fraud"
    CASH_INTENSIVE = "cash_intensive"
    TRADE_BASED = "trade_based_laundering"
    BENEFICIAL_OWNER_HIDDEN = "beneficial_owner_hidden"


@dataclass
class FinancialEntity:
    """Entity in financial network"""
    entity_id: str
    name: str
    entity_type: EntityType
    
    # Location
    jurisdiction: str
    jurisdiction_risk: JurisdictionRisk = JurisdictionRisk.LOW_RISK
    
    # Ownership
    beneficial_owners: List[str] = field(default_factory=list)
    nominee_directors: List[str] = field(default_factory=list)
    parent_companies: List[str] = field(default_factory=list)
    
    # Shell company indicators
    is_shell: bool = False
    shell_indicators: List[str] = field(default_factory=list)
    
    # Banking
    bank_accounts: List[str] = field(default_factory=list)
    
    # Registration
    incorporation_date: Optional[datetime] = None
    registration_id: Optional[str] = None
    
    # Activity
    total_inflows: Decimal = Decimal('0')
    total_outflows: Decimal = Decimal('0')
    transaction_count: int = 0
    
    # Metadata
    first_observed: Optional[datetime] = None
    last_observed: Optional[datetime] = None
    
    def __post_init__(self):
        if isinstance(self.incorporation_date, str):
            self.incorporation_date = datetime.fromisoformat(self.incorporation_date)


@dataclass
class FinancialTransaction:
    """Individual financial transaction"""
    transaction_id: str
    timestamp: datetime
    
    # Parties
    source_entity_id: str
    target_entity_id: str
    
    # Amount
    amount: Decimal
    currency: str = "USD"
    
    # Transaction details
    transaction_type: TransactionType = TransactionType.UNKNOWN
    description: str = ""
    
    # Routing
    intermediary_entities: List[str] = field(default_factory=list)
    intermediary_banks: List[str] = field(default_factory=list)
    
    # Invoice details (if applicable)
    invoice_id: Optional[str] = None
    declared_purpose: Optional[str] = None
    item_description: Optional[str] = None
    market_value_estimate: Optional[Decimal] = None  # For fraud detection
    
    # Evidence
    evidence_strength: float = 0.5  # 0-1
    evidence_sources: List[str] = field(default_factory=list)
    
    # Flags
    suspicious_indicators: List[LaunderingIndicator] = field(default_factory=list)
    
    def __post_init__(self):
        if isinstance(self.timestamp, str):
            self.timestamp = datetime.fromisoformat(self.timestamp)
        if isinstance(self.amount, (int, float)):
            self.amount = Decimal(str(self.amount))
        if isinstance(self.market_value_estimate, (int, float)):
            self.market_value_estimate = Decimal(str(self.market_value_estimate))


@dataclass
class MoneyFlow:
    """Traced path of money through network"""
    flow_id: str
    origin_entity_id: str
    destination_entity_id: str
    
    # Path
    transaction_chain: List[str] = field(default_factory=list)  # Transaction IDs
    entity_chain: List[str] = field(default_factory=list)  # Entity IDs in order
    
    # Amounts
    origin_amount: Decimal = Decimal('0')
    destination_amount: Decimal = Decimal('0')
    total_fees: Decimal = Decimal('0')
    
    # Timing
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    duration_days: float = 0.0
    
    # Analysis
    layering_depth: int = 0  # Number of intermediaries
    jurisdictions_crossed: Set[str] = field(default_factory=set)
    tax_havens_used: int = 0
    
    # Risk assessment
    laundering_risk_score: float = 0.0  # 0-1
    indicators: List[LaunderingIndicator] = field(default_factory=list)


@dataclass
class FinancialFlowAnalysis:
    """Complete financial flow analysis results"""
    analysis_id: str
    analysis_date: datetime
    
    # Network composition
    total_entities: int = 0
    total_transactions: int = 0
    total_volume: Decimal = Decimal('0')
    currency: str = "USD"
    
    # Entity analysis
    shell_companies: List[str] = field(default_factory=list)
    tax_haven_entities: List[str] = field(default_factory=list)
    beneficial_owners_identified: int = 0
    beneficial_owners_hidden: int = 0
    
    # Transaction patterns
    round_trip_flows: List[MoneyFlow] = field(default_factory=list)
    rapid_movement_transactions: List[str] = field(default_factory=list)
    structuring_patterns: List[Dict[str, Any]] = field(default_factory=list)
    
    # Invoice fraud
    undervalued_invoices: List[Tuple[str, Decimal, Decimal]] = field(default_factory=list)  # (txn_id, declared, market)
    overvalued_invoices: List[Tuple[str, Decimal, Decimal]] = field(default_factory=list)
    
    # Jurisdiction analysis
    jurisdictions: Set[str] = field(default_factory=set)
    high_risk_jurisdictions: Set[str] = field(default_factory=set)
    cross_border_transactions: int = 0
    
    # Money flows
    traced_flows: List[MoneyFlow] = field(default_factory=list)
    
    # Risk assessment
    overall_laundering_risk: float = 0.0  # 0-1
    indicators_detected: List[Tuple[LaunderingIndicator, str]] = field(default_factory=list)
    
    # Recommendations
    recommendations: List[str] = field(default_factory=list)
    priority_entities: List[str] = field(default_factory=list)
    subpoena_targets: List[str] = field(default_factory=list)
    
    # Detailed findings
    findings: Dict[str, Any] = field(default_factory=dict)


class FinancialFlowTracer:
    """
    Financial Flow Tracer
    
    Implements financial forensics from Medici investigation:
    - Shell company layer detection (Geneva companies)
    - Beneficial ownership tracing (nominee directors)
    - Invoice fraud detection (under/over-valuation)
    - Tax haven routing analysis (Switzerland, Luxembourg)
    - Round-tripping detection (money returning to origin)
    - Cash transaction pattern analysis
    - Wire transfer chain reconstruction
    """
    
    # Known tax havens and secrecy jurisdictions
    TAX_HAVENS = {
        "cayman islands", "british virgin islands", "bermuda", "bahamas",
        "panama", "luxembourg", "liechtenstein", "monaco", "andorra",
        "switzerland", "singapore", "hong kong", "dubai", "seychelles",
        "mauritius", "malta", "cyprus", "jersey", "guernsey", "delaware"
    }
    
    # Shell company indicators
    SHELL_INDICATORS = [
        "nominee director",
        "bearer shares",
        "no employees",
        "no physical office",
        "registered agent address",
        "offshore incorporation",
        "minimal capitalization",
        "dormant company"
    ]
    
    # Structuring threshold (simplified - actual varies by jurisdiction)
    STRUCTURING_THRESHOLD = Decimal('10000')  # $10,000 USD
    
    def __init__(self):
        self.entities: Dict[str, FinancialEntity] = {}
        self.transactions: Dict[str, FinancialTransaction] = {}
        self.analysis_count = 0
    
    def add_entity(self, entity: FinancialEntity) -> None:
        """Add financial entity"""
        # Classify jurisdiction risk
        if entity.jurisdiction.lower() in self.TAX_HAVENS:
            entity.jurisdiction_risk = JurisdictionRisk.TAX_HAVEN
        
        # Check shell company indicators
        for indicator in self.SHELL_INDICATORS:
            if any(indicator.lower() in str(attr).lower() for attr in entity.shell_indicators):
                entity.is_shell = True
                break
        
        self.entities[entity.entity_id] = entity
    
    def add_transaction(self, transaction: FinancialTransaction) -> None:
        """Add financial transaction"""
        self.transactions[transaction.transaction_id] = transaction
        
        # Update entity statistics
        if transaction.source_entity_id in self.entities:
            self.entities[transaction.source_entity_id].total_outflows += transaction.amount
            self.entities[transaction.source_entity_id].transaction_count += 1
        
        if transaction.target_entity_id in self.entities:
            self.entities[transaction.target_entity_id].total_inflows += transaction.amount
            self.entities[transaction.target_entity_id].transaction_count += 1
    
    def analyze_flows(self, analysis_id: str = "flow_analysis_001") -> FinancialFlowAnalysis:
        """
        Perform comprehensive financial flow analysis.
        
        Returns:
            FinancialFlowAnalysis with laundering indicators and recommendations
        """
        self.analysis_count += 1
        
        # Initialize analysis
        analysis = FinancialFlowAnalysis(
            analysis_id=analysis_id,
            analysis_date=datetime.now(),
            total_entities=len(self.entities),
            total_transactions=len(self.transactions)
        )
        
        # Calculate total volume
        analysis.total_volume = sum(txn.amount for txn in self.transactions.values())
        
        # Identify shell companies
        self._identify_shell_companies(analysis)
        
        # Detect beneficial ownership concealment
        self._detect_beneficial_ownership_issues(analysis)
        
        # Analyze jurisdictions
        self._analyze_jurisdictions(analysis)
        
        # Detect round-tripping
        self._detect_round_tripping(analysis)
        
        # Detect structuring
        self._detect_structuring(analysis)
        
        # Detect rapid movement
        self._detect_rapid_movement(analysis)
        
        # Detect invoice fraud
        self._detect_invoice_fraud(analysis)
        
        # Trace money flows
        self._trace_money_flows(analysis)
        
        # Calculate overall risk
        analysis.overall_laundering_risk = self._calculate_laundering_risk(analysis)
        
        # Generate recommendations
        self._generate_recommendations(analysis)
        
        return analysis
    
    def _identify_shell_companies(self, analysis: FinancialFlowAnalysis) -> None:
        """Identify shell companies in network"""
        for entity_id, entity in self.entities.items():
            if entity.is_shell:
                analysis.shell_companies.append(entity_id)
                analysis.indicators_detected.append((
                    LaunderingIndicator.SHELL_COMPANY_LAYER,
                    f"{entity.name}: {', '.join(entity.shell_indicators)}"
                ))
            
            # Check for nominee directors
            if entity.nominee_directors:
                analysis.indicators_detected.append((
                    LaunderingIndicator.NOMINEE_DIRECTOR,
                    f"{entity.name}: {len(entity.nominee_directors)} nominee directors hide beneficial owner"
                ))
            
            # Tax haven entities
            if entity.jurisdiction_risk == JurisdictionRisk.TAX_HAVEN:
                analysis.tax_haven_entities.append(entity_id)
    
    def _detect_beneficial_ownership_issues(self, analysis: FinancialFlowAnalysis) -> None:
        """Detect beneficial ownership concealment"""
        for entity in self.entities.values():
            if entity.beneficial_owners:
                analysis.beneficial_owners_identified += 1
            else:
                if entity.entity_type in [EntityType.COMPANY, EntityType.SHELL_COMPANY]:
                    analysis.beneficial_owners_hidden += 1
                    analysis.indicators_detected.append((
                        LaunderingIndicator.BENEFICIAL_OWNER_HIDDEN,
                        f"{entity.name}: No beneficial owner identified"
                    ))
    
    def _analyze_jurisdictions(self, analysis: FinancialFlowAnalysis) -> None:
        """Analyze jurisdiction distribution"""
        for entity in self.entities.values():
            analysis.jurisdictions.add(entity.jurisdiction)
            if entity.jurisdiction_risk in [JurisdictionRisk.TAX_HAVEN, JurisdictionRisk.SECRECY_JURISDICTION]:
                analysis.high_risk_jurisdictions.add(entity.jurisdiction)
        
        # Count cross-border transactions
        for txn in self.transactions.values():
            source = self.entities.get(txn.source_entity_id)
            target = self.entities.get(txn.target_entity_id)
            
            if source and target and source.jurisdiction != target.jurisdiction:
                analysis.cross_border_transactions += 1
                
                # Check if routing through tax haven
                if target.jurisdiction_risk == JurisdictionRisk.TAX_HAVEN:
                    analysis.indicators_detected.append((
                        LaunderingIndicator.TAX_HAVEN_ROUTING,
                        f"Transaction {txn.transaction_id}: {source.jurisdiction} -> {target.jurisdiction} (tax haven)"
                    ))
    
    def _detect_round_tripping(self, analysis: FinancialFlowAnalysis) -> None:
        """Detect round-trip money flows (returns to origin)"""
        # Build transaction graph
        flows = defaultdict(list)
        for txn in self.transactions.values():
            flows[txn.source_entity_id].append((txn.target_entity_id, txn.transaction_id, txn.amount))
        
        # DFS to find cycles
        def find_cycles(start, path, visited_txns):
            if len(path) > 1 and start == path[0]:
                # Found cycle
                flow = MoneyFlow(
                    flow_id=f"round_trip_{len(analysis.round_trip_flows)}",
                    origin_entity_id=path[0],
                    destination_entity_id=path[0],
                    transaction_chain=list(visited_txns),
                    entity_chain=list(path),
                    layering_depth=len(path) - 1
                )
                analysis.round_trip_flows.append(flow)
                analysis.indicators_detected.append((
                    LaunderingIndicator.ROUND_TRIPPING,
                    f"Money returns to {self.entities[start].name} through {len(path)-1} intermediaries"
                ))
                return
            
            if len(path) > 5:  # Limit depth to avoid infinite loops
                return
            
            for next_entity, txn_id, amount in flows.get(start, []):
                if txn_id not in visited_txns:
                    find_cycles(next_entity, path + [next_entity], visited_txns | {txn_id})
        
        # Check for cycles from each entity
        for entity_id in self.entities.keys():
            find_cycles(entity_id, [entity_id], set())
    
    def _detect_structuring(self, analysis: FinancialFlowAnalysis) -> None:
        """Detect structuring (breaking large amounts into smaller transactions)"""
        # Group transactions by source-target pair and time window
        from collections import defaultdict
        
        pairs = defaultdict(list)
        for txn in self.transactions.values():
            pair_key = (txn.source_entity_id, txn.target_entity_id)
            pairs[pair_key].append(txn)
        
        # Check each pair for structuring
        for (source_id, target_id), txns in pairs.items():
            # Sort by time
            sorted_txns = sorted(txns, key=lambda t: t.timestamp)
            
            # Look for multiple transactions just under threshold in short time
            window_days = 7
            for i, txn in enumerate(sorted_txns):
                # Count transactions in window
                window_txns = []
                window_total = Decimal('0')
                
                for other_txn in sorted_txns[i:]:
                    if (other_txn.timestamp - txn.timestamp).days <= window_days:
                        if other_txn.amount < self.STRUCTURING_THRESHOLD:
                            window_txns.append(other_txn.transaction_id)
                            window_total += other_txn.amount
                    else:
                        break
                
                # If multiple small transactions that sum to large amount
                if len(window_txns) >= 3 and window_total > self.STRUCTURING_THRESHOLD * 2:
                    analysis.structuring_patterns.append({
                        "source": source_id,
                        "target": target_id,
                        "transactions": window_txns,
                        "count": len(window_txns),
                        "total": float(window_total),
                        "window_days": window_days
                    })
                    analysis.indicators_detected.append((
                        LaunderingIndicator.STRUCTURING,
                        f"{len(window_txns)} transactions totaling ${window_total:,.2f} "
                        f"in {window_days} days from {self.entities[source_id].name}"
                    ))
                    break  # Don't double-count
    
    def _detect_rapid_movement(self, analysis: FinancialFlowAnalysis) -> None:
        """Detect rapid money movement (layering indicator)"""
        # Track money that moves through entities very quickly
        entity_timings = defaultdict(list)
        
        for txn in self.transactions.values():
            entity_timings[txn.target_entity_id].append((txn.timestamp, txn.amount, txn.transaction_id))
        
        # Check if money arrives and leaves quickly
        for entity_id, timings in entity_timings.items():
            sorted_timings = sorted(timings, key=lambda x: x[0])
            
            for i in range(len(sorted_timings)):
                arrival_time, amount, arrival_txn = sorted_timings[i]
                
                # Look for outgoing transaction shortly after
                for txn in self.transactions.values():
                    if txn.source_entity_id == entity_id:
                        if (txn.timestamp - arrival_time).total_seconds() < 86400:  # Within 24 hours
                            if abs(txn.amount - amount) / amount < 0.1:  # Similar amount
                                analysis.rapid_movement_transactions.append(arrival_txn)
                                analysis.indicators_detected.append((
                                    LaunderingIndicator.RAPID_MOVEMENT,
                                    f"${amount:,.2f} moved through {self.entities[entity_id].name} "
                                    f"in {(txn.timestamp - arrival_time).total_seconds() / 3600:.1f} hours"
                                ))
    
    def _detect_invoice_fraud(self, analysis: FinancialFlowAnalysis) -> None:
        """Detect invoice fraud (under/over-valuation)"""
        for txn in self.transactions.values():
            if txn.market_value_estimate and txn.amount:
                # Check for significant deviation
                deviation_pct = abs((txn.amount - txn.market_value_estimate) / txn.market_value_estimate) * 100
                
                # Undervaluation (customs fraud)
                if txn.amount < txn.market_value_estimate * Decimal('0.5') and deviation_pct > 50:
                    analysis.undervalued_invoices.append((
                        txn.transaction_id,
                        txn.amount,
                        txn.market_value_estimate
                    ))
                    analysis.indicators_detected.append((
                        LaunderingIndicator.INVOICE_FRAUD,
                        f"Transaction {txn.transaction_id}: Declared ${txn.amount:,.2f} "
                        f"vs market value ${txn.market_value_estimate:,.2f} ({deviation_pct:.0f}% under)"
                    ))
                
                # Overvaluation (money laundering)
                elif txn.amount > txn.market_value_estimate * Decimal('2.0') and deviation_pct > 100:
                    analysis.overvalued_invoices.append((
                        txn.transaction_id,
                        txn.amount,
                        txn.market_value_estimate
                    ))
                    analysis.indicators_detected.append((
                        LaunderingIndicator.INVOICE_FRAUD,
                        f"Transaction {txn.transaction_id}: Declared ${txn.amount:,.2f} "
                        f"vs market value ${txn.market_value_estimate:,.2f} ({deviation_pct:.0f}% over)"
                    ))
    
    def _trace_money_flows(self, analysis: FinancialFlowAnalysis) -> None:
        """Trace money flows through network"""
        # Build simple flows (direct paths)
        for txn in self.transactions.values():
            flow = MoneyFlow(
                flow_id=f"flow_{txn.transaction_id}",
                origin_entity_id=txn.source_entity_id,
                destination_entity_id=txn.target_entity_id,
                transaction_chain=[txn.transaction_id],
                entity_chain=[txn.source_entity_id, txn.target_entity_id],
                origin_amount=txn.amount,
                destination_amount=txn.amount,
                start_time=txn.timestamp,
                end_time=txn.timestamp,
                layering_depth=0
            )
            
            # Add jurisdictions
            source = self.entities.get(txn.source_entity_id)
            target = self.entities.get(txn.target_entity_id)
            if source:
                flow.jurisdictions_crossed.add(source.jurisdiction)
                if source.jurisdiction_risk == JurisdictionRisk.TAX_HAVEN:
                    flow.tax_havens_used += 1
            if target:
                flow.jurisdictions_crossed.add(target.jurisdiction)
                if target.jurisdiction_risk == JurisdictionRisk.TAX_HAVEN:
                    flow.tax_havens_used += 1
            
            # Calculate risk score
            flow.laundering_risk_score = min(1.0, (
                len(flow.jurisdictions_crossed) * 0.1 +
                flow.tax_havens_used * 0.3 +
                len(txn.suspicious_indicators) * 0.2
            ))
            
            analysis.traced_flows.append(flow)
    
    def _calculate_laundering_risk(self, analysis: FinancialFlowAnalysis) -> float:
        """Calculate overall money laundering risk score"""
        score = 0.0
        
        # Shell company usage
        if analysis.shell_companies:
            score += min(0.30, len(analysis.shell_companies) * 0.10)
        
        # Tax haven routing
        if analysis.tax_haven_entities:
            score += min(0.25, len(analysis.tax_haven_entities) * 0.08)
        
        # Round-tripping
        if analysis.round_trip_flows:
            score += min(0.20, len(analysis.round_trip_flows) * 0.10)
        
        # Beneficial ownership concealment
        if analysis.beneficial_owners_hidden > 0:
            concealment_rate = analysis.beneficial_owners_hidden / max(1, analysis.total_entities)
            score += min(0.15, concealment_rate)
        
        # Invoice fraud
        if analysis.undervalued_invoices or analysis.overvalued_invoices:
            fraud_count = len(analysis.undervalued_invoices) + len(analysis.overvalued_invoices)
            score += min(0.20, fraud_count * 0.05)
        
        # Structuring
        if analysis.structuring_patterns:
            score += min(0.15, len(analysis.structuring_patterns) * 0.05)
        
        return min(1.0, score)
    
    def _generate_recommendations(self, analysis: FinancialFlowAnalysis) -> None:
        """Generate actionable recommendations"""
        # Subpoena targets
        if analysis.shell_companies:
            analysis.subpoena_targets.extend(analysis.shell_companies)
            analysis.recommendations.append(
                f"Subpoena beneficial ownership records for {len(analysis.shell_companies)} shell companies"
            )
        
        # Bank records
        if analysis.total_transactions > 0:
            analysis.recommendations.append(
                f"Subpoena bank records for {analysis.total_entities} entities, "
                f"{analysis.total_transactions} transactions totaling ${analysis.total_volume:,.2f}"
            )
        
        # Tax haven investigation
        if analysis.tax_haven_entities:
            analysis.recommendations.append(
                f"Coordinate with authorities in {len(analysis.high_risk_jurisdictions)} "
                f"tax haven jurisdictions: {', '.join(analysis.high_risk_jurisdictions)}"
            )
        
        # Invoice fraud
        if analysis.undervalued_invoices:
            analysis.recommendations.append(
                f"Investigate {len(analysis.undervalued_invoices)} undervalued invoices "
                f"for customs fraud (total declared vs market: significant deviation)"
            )
        
        if analysis.overvalued_invoices:
            analysis.recommendations.append(
                f"Investigate {len(analysis.overvalued_invoices)} overvalued invoices "
                f"for money laundering through trade-based schemes"
            )
        
        # Structuring
        if analysis.structuring_patterns:
            analysis.recommendations.append(
                f"File Suspicious Activity Reports (SARs) for {len(analysis.structuring_patterns)} "
                f"potential structuring patterns"
            )
        
        # Round-tripping
        if analysis.round_trip_flows:
            analysis.recommendations.append(
                f"Investigate {len(analysis.round_trip_flows)} round-trip money flows "
                f"for tax evasion or capital repatriation schemes"
            )
        
        # Priority entities (highest transaction volume)
        sorted_entities = sorted(
            self.entities.items(),
            key=lambda x: x[1].total_inflows + x[1].total_outflows,
            reverse=True
        )
        analysis.priority_entities = [e[0] for e in sorted_entities[:5]]
    
    def get_entity(self, entity_id: str) -> Optional[FinancialEntity]:
        """Get entity by ID"""
        return self.entities.get(entity_id)
    
    def get_transaction(self, transaction_id: str) -> Optional[FinancialTransaction]:
        """Get transaction by ID"""
        return self.transactions.get(transaction_id)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get tracer statistics"""
        return {
            "total_entities": len(self.entities),
            "total_transactions": len(self.transactions),
            "analyses_performed": self.analysis_count,
            "total_volume": float(sum(txn.amount for txn in self.transactions.values())),
            "shell_companies": sum(1 for e in self.entities.values() if e.is_shell),
            "tax_haven_entities": sum(1 for e in self.entities.values() 
                                     if e.jurisdiction_risk == JurisdictionRisk.TAX_HAVEN)
        }


# Test and demonstration
if __name__ == "__main__":
    from collections import defaultdict
    
    print("=" * 80)
    print("FINANCIAL FLOW TRACER - Test Case: Art Trafficking Money Laundering")
    print("Based on Medici Conspiracy Financial Patterns")
    print("=" * 80)
    
    tracer = FinancialFlowTracer()
    
    # Add entities
    # Looter (origin)
    tracer.add_entity(FinancialEntity(
        entity_id="looter_1",
        name="Giuseppe Romano",
        entity_type=EntityType.INDIVIDUAL,
        jurisdiction="Italy"
    ))
    
    # Medici shell companies
    tracer.add_entity(FinancialEntity(
        entity_id="shell_geneva",
        name="Editions Services SA",
        entity_type=EntityType.SHELL_COMPANY,
        jurisdiction="Switzerland",
        is_shell=True,
        shell_indicators=["nominee director", "no employees", "Geneva registered agent address"],
        nominee_directors=["Trustee AG"],
        incorporation_date=datetime(1985, 3, 15)
    ))
    
    tracer.add_entity(FinancialEntity(
        entity_id="shell_panama",
        name="Artworks International Ltd",
        entity_type=EntityType.SHELL_COMPANY,
        jurisdiction="Panama",
        is_shell=True,
        shell_indicators=["bearer shares", "offshore incorporation"],
        incorporation_date=datetime(1990, 6, 20)
    ))
    
    # Gallery (buyer)
    tracer.add_entity(FinancialEntity(
        entity_id="gallery_ny",
        name="Manhattan Fine Arts",
        entity_type=EntityType.COMPANY,
        jurisdiction="United States",
        beneficial_owners=["John Collector"]
    ))
    
    # Museum (final buyer)
    tracer.add_entity(FinancialEntity(
        entity_id="museum_met",
        name="Major Museum",
        entity_type=EntityType.COMPANY,
        jurisdiction="United States",
        beneficial_owners=["Board of Trustees"]
    ))
    
    # Add transactions showing laundering pattern
    # 1. Looter sells to shell company (undervalued)
    tracer.add_transaction(FinancialTransaction(
        transaction_id="txn_001",
        timestamp=datetime(2000, 3, 15),
        source_entity_id="looter_1",
        target_entity_id="shell_geneva",
        amount=Decimal('50000'),
        currency="USD",
        transaction_type=TransactionType.CASH,
        description="Etruscan artifacts",
        market_value_estimate=Decimal('500000'),  # Undervalued 10x!
        invoice_id="INV-2000-001"
    ))
    
    # 2. Shell company to shell company (layering)
    tracer.add_transaction(FinancialTransaction(
        transaction_id="txn_002",
        timestamp=datetime(2000, 3, 16, 10, 0),  # Next day
        source_entity_id="shell_geneva",
        target_entity_id="shell_panama",
        amount=Decimal('45000'),  # Minus "fees"
        currency="USD",
        transaction_type=TransactionType.WIRE_TRANSFER
    ))
    
    # 3. Shell to gallery (now "clean")
    tracer.add_transaction(FinancialTransaction(
        transaction_id="txn_003",
        timestamp=datetime(2000, 4, 1),
        source_entity_id="shell_panama",
        target_entity_id="gallery_ny",
        amount=Decimal('800000'),  # NOW overvalued for laundering!
        currency="USD",
        transaction_type=TransactionType.WIRE_TRANSFER,
        market_value_estimate=Decimal('500000'),
        invoice_id="INV-2000-002"
    ))
    
    # 4. Gallery to museum
    tracer.add_transaction(FinancialTransaction(
        transaction_id="txn_004",
        timestamp=datetime(2001, 2, 10),
        source_entity_id="gallery_ny",
        target_entity_id="museum_met",
        amount=Decimal('1200000'),
        currency="USD",
        transaction_type=TransactionType.CHECK,
        market_value_estimate=Decimal('500000'),  # Still overvalued
        invoice_id="INV-2001-001"
    ))
    
    # Structuring example: Multiple small cash transactions
    for i in range(5):
        tracer.add_transaction(FinancialTransaction(
            transaction_id=f"txn_struct_{i}",
            timestamp=datetime(2002, 5, 10 + i),
            source_entity_id="looter_1",
            target_entity_id="shell_geneva",
            amount=Decimal('9500'),  # Just under $10k threshold
            currency="USD",
            transaction_type=TransactionType.CASH
        ))
    
    # Analyze
    print("\n" + "=" * 80)
    print("FINANCIAL FLOW ANALYSIS")
    print("=" * 80)
    
    analysis = tracer.analyze_flows("medici_financial_analysis")
    
    print(f"\nNetwork Composition:")
    print(f"  Entities: {analysis.total_entities}")
    print(f"  Transactions: {analysis.total_transactions}")
    print(f"  Total Volume: ${analysis.total_volume:,.2f}")
    print(f"  Jurisdictions: {len(analysis.jurisdictions)} ({', '.join(analysis.jurisdictions)})")
    print(f"  Cross-border Transactions: {analysis.cross_border_transactions}")
    
    print(f"\nShell Companies Detected: {len(analysis.shell_companies)}")
    for entity_id in analysis.shell_companies:
        entity = tracer.get_entity(entity_id)
        print(f"  • {entity.name} ({entity.jurisdiction})")
        print(f"    Indicators: {', '.join(entity.shell_indicators)}")
    
    print(f"\nBeneficial Ownership:")
    print(f"  Identified: {analysis.beneficial_owners_identified}")
    print(f"  Hidden: {analysis.beneficial_owners_hidden}")
    
    print(f"\nInvoice Fraud Detected:")
    print(f"  Undervalued Invoices: {len(analysis.undervalued_invoices)}")
    for txn_id, declared, market in analysis.undervalued_invoices:
        deviation = ((market - declared) / market * 100)
        print(f"    • {txn_id}: Declared ${declared:,.2f} vs Market ${market:,.2f} ({deviation:.0f}% under)")
    
    print(f"  Overvalued Invoices: {len(analysis.overvalued_invoices)}")
    for txn_id, declared, market in analysis.overvalued_invoices:
        deviation = ((declared - market) / market * 100)
        print(f"    • {txn_id}: Declared ${declared:,.2f} vs Market ${market:,.2f} ({deviation:.0f}% over)")
    
    print(f"\nStructuring Patterns: {len(analysis.structuring_patterns)}")
    for pattern in analysis.structuring_patterns:
        print(f"  • {pattern['count']} transactions in {pattern['window_days']} days = ${pattern['total']:,.2f}")
    
    print(f"\nRapid Movement: {len(analysis.rapid_movement_transactions)} transactions")
    
    print(f"\nRound-Trip Flows: {len(analysis.round_trip_flows)}")
    
    print(f"\nLaundering Risk Assessment:")
    print(f"  Overall Risk Score: {analysis.overall_laundering_risk:.2f}/1.00")
    print(f"  Risk Level: {'CRITICAL' if analysis.overall_laundering_risk > 0.7 else 'HIGH' if analysis.overall_laundering_risk > 0.5 else 'MODERATE'}")
    
    print(f"\nIndicators Detected: {len(analysis.indicators_detected)}")
    for indicator, description in analysis.indicators_detected[:10]:  # Show first 10
        print(f"  • [{indicator.value}] {description}")
    
    print(f"\nRecommendations:")
    for i, rec in enumerate(analysis.recommendations, 1):
        print(f"  {i}. {rec}")
    
    print(f"\nSubpoena Targets: {len(analysis.subpoena_targets)}")
    for entity_id in analysis.subpoena_targets:
        print(f"  • {tracer.get_entity(entity_id).name}")
    
    print("\n" + "=" * 80)
    print("TRACER STATISTICS")
    print("=" * 80)
    stats = tracer.get_statistics()
    for key, value in stats.items():
        print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ Financial Flow Tracer: OPERATIONAL")
