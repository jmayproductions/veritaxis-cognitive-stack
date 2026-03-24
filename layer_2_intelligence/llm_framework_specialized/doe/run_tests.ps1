# Veritaxis DOE - Test Runner Script
# Run all DOE tests with summary

Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 79) -ForegroundColor Cyan
Write-Host "VERITAXIS DOE - TEST SUITE RUNNER" -ForegroundColor White
Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 79) -ForegroundColor Cyan
Write-Host ""

$ErrorCount = 0
$SuccessCount = 0
$TestFiles = @(
    "veritaxis\doe\tests\test_directive.py",
    "veritaxis\doe\tests\test_orchestrative.py",
    "veritaxis\doe\tests\test_executive.py",
    "veritaxis\doe\tests\test_end_to_end.py"
)

foreach ($TestFile in $TestFiles) {
    $TestName = [System.IO.Path]::GetFileNameWithoutExtension($TestFile)
    
    Write-Host ""
    Write-Host "[TEST] Running $TestName..." -ForegroundColor Yellow
    Write-Host ("-" * 80) -ForegroundColor DarkGray
    
    $Output = python $TestFile 2>&1
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[OK] $TestName passed" -ForegroundColor Green
        $SuccessCount++
    } else {
        Write-Host "[ERROR] $TestName failed" -ForegroundColor Red
        Write-Host $Output -ForegroundColor Red
        $ErrorCount++
    }
}

Write-Host ""
Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 79) -ForegroundColor Cyan
Write-Host "TEST SUMMARY" -ForegroundColor White
Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 79) -ForegroundColor Cyan
Write-Host ""
Write-Host "Tests Passed: $SuccessCount" -ForegroundColor Green
Write-Host "Tests Failed: $ErrorCount" -ForegroundColor $(if ($ErrorCount -eq 0) { "Green" } else { "Red" })
Write-Host "Total Tests:  $($SuccessCount + $ErrorCount)" -ForegroundColor White
Write-Host ""

if ($ErrorCount -eq 0) {
    Write-Host "[OK] All tests passed!" -ForegroundColor Green
    exit 0
} else {
    Write-Host "[ERROR] $ErrorCount test(s) failed" -ForegroundColor Red
    exit 1
}
