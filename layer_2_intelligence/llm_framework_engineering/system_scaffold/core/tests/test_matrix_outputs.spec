# TEST MATRIX: OUTPUT FORMATTING
# Module: core/outputs
# Purpose: Test response serialization and formatting

## TEST-OUTPUT-001: Happy Path - JSON Serialization
Test_Name: serialize_domain_object_to_json
Input:
  domain_object: { id: 123, name: "Product", price: 99.99 }
  format: "json"
Expected_Output:
  success: true
  content_type: "application/json"
  body: '{"id":123,"name":"Product","price":99.99}'
  size_bytes: 42
Failure_Condition: none

## TEST-OUTPUT-002: Happy Path - Error Response Format
Test_Name: format_error_response_standardized
Input:
  error: { class: "ValidationError", message: "Invalid input" }
  status_code: 400
Expected_Output:
  success: true
  body: {
    error: true,
    error_code: "VALIDATION_ERROR",
    message: "Invalid input",
    timestamp: "<ISO8601>"
  }
  status: 400
Failure_Condition: Error format not standardized

## TEST-OUTPUT-003: Edge Case - Empty Result
Test_Name: empty_result_serialized_correctly
Input:
  domain_object: []
  format: "json"
Expected_Output:
  success: true
  body: '[]'
  size_bytes: 2
Failure_Condition: Null or undefined returned

## TEST-OUTPUT-004: Edge Case - Large Payload
Test_Name: large_payload_serialization
Input:
  domain_object: array_of_10000_items
  format: "json"
Expected_Output:
  success: true
  size_bytes: > 1000000
  compression_applied: true
  duration_ms: < 500
Failure_Condition: Timeout or out of memory

## TEST-OUTPUT-005: Failure - Circular Reference
Test_Name: circular_reference_handled
Input:
  domain_object: { a: { b: ref_to_a } }
  format: "json"
Expected_Output:
  success: false
  error_class: "SerializationError"
  error_message: "Circular reference detected"
Failure_Condition: Infinite loop or crash

## TEST-OUTPUT-006: Failure - Unserializable Type
Test_Name: function_type_serialization_fails
Input:
  domain_object: { callback: function() {} }
  format: "json"
Expected_Output:
  success: false
  error_class: "SerializationError"
  error_message: "Cannot serialize function"
Failure_Condition: Function serialized as string

## TEST-OUTPUT-007: Security - Sensitive Data Redaction
Test_Name: pii_fields_redacted_in_output
Input:
  domain_object: {
    id: 123,
    name: "John Doe",
    password: "secret123",
    ssn: "123-45-6789"
  }
  format: "json"
  redact_fields: ["password", "ssn"]
Expected_Output:
  success: true
  body: {
    id: 123,
    name: "John Doe",
    password: "[REDACTED]",
    ssn: "[REDACTED]"
  }
Failure_Condition: Sensitive data exposed

## TEST-OUTPUT-008: Edge Case - Unicode and Special Characters
Test_Name: unicode_characters_preserved
Input:
  domain_object: { text: "Hello 世界 🌍" }
  format: "json"
Expected_Output:
  success: true
  body_contains: "世界"
  body_contains: "🌍"
  encoding: "UTF-8"
Failure_Condition: Characters corrupted

## TEST-OUTPUT-009: Happy Path - Multiple Format Support
Test_Name: same_data_different_formats
Input:
  domain_object: { id: 1, name: "Test" }
  formats: ["json", "xml", "protobuf"]
Expected_Output:
  json_success: true
  xml_success: true
  protobuf_success: true
  all_represent_same_data: true
Failure_Condition: Format inconsistency

## TEST-OUTPUT-010: Recovery - Partial Serialization Failure
Test_Name: partial_field_failure_continues
Input:
  domain_object: {
    valid_field: "data",
    problematic_field: unserializable_value
  }
  format: "json"
  mode: "best_effort"
Expected_Output:
  success: true
  body: { valid_field: "data" }
  warnings: ["problematic_field skipped"]
Failure_Condition: Complete failure on partial issue
