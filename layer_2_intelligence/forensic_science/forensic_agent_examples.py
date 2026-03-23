"""
Forensic Agent System - Practical Examples
==========================================

Real-world examples demonstrating the Forensic Agent System
with RAG, Knowledge Graphs, and Multi-Agent Collaboration
"""

import asyncio
import json
from datetime import datetime, timedelta
from pathlib import Path

# Import forensic modules
from core.intelligence.forensic import (
    ForensicAgentSystemModule,
    ForensicAgent,
    ForensicMultiAgentOrchestrator,
    ForensicAgentRole,
    InvestigationPhase,
    AgentCommunicationType,
    ForensicQuery,
    ForensicFinding,
    AgentMessage
)


# ============================================================================
# EXAMPLE 1: Security Breach Investigation
# ============================================================================

async def example_security_breach():
    """
    Example: Investigating a security breach with data exfiltration
    
    Scenario:
    - Unusual network traffic detected
    - Unauthorized access to sensitive files
    - Suspicious admin activity
    - Potential malware infection
    """
    
    print("\n" + "="*80)
    print("EXAMPLE 1: Security Breach Investigation")
    print("="*80)
    
    # Initialize the forensic agent system
    forensic_system = ForensicAgentSystemModule()
    
    # Create a new investigation
    case_id = "BREACH-2025-11-01"
    
    print(f"\n📋 Creating investigation: {case_id}")
    orchestrator = forensic_system.create_investigation(case_id)
    
    # Prepare evidence from the breach
    evidence_items = [
        {
            "id": "NET-LOG-001",
            "type": "network_traffic",
            "description": "Outbound connection to suspicious IP 185.220.101.50",
            "timestamp": "2025-11-01T02:15:30Z",
            "severity": "critical",
            "metadata": {
                "source_ip": "192.168.1.150",
                "destination_ip": "185.220.101.50",
                "bytes_transferred": 1500000,
                "protocol": "HTTPS",
                "duration_seconds": 45
            }
        },
        {
            "id": "FILE-ACCESS-001",
            "type": "file_access",
            "description": "Unauthorized access to /data/financial_records/",
            "timestamp": "2025-11-01T02:10:15Z",
            "severity": "critical",
            "metadata": {
                "user": "admin",
                "files_accessed": 156,
                "ip_address": "192.168.1.150"
            }
        },
        {
            "id": "AUTH-LOG-001",
            "type": "authentication",
            "description": "Admin account 'sysadmin' accessed from unusual location",
            "timestamp": "2025-11-01T02:05:00Z",
            "severity": "high",
            "metadata": {
                "username": "sysadmin",
                "source_ip": "192.168.1.150",
                "normal_location": "192.168.1.10-192.168.1.20",
                "auth_method": "password"
            }
        },
        {
            "id": "PROC-SCAN-001",
            "type": "process_analysis",
            "description": "Suspicious process 'svchost.exe' running from unusual path",
            "timestamp": "2025-11-01T02:12:45Z",
            "severity": "high",
            "metadata": {
                "process_name": "svchost.exe",
                "path": "C:\\Users\\Admin\\AppData\\Local\\Temp\\svchost.exe",
                "parent_process": "explorer.exe",
                "network_connections": True
            }
        },
        {
            "id": "FILE-HASH-001",
            "type": "file_analysis",
            "description": "Unknown executable detected",
            "timestamp": "2025-11-01T02:13:00Z",
            "severity": "critical",
            "metadata": {
                "filename": "svchost.exe",
                "sha256": "a1b2c3d4e5f6...",
                "size_bytes": 245760,
                "signed": False
            }
        }
    ]
    
    print(f"\n📊 Evidence collected: {len(evidence_items)} items")
    for item in evidence_items:
        print(f"   - [{item['severity'].upper()}] {item['description']}")
    
    # Run the multi-agent investigation
    print(f"\n🔍 Initiating multi-agent investigation...")
    print(f"   Agents deployed: {len(orchestrator.agents)}")
    
    investigation_query = """
    Investigate potential security breach with the following indicators:
    1. Unauthorized admin access from unusual IP
    2. Large volume of sensitive file access
    3. Outbound data transfer to suspicious IP
    4. Suspicious process execution
    5. Unknown executable in temp directory
    
    Determine: Attack vector, timeline, scope, and recommendations
    """
    
    result = await forensic_system.run_investigation(
        case_id=case_id,
        initial_query=investigation_query,
        evidence_items=evidence_items
    )
    
    # Display results
    print("\n" + "="*80)
    print("📝 INVESTIGATION RESULTS")
    print("="*80)
    
    print(f"\n⏱️  Duration: {result['investigation_duration_seconds']:.2f} seconds")
    print(f"👥 Agents involved: {result['agents_involved']}")
    print(f"📍 Findings: {result['total_findings']} total, {result['consensus_findings']} consensus")
    print(f"💡 Hypotheses: {result['hypotheses']} proposed, {result['validated_hypotheses']} validated")
    print(f"🕸️  Knowledge graph: {result['knowledge_graph_size']} nodes")
    
    # Display consensus findings
    report = result.get('report', {})
    consensus_findings = report.get('consensus_findings', [])
    
    if consensus_findings:
        print("\n🎯 CONSENSUS FINDINGS (Multi-Agent Agreement):")
        for i, finding in enumerate(consensus_findings[:5], 1):
            print(f"\n   {i}. {finding.get('description', 'N/A')}")
            print(f"      Confidence: {finding.get('confidence', 0):.1%}")
            print(f"      Agents: {', '.join(finding.get('supporting_data', {}).get('agent_ids', []))}")
    
    # Display validated hypotheses
    validated_hypotheses = report.get('validated_hypotheses', [])
    
    if validated_hypotheses:
        print("\n✅ VALIDATED HYPOTHESES:")
        for i, hyp in enumerate(validated_hypotheses, 1):
            print(f"\n   {i}. {hyp.get('description', 'N/A')}")
            print(f"      Confidence: {hyp.get('confidence', 0):.1%}")
            print(f"      Status: {hyp.get('validation_status', 'unknown')}")
    
    # Agent performance breakdown
    print("\n📊 AGENT PERFORMANCE:")
    agent_metrics = result.get('agent_metrics', {})
    
    for agent_id, metrics in agent_metrics.items():
        role = metrics.get('role', 'unknown')
        m = metrics.get('metrics', {})
        
        print(f"\n   {role.upper()}:")
        print(f"      Findings: {m.get('findings_count', 0)}")
        print(f"      Queries: {m.get('queries_processed', 0)}")
        print(f"      Collaborations: {m.get('collaboration_count', 0)}")
    
    print("\n" + "="*80)
    print("✅ Investigation Complete")
    print("="*80)
    
    return result


