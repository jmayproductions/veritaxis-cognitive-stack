# TEST MATRIX: INPUT VALIDATION
# Module: core/inputs
# Purpose: Test input validation and sanitization

## TEST-INPUT-001: Happy Path - Valid Input
Test_Name: valid_input_passes_all_rules
Input:
  data: { email: "user@example.com", age: 25, name: "John Doe" }
  rules: [required_fields, email_format, age_range]
Expected_Output:
  valid: true
  errors: []
  sanitized_data: { email: "user@example.com", age: 25, name: "John Doe" }
Failure_Condition: none

## TEST-INPUT-002: Edge Case - Minimum Valid Values
Test_Name: minimum_boundary_values_accepted
Input:
  data: { age: 18, quantity: 1, price: 0.01 }
  rules: [age_minimum_18, quantity_positive, price_positive]
Expected_Output:
  valid: true
  errors: []
Failure_Condition: Boundary value rejected

## TEST-INPUT-003: Edge Case - Maximum Valid Values
Test_Name: maximum_boundary_values_accepted
Input:
  data: { age: 120, quantity: 9999, description: "x" * 1000 }
  rules: [age_maximum_120, quantity_max_9999, description_max_1000]
Expected_Output:
  valid: true
  errors: []
Failure_Condition: Boundary value rejected

## TEST-INPUT-004: Failure - Missing Required Field
Test_Name: missing_required_field_fails
Input:
  data: { name: "John Doe" }
  rules: [require_email]
Expected_Output:
  valid: false
  errors: [{ field: "email", message: "email is required" }]
Failure_Condition: Validation passes when it should fail

## TEST-INPUT-005: Failure - Invalid Format
Test_Name: invalid_email_format_fails
Input:
  data: { email: "not-an-email" }
  rules: [email_format]
Expected_Output:
  valid: false
  errors: [{ field: "email", message: "invalid email format" }]
Failure_Condition: Invalid format passes validation

## TEST-INPUT-006: Failure - Out of Range
Test_Name: out_of_range_value_fails
Input:
  data: { age: -5 }
  rules: [age_minimum_0]
Expected_Output:
  valid: false
  errors: [{ field: "age", message: "age must be >= 0" }]
Failure_Condition: Out-of-range value passes

## TEST-INPUT-007: Edge Case - Null Handling
Test_Name: null_values_handled_correctly
Input:
  data: { optional_field: null, required_field: "value" }
  rules: [optional_nullable, required_not_null]
Expected_Output:
  valid: true
  sanitized_data: { required_field: "value" }
Failure_Condition: Null handling incorrect

## TEST-INPUT-008: Security - SQL Injection Attempt
Test_Name: sql_injection_sanitized
Input:
  data: { name: "'; DROP TABLE users; --" }
  rules: [sanitize_sql]
Expected_Output:
  valid: true
  sanitized_data: { name: "'' DROP TABLE users --" }
Failure_Condition: SQL injection not sanitized

## TEST-INPUT-009: Security - XSS Attempt
Test_Name: xss_script_sanitized
Input:
  data: { comment: "<script>alert('xss')</script>" }
  rules: [sanitize_html]
Expected_Output:
  valid: true
  sanitized_data: { comment: "&lt;script&gt;alert('xss')&lt;/script&gt;" }
Failure_Condition: XSS not escaped

## TEST-INPUT-010: Recovery - Partial Validation Failure
Test_Name: multiple_errors_collected
Input:
  data: { email: "invalid", age: -1, name: "" }
  rules: [email_format, age_positive, name_required]
Expected_Output:
  valid: false
  errors: [
    { field: "email", message: "invalid email format" },
    { field: "age", message: "age must be positive" },
    { field: "name", message: "name is required" }
  ]
Failure_Condition: Not all errors collected
