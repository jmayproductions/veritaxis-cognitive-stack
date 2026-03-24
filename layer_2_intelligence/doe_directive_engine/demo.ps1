# Veritaxis DOE - Demo Script
# Demonstrates DOE functionality

Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 79) -ForegroundColor Cyan
Write-Host "VERITAXIS DOE - INTERACTIVE DEMO" -ForegroundColor White
Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 79) -ForegroundColor Cyan
Write-Host ""

# Demo 1: Simple Analysis
Write-Host "[DEMO 1] Simple Propaganda Analysis" -ForegroundColor Yellow
Write-Host ("-" * 80) -ForegroundColor DarkGray

$Demo1Code = @"
from veritaxis.doe import run_doe_analysis

result = run_doe_analysis('Analyze this article for propaganda techniques')

print(f'Status: {result[\"status\"]}')
print(f'Final Score: {result[\"doe_output\"][\"final_score\"]:.3f}')
print(f'Execution Time: {result[\"total_analysis_time_sec\"]:.3f}s')
print(f'Modules: {len(result[\"directive_summary\"][\"modules_selected\"])}')
"@

Write-Host $Demo1Code -ForegroundColor Gray
Write-Host ""
Write-Host "Running..." -ForegroundColor Yellow
python -c $Demo1Code
Write-Host ""

# Demo 2: Complex Analysis
Write-Host "[DEMO 2] Complex Temporal Analysis" -ForegroundColor Yellow
Write-Host ("-" * 80) -ForegroundColor DarkGray

$Demo2Code = @"
from veritaxis.doe import run_doe_analysis

result = run_doe_analysis(
    'Compare bias in climate narratives from 2015-2023',
    time_bounds={'start_date': '2015-01-01', 'end_date': '2023-12-31'},
    risk_threshold=0.10
)

print(f'Status: {result[\"status\"]}')
print(f'Temporal Window: {result[\"directive_summary\"].get(\"temporal_window\", \"N/A\")}')
print(f'Bias Score: {result[\"doe_output\"][\"bias_profile\"][\"overall_bias_score\"]:.3f}')
print(f'Contradiction Rate: {result[\"doe_output\"][\"contradiction_map\"][\"contradiction_rate\"]:.3f}')
"@

Write-Host $Demo2Code -ForegroundColor Gray
Write-Host ""
Write-Host "Running..." -ForegroundColor Yellow
python -c $Demo2Code
Write-Host ""

# Demo 3: Validation
Write-Host "[DEMO 3] Result Validation" -ForegroundColor Yellow
Write-Host ("-" * 80) -ForegroundColor DarkGray

$Demo3Code = @"
from veritaxis.doe import DOEManager

manager = DOEManager()
result = manager.analyze('Test validation query')

if result['status'] == 'success':
    is_valid = manager.validate_result(result['doe_output'])
    print(f'Result Valid: {is_valid}')
    print(f'Execution Time: {result[\"doe_output\"][\"execution_summary\"][\"total_execution_time_sec\"]:.3f}s')
    print(f'Failsafe Triggered: {result[\"doe_output\"][\"execution_summary\"][\"failsafe_triggered\"]}')
"@

Write-Host $Demo3Code -ForegroundColor Gray
Write-Host ""
Write-Host "Running..." -ForegroundColor Yellow
python -c $Demo3Code
Write-Host ""

# Demo 4: Metrics
Write-Host "[DEMO 4] Performance Metrics" -ForegroundColor Yellow
Write-Host ("-" * 80) -ForegroundColor DarkGray

$Demo4Code = @"
from veritaxis.metrics.doe_metrics import get_metrics_emitter

emitter = get_metrics_emitter()
summary = emitter.get_summary()

print('DOE Performance Metrics:')
print(f'  Total Analyses: {summary[\"total_analyses\"]}')
print(f'  Average Latency: {summary[\"average_latency\"]:.3f}s')
print(f'  Cache Hits: {summary[\"cache_hits\"]}')
print(f'  Failsafe Triggers: {summary[\"failsafe_triggers\"]}')
"@

Write-Host $Demo4Code -ForegroundColor Gray
Write-Host ""
Write-Host "Running..." -ForegroundColor Yellow
python -c $Demo4Code
Write-Host ""

Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 79) -ForegroundColor Cyan
Write-Host "DEMO COMPLETE" -ForegroundColor Green
Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 79) -ForegroundColor Cyan
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "1. Review output above" -ForegroundColor White
Write-Host "2. Check README.md for detailed documentation" -ForegroundColor White
Write-Host "3. Run tests: .\run_tests.ps1" -ForegroundColor White
Write-Host "4. Integrate with your Veritaxis installation" -ForegroundColor White
Write-Host ""