# ============================================================================
# EXAMPLE 2: Timeline Reconstruction
# ============================================================================

async def example_timeline_reconstruction():
    """
    Example: Reconstructing timeline of events with temporal reasoning
    
    Scenario:
    - Multiple events across different systems
    - Need to establish causality
    - Identify attack progression
    """
    
    print("\n" + "="*80)
    print("EXAMPLE 2: Timeline Reconstruction with Temporal Reasoning")
    print("="*80)
    
    forensic_system = ForensicAgentSystemModule()
    case_id = "TIMELINE-2025-001"
    
    orchestrator = forensic_system.create_investigation(case_id)
    
    # Create timeline events
    base_time = datetime(2025, 11, 1, 8, 0, 0)
    
    timeline_events = [
        {
            "id": "T1",
            "description": "Initial phishing email received",
            "timestamp": (base_time + timedelta(minutes=0)).isoformat(),
            "type": "email"
        },
        {
            "id": "T2",
            "description": "User clicked malicious link",
            "timestamp": (base_time + timedelta(minutes=5)).isoformat(),
            "type": "user_action"
        },
        {
            "id": "T3",
            "description": "Malware downloaded to system",
            "timestamp": (base_time + timedelta(minutes=6)).isoformat(),
            "type": "download"
        },
        {
            "id": "T4",
            "description": "Malware executed",
            "timestamp": (base_time + timedelta(minutes=10)).isoformat(),
            "type": "execution"
        },
        {
            "id": "T5",
            "description": "Privilege escalation attempted",
            "timestamp": (base_time + timedelta(minutes=15)).isoformat(),
            "type": "privilege_escalation"
        },
        {
            "id": "T6",
            "description": "Lateral movement to file server",
            "timestamp": (base_time + timedelta(minutes=25)).isoformat(),
            "type": "lateral_movement"
        },
        {
            "id": "T7",
            "description": "Data exfiltration initiated",
            "timestamp": (base_time + timedelta(minutes=35)).isoformat(),
            "type": "exfiltration"
        }
    ]
    
    print(f"\n📅 Timeline Events ({len(timeline_events)} events):")
    for event in timeline_events:
        print(f"   {event['timestamp']} - {event['description']}")
    
    # Get timeline analyst agent
    timeline_agents = [
        orchestrator.agents[aid]
        for aid in orchestrator.agent_roles.get(ForensicAgentRole.TIMELINE_ANALYST, [])
    ]
    
    if timeline_agents:
        timeline_agent = timeline_agents[0]
        
        print(f"\n🔍 Timeline Analyst: {timeline_agent.agent_id}")
        
        # Create query for timeline analysis
        query = ForensicQuery(
            query_id="timeline-query-1",
            query_text="Reconstruct attack timeline and identify causality",
            agent_id=timeline_agent.agent_id,
            phase=InvestigationPhase.ANALYSIS,
            context={"events": timeline_events}
        )
        
        # Process query
        result = await timeline_agent.process_query(query)
        
        print(f"\n📊 Timeline Analysis Results:")
        print(f"   Success: {result['success']}")
        print(f"   Findings: {len(result.get('findings', []))}")
        
        # Display reasoning chain
        print(f"\n🧠 Reasoning Chain:")
        for step in result.get('reasoning_chain', []):
            print(f"   Step {step['step']}: {step['thought']}")
    
    print("\n✅ Timeline Reconstruction Complete")
    
    return orchestrator


