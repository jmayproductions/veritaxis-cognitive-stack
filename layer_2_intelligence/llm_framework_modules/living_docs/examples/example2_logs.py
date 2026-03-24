"""
Example 2: Log Analysis and Error Documentation

Demonstrates:
- Parsing log files
- Extracting error patterns
- Generating failure mode documentation
"""

from living_docs import (
    LivingDocs,
    DocsConfig,
    LogAnalyzer,
    LogEntry,
    LogLevel,
)
from datetime import datetime, timedelta
import os


def create_sample_logs():
    """Create sample log entries for demonstration"""
    entries = []
    base_time = datetime.now() - timedelta(days=7)
    
    # Normal operations
    for i in range(50):
        entries.append(LogEntry(
            timestamp=base_time + timedelta(hours=i),
            level=LogLevel.INFO,
            message=f"User {1000 + i} logged in successfully",
            component="AuthService",
        ))
    
    # Some warnings
    for i in range(10):
        entries.append(LogEntry(
            timestamp=base_time + timedelta(hours=i * 5),
            level=LogLevel.WARNING,
            message=f"Database query took {500 + i * 10}ms (slow)",
            component="DatabaseService",
        ))
    
    # Error patterns
    error_messages = [
        "Connection timeout to external API after 30s",
        "Invalid user input: email format incorrect",
        "Database connection pool exhausted (max: 20)",
        "Rate limit exceeded for IP 192.168.1.100",
        "Authentication failed: invalid credentials",
    ]
    
    for i, msg in enumerate(error_messages * 3):  # Repeat patterns
        entries.append(LogEntry(
            timestamp=base_time + timedelta(hours=i * 2),
            level=LogLevel.ERROR,
            message=msg,
            component="ApiGateway",
        ))
    
    return entries


def main():
    print("=" * 60)
    print("Living Docs - Example 2: Log Analysis")
    print("=" * 60)
    
    # Step 1: Create and analyze logs
    print("\n1. Creating sample log entries...")
    log_entries = create_sample_logs()
    print(f"   - Created {len(log_entries)} log entries")
    
    # Step 2: Analyze logs
    print("\n2. Analyzing logs...")
    analyzer = LogAnalyzer(lookback_days=7, max_entries=1000)
    analyzer.entries = log_entries
    
    insights = analyzer.analyze()
    
    print(f"   - Total entries: {insights.total_entries}")
    print(f"   - Date range: {insights.date_range[0].strftime('%Y-%m-%d')} to {insights.date_range[1].strftime('%Y-%m-%d')}")
    print(f"   - Level distribution:")
    for level, count in insights.level_distribution.items():
        print(f"     • {level}: {count}")
    
    # Step 3: Extract error patterns
    print("\n3. Extracting error patterns...")
    print(f"   - Found {len(insights.error_patterns)} error patterns:")
    
    for i, pattern in enumerate(insights.error_patterns[:5], 1):
        print(f"\n   Pattern {i}:")
        print(f"     • Occurrences: {pattern.count}")
        print(f"     • Example: {pattern.examples[0] if pattern.examples else 'N/A'}")
    
    # Step 4: Generate failure mode documentation
    print("\n4. Generating failure mode documentation...")
    
    error_docs = analyzer.extract_error_descriptions(insights)
    print(f"   - Generated {len(error_docs)} failure mode descriptions:")
    
    for error in error_docs[:3]:
        print(f"\n     • {error['name']}")
        print(f"       {error['description']}")
    
    # Step 5: Generate performance insights
    print("\n5. Performance insights...")
    perf_insights = analyzer.extract_performance_insights(insights)
    
    if perf_insights:
        for insight in perf_insights:
            print(f"   - {insight}")
    else:
        print("   - No performance issues detected")
    
    # Step 6: Generate complete documentation
    print("\n6. Generating documentation...")
    
    config = DocsConfig(
        component_name="ApiGateway",
        version="1.0.0",
        output_dir="docs_output",
        formats={"markdown"},
    )
    
    docs = LivingDocs(config)
    
    sections = docs.doc_generator.generate(
        component_name="ApiGateway",
        version="1.0.0",
        sources={"logs": insights},
    )
    
    print(f"   - Generated {len(sections)} sections")
    
    # Step 7: Export
    print("\n7. Exporting documentation...")
    docs.sections = sections
    output_path = docs.export_markdown()
    print(f"   ✓ Exported to: {output_path}")
    
    # Display sample
    print("\n8. Sample 'What Breaks It' section:")
    print("-" * 60)
    
    for section in sections:
        if "break" in section.title.lower():
            content = section.content[:400] + "..." if len(section.content) > 400 else section.content
            print(content)
    
    print("\n" + "=" * 60)
    print("✓ Log analysis complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