# ============================================================================
# EXAMPLE 3: Cross-Agent Collaboration
# ============================================================================

async def example_agent_collaboration():
    """
    Example: Multiple agents collaborating on complex finding
    
    Scenario:
    - Technical analyst finds suspicious binary
    - Threat hunter checks against threat intel
    - Legal advisor assesses collection legality
    - Validators confirm findings
    """
    
    print("\n" + "="*80)
    print("EXAMPLE 3: Cross-Agent Collaboration")
    print("="*80)
    
    forensic_system = ForensicAgentSystemModule()
    case_id = "COLLAB-2025-001"
    
    orchestrator = forensic_system.create_investigation(case_id)
    
    # Get specific agents
    tech_analyst = None
    threat_hunter = None
    legal_advisor = None
    validator = None
    
    for agent_id, agent in orchestrator.agents.items():
        if agent.role == ForensicAgentRole.TECHNICAL_ANALYST:
            tech_analyst = agent
        elif agent.role == ForensicAgentRole.THREAT_HUNTER:
            threat_hunter = agent
        elif agent.role == ForensicAgentRole.LEGAL_ADVISOR:
            legal_advisor = agent
        elif agent.role == ForensicAgentRole.VALIDATOR:
            validator = agent
    
    print(f"\n👥 Collaboration Team:")
    print(f"   Technical Analyst: {tech_analyst.agent_id if tech_analyst else 'N/A'}")
    print(f"   Threat Hunter: {threat_hunter.agent_id if threat_hunter else 'N/A'}")
    print(f"   Legal Advisor: {legal_advisor.agent_id if legal_advisor else 'N/A'}")
    print(f"   Validator: {validator.agent_id if validator else 'N/A'}")
    
    # Scenario: Technical analyst makes a finding
    if tech_analyst:
        print(f"\n🔬 Technical Analyst discovers suspicious binary...")
        
        finding_query = ForensicQuery(
            query_id="tech-1",
            query_text="Analyze binary file: malware.exe",
            agent_id=tech_analyst.agent_id,
            phase=InvestigationPhase.ANALYSIS,
            context={
                "file_hash": "a1b2c3d4e5f6789...",
                "file_size": 245760,
                "suspicious_behaviors": [
                    "Network connections",
                    "Registry modification",
                    "File encryption"
                ]
            }
        )
        
        tech_result = await tech_analyst.process_query(finding_query)
        
        print(f"   Finding generated: {len(tech_result.get('findings', []))} items")
        
        # Share finding with threat hunter
        if threat_hunter and tech_result.get('findings'):
            print(f"\n🎯 Sharing finding with Threat Hunter...")
            
            message = AgentMessage(
                message_id="msg-001",
                sender_id=tech_analyst.agent_id,
                receiver_id=threat_hunter.agent_id,
                message_type=AgentCommunicationType.FINDING,
                content={
                    "finding": tech_result['findings'][0],
                    "request": "Check against threat intelligence"
                },
                requires_response=True
            )
            
            await tech_analyst.communicate(message)
            await threat_hunter.receive_message(message)
            
            print(f"   Threat Hunter received finding")
            
            # Check threat hunter response
            if threat_hunter.sent_messages:
                response = threat_hunter.sent_messages[-1]
                print(f"   Threat Hunter responded: {response.message_type.value}")
        
        # Consult legal advisor
        if legal_advisor:
            print(f"\n⚖️  Consulting Legal Advisor on collection legality...")
            
            legal_message = AgentMessage(
                message_id="msg-002",
                sender_id=tech_analyst.agent_id,
                receiver_id=legal_advisor.agent_id,
                message_type=AgentCommunicationType.QUERY,
                content={
                    "question": "Is this evidence legally admissible?",
                    "evidence_collection_method": "Network capture",
                    "jurisdiction": "US"
                },
                requires_response=True
            )
            
            await tech_analyst.communicate(legal_message)
            await legal_advisor.receive_message(legal_message)
            
            print(f"   Legal opinion requested")
        
        # Request validation
        if validator:
            print(f"\n✅ Requesting Validator confirmation...")
            
            validation_message = AgentMessage(
                message_id="msg-003",
                sender_id=tech_analyst.agent_id,
                receiver_id=validator.agent_id,
                message_type=AgentCommunicationType.VALIDATION_REQUEST,
                content={
                    "finding_id": tech_result['findings'][0]['finding_id'] if tech_result.get('findings') else "unknown",
                    "description": "Suspicious binary analysis",
                    "supporting_findings": []
                },
                requires_response=True
            )
            
            await tech_analyst.communicate(validation_message)
            await validator.receive_message(validation_message)
            
            if validator.sent_messages:
                val_response = validator.sent_messages[-1]
                print(f"   Validation result: {val_response.content.get('validated', False)}")
    
    # Display collaboration metrics
    print(f"\n📊 Collaboration Statistics:")
    print(f"   Messages exchanged: {sum(len(a.sent_messages) for a in orchestrator.agents.values())}")
    print(f"   Agents participated: {len([a for a in orchestrator.agents.values() if a.sent_messages or a.received_messages])}")
    
    print("\n✅ Collaboration Example Complete")
    
    return orchestrator


# ============================================================================
# EXAMPLE 4: Knowledge Graph Exploration
# ============================================================================

async def example_knowledge_graph():
    """
    Example: Building and traversing a forensic knowledge graph
    
    Scenario:
    - Build graph from multiple evidence sources
    - Find relationships between entities
    - Discover hidden connections
    """
    
    print("\n" + "="*80)
    print("EXAMPLE 4: Knowledge Graph Exploration")
    print("="*80)
    
    forensic_system = ForensicAgentSystemModule()
    case_id = "GRAPH-2025-001"
    
    orchestrator = forensic_system.create_investigation(case_id)
    
    # Access shared knowledge graph
    kg = orchestrator.shared_knowledge_graph
    
    print(f"\n🕸️  Building Knowledge Graph...")
    
    # Add entities
    entities = [
        ("SUSPECT-001", {"type": "person", "name": "John Doe", "role": "insider"}),
        ("IP-192.168.1.150", {"type": "ip_address", "location": "internal"}),
        ("IP-185.220.101.50", {"type": "ip_address", "location": "external", "threat_level": "high"}),
        ("FILE-financial.zip", {"type": "file", "classification": "confidential"}),
        ("MALWARE-001", {"type": "malware", "family": "ransomware"}),
        ("EVENT-LOGIN", {"type": "event", "timestamp": "2025-11-01T02:05:00Z"}),
        ("EVENT-EXFIL", {"type": "event", "timestamp": "2025-11-01T02:35:00Z"}),
        ("ACCOUNT-sysadmin", {"type": "account", "privileges": "admin"})
    ]
    
    for node_id, attributes in entities:
        kg.add_node(node_id, **attributes)
    
    # Add relationships
    relationships = [
        ("SUSPECT-001", "ACCOUNT-sysadmin", {"type": "uses", "verified": True}),
        ("ACCOUNT-sysadmin", "EVENT-LOGIN", {"type": "triggered"}),
        ("EVENT-LOGIN", "IP-192.168.1.150", {"type": "from_location"}),
        ("IP-192.168.1.150", "FILE-financial.zip", {"type": "accessed"}),
        ("IP-192.168.1.150", "MALWARE-001", {"type": "executed"}),
        ("MALWARE-001", "EVENT-EXFIL", {"type": "initiated"}),
        ("EVENT-EXFIL", "IP-185.220.101.50", {"type": "to_destination"}),
        ("FILE-financial.zip", "EVENT-EXFIL", {"type": "involved_in"})
    ]
    
    for source, target, attributes in relationships:
        kg.add_edge(source, target, **attributes)
    
    print(f"   Nodes: {len(kg.nodes)}")
    print(f"   Edges: {len(kg.edges)}")
    
    # Graph analysis
    print(f"\n🔍 Graph Analysis:")
    
    # Find paths between suspect and external IP
    import networkx as nx
    
    try:
        path = nx.shortest_path(kg, "SUSPECT-001", "IP-185.220.101.50")
        print(f"\n   Path from SUSPECT-001 to external IP:")
        print(f"   {' → '.join(path)}")
        
        # Show relationship types along path
        print(f"\n   Relationship chain:")
        for i in range(len(path) - 1):
            edge_data = kg.get_edge_data(path[i], path[i+1])
            rel_type = edge_data.get('type', 'unknown')
            print(f"   {path[i]} --[{rel_type}]--> {path[i+1]}")
    
    except nx.NetworkXNoPath:
        print(f"   No path found")
    
    # Find central nodes
    print(f"\n   Most connected entities:")
    degree_centrality = nx.degree_centrality(kg)
    sorted_nodes = sorted(degree_centrality.items(), key=lambda x: x[1], reverse=True)
    
    for node, centrality in sorted_nodes[:5]:
        print(f"   {node}: {centrality:.2f} (connections: {kg.degree(node)})")
    
    print("\n✅ Knowledge Graph Exploration Complete")
    
    return orchestrator


# ============================================================================
# MAIN EXECUTION
# ============================================================================

async def run_all_examples():
    """Run all practical examples"""
    
    print("\n" + "="*80)
    print("FORENSIC AGENT SYSTEM - PRACTICAL EXAMPLES")
    print("Real-world demonstrations of multi-agent forensic investigations")
    print("="*80)
    
    examples = [
        ("Security Breach Investigation", example_security_breach),
        ("Timeline Reconstruction", example_timeline_reconstruction),
        ("Cross-Agent Collaboration", example_agent_collaboration),
        ("Knowledge Graph Exploration", example_knowledge_graph)
    ]
    
    for name, example_func in examples:
        try:
            print(f"\n\nRunning: {name}...")
            await example_func()
            print(f"\n{'='*80}")
        except Exception as e:
            print(f"\n❌ Error in {name}: {e}")
    
    print("\n" + "="*80)
    print("🎉 ALL EXAMPLES COMPLETED")
    print("="*80)


if __name__ == "__main__":
    asyncio.run(run_all_examples())
