using UnityEngine;
using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.RegularExpressions;

namespace StackTemplate.Analytics
{
    /// <summary>
    /// Validates events before tracking to ensure data quality
    /// Features: Schema validation, sanitization, field limits, PII detection
    /// Example: ValidateEvent("level_start", parameters) returns validation result
    /// </summary>
    public class EventValidator : MonoBehaviour
    {
        [Header("Validation Rules")]
        [SerializeField] private bool enableValidation = true;
        [SerializeField] private bool strictMode = false;
        [SerializeField] private int maxEventNameLength = 100;
        [SerializeField] private int maxParameterCount = 25;
        [SerializeField] private int maxParameterKeyLength = 40;
        [SerializeField] private int maxStringValueLength = 500;

        [Header("Sanitization")]
        [SerializeField] private bool autoSanitize = true;
        [SerializeField] private bool detectPII = true;
        [SerializeField] private bool blockPII = true;

        [Header("Schema Enforcement")]
        [SerializeField] private bool enforceSchema = false;
        [SerializeField] private List<EventSchema> eventSchemas = new List<EventSchema>();

        private Dictionary<string, EventSchema> schemaDict = new Dictionary<string, EventSchema>();
        private HashSet<string> warnedEvents = new HashSet<string>();

        // PII detection patterns
        private static readonly Regex EmailRegex = new Regex(@"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", RegexOptions.Compiled);
        private static readonly Regex PhoneRegex = new Regex(@"(\+\d{1,3}[- ]?)?\d{10,}", RegexOptions.Compiled);
        private static readonly Regex CreditCardRegex = new Regex(@"\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}", RegexOptions.Compiled);
        private static readonly Regex SSNRegex = new Regex(@"\d{3}-\d{2}-\d{4}", RegexOptions.Compiled);

        private void Start()
        {
            // Build schema dictionary
            foreach (var schema in eventSchemas)
            {
                schemaDict[schema.eventName] = schema;
            }
        }

        #region Validation

        /// <summary>
        /// Validate an event before tracking
        /// </summary>
        public ValidationResult ValidateEvent(string eventName, Dictionary<string, object> parameters)
        {
            if (!enableValidation)
            {
                return new ValidationResult { isValid = true };
            }

            var result = new ValidationResult { isValid = true };

            // Validate event name
            if (!ValidateEventName(eventName, result))
            {
                return result;
            }

            // Validate parameters
            if (parameters != null)
            {
                if (!ValidateParameterCount(parameters, result))
                {
                    return result;
                }

                if (!ValidateParameterKeys(parameters, result))
                {
                    return result;
                }

                if (!ValidateParameterValues(parameters, result))
                {
                    return result;
                }

                // Check for PII
                if (detectPII && DetectPII(parameters, result))
                {
                    if (blockPII)
                    {
                        result.isValid = false;
                        return result;
                    }
                }

                // Validate against schema if enforced
                if (enforceSchema && schemaDict.ContainsKey(eventName))
                {
                    if (!ValidateAgainstSchema(eventName, parameters, result))
                    {
                        return result;
                    }
                }
            }

            return result;
        }

        private bool ValidateEventName(string eventName, ValidationResult result)
        {
            if (string.IsNullOrWhiteSpace(eventName))
            {
                result.isValid = false;
                result.errors.Add("Event name cannot be null or empty");
                return false;
            }

            if (eventName.Length > maxEventNameLength)
            {
                result.isValid = false;
                result.errors.Add($"Event name exceeds maximum length of {maxEventNameLength}");
                return false;
            }

            // Check for valid characters (alphanumeric, underscore, hyphen)
            if (!Regex.IsMatch(eventName, @"^[a-zA-Z0-9_-]+$"))
            {
                if (strictMode)
                {
                    result.isValid = false;
                    result.errors.Add("Event name contains invalid characters");
                    return false;
                }
                else
                {
                    result.warnings.Add("Event name should only contain alphanumeric characters, underscores, and hyphens");
                }
            }

            return true;
        }

        private bool ValidateParameterCount(Dictionary<string, object> parameters, ValidationResult result)
        {
            if (parameters.Count > maxParameterCount)
            {
                result.isValid = false;
                result.errors.Add($"Parameter count ({parameters.Count}) exceeds maximum of {maxParameterCount}");
                return false;
            }

            return true;
        }

        private bool ValidateParameterKeys(Dictionary<string, object> parameters, ValidationResult result)
        {
            foreach (var key in parameters.Keys)
            {
                if (string.IsNullOrWhiteSpace(key))
                {
                    result.isValid = false;
                    result.errors.Add("Parameter key cannot be null or empty");
                    return false;
                }

                if (key.Length > maxParameterKeyLength)
                {
                    result.isValid = false;
                    result.errors.Add($"Parameter key '{key}' exceeds maximum length of {maxParameterKeyLength}");
                    return false;
                }

                // Check for valid characters
                if (!Regex.IsMatch(key, @"^[a-zA-Z0-9_]+$"))
                {
                    if (strictMode)
                    {
                        result.isValid = false;
                        result.errors.Add($"Parameter key '{key}' contains invalid characters");
                        return false;
                    }
                    else
                    {
                        result.warnings.Add($"Parameter key '{key}' should only contain alphanumeric characters and underscores");
                    }
                }
            }

            return true;
        }

        private bool ValidateParameterValues(Dictionary<string, object> parameters, ValidationResult result)
        {
            foreach (var kvp in parameters)
            {
                if (kvp.Value == null)
                {
                    result.warnings.Add($"Parameter '{kvp.Key}' has null value");
                    continue;
                }

                // Check string length
                if (kvp.Value is string strValue)
                {
                    if (strValue.Length > maxStringValueLength)
                    {
                        if (strictMode)
                        {
                            result.isValid = false;
                            result.errors.Add($"String value for '{kvp.Key}' exceeds maximum length of {maxStringValueLength}");
                            return false;
                        }
                        else
                        {
                            result.warnings.Add($"String value for '{kvp.Key}' exceeds recommended length");
                        }
                    }
                }

                // Check for supported types
                if (!IsSupportedType(kvp.Value))
                {
                    result.warnings.Add($"Parameter '{kvp.Key}' has unsupported type: {kvp.Value.GetType().Name}");
                }
            }

            return true;
        }

        private bool ValidateAgainstSchema(string eventName, Dictionary<string, object> parameters, ValidationResult result)
        {
            var schema = schemaDict[eventName];

            // Check required parameters
            foreach (var requiredParam in schema.requiredParameters)
            {
                if (!parameters.ContainsKey(requiredParam))
                {
                    result.isValid = false;
                    result.errors.Add($"Required parameter '{requiredParam}' is missing for event '{eventName}'");
                    return false;
                }
            }

            // Check parameter types
            foreach (var kvp in parameters)
            {
                if (schema.parameterTypes.TryGetValue(kvp.Key, out Type expectedType))
                {
                    if (kvp.Value != null && kvp.Value.GetType() != expectedType)
                    {
                        result.warnings.Add($"Parameter '{kvp.Key}' has incorrect type. Expected {expectedType.Name}, got {kvp.Value.GetType().Name}");
                    }
                }
            }

            return true;
        }

        #endregion

        #region PII Detection

        private bool DetectPII(Dictionary<string, object> parameters, ValidationResult result)
        {
            bool foundPII = false;

            foreach (var kvp in parameters)
            {
                if (kvp.Value is string strValue)
                {
                    if (EmailRegex.IsMatch(strValue))
                    {
                        result.piiDetected.Add($"Email address in '{kvp.Key}'");
                        foundPII = true;
                    }

                    if (PhoneRegex.IsMatch(strValue))
                    {
                        result.piiDetected.Add($"Phone number in '{kvp.Key}'");
                        foundPII = true;
                    }

                    if (CreditCardRegex.IsMatch(strValue))
                    {
                        result.piiDetected.Add($"Credit card number in '{kvp.Key}'");
                        foundPII = true;
                    }

                    if (SSNRegex.IsMatch(strValue))
                    {
                        result.piiDetected.Add($"SSN in '{kvp.Key}'");
                        foundPII = true;
                    }
                }
            }

            if (foundPII)
            {
                result.errors.Add("Personally Identifiable Information (PII) detected");
            }

            return foundPII;
        }

        #endregion

        #region Sanitization

        /// <summary>
        /// Sanitize event parameters
        /// </summary>
        public Dictionary<string, object> SanitizeParameters(Dictionary<string, object> parameters)
        {
            if (!autoSanitize || parameters == null)
            {
                return parameters;
            }

            var sanitized = new Dictionary<string, object>();

            foreach (var kvp in parameters)
            {
                string key = SanitizeKey(kvp.Key);
                object value = SanitizeValue(kvp.Value);

                sanitized[key] = value;
            }

            return sanitized;
        }

        private string SanitizeKey(string key)
        {
            // Remove invalid characters
            key = Regex.Replace(key, @"[^a-zA-Z0-9_]", "_");
            
            // Truncate if too long
            if (key.Length > maxParameterKeyLength)
            {
                key = key.Substring(0, maxParameterKeyLength);
            }

            return key;
        }

        private object SanitizeValue(object value)
        {
            if (value is string strValue)
            {
                // Truncate long strings
                if (strValue.Length > maxStringValueLength)
                {
                    strValue = strValue.Substring(0, maxStringValueLength);
                }

                // Remove PII if detected
                if (detectPII)
                {
                    strValue = EmailRegex.Replace(strValue, "[EMAIL]");
                    strValue = PhoneRegex.Replace(strValue, "[PHONE]");
                    strValue = CreditCardRegex.Replace(strValue, "[CARD]");
                    strValue = SSNRegex.Replace(strValue, "[SSN]");
                }

                return strValue;
            }

            return value;
        }

        #endregion

        #region Schema Definition

        /// <summary>
        /// Add an event schema for validation
        /// </summary>
        public void AddEventSchema(string eventName, List<string> requiredParams, Dictionary<string, Type> paramTypes = null)
        {
            var schema = new EventSchema
            {
                eventName = eventName,
                requiredParameters = requiredParams,
                parameterTypes = paramTypes ?? new Dictionary<string, Type>()
            };

            schemaDict[eventName] = schema;
        }

        #endregion

        #region Utility

        private bool IsSupportedType(object value)
        {
            return value is string || 
                   value is int || 
                   value is long || 
                   value is float || 
                   value is double || 
                   value is bool;
        }

        #endregion

        #region Data Classes

        public class ValidationResult
        {
            public bool isValid = true;
            public List<string> errors = new List<string>();
            public List<string> warnings = new List<string>();
            public List<string> piiDetected = new List<string>();

            public void LogResults(string eventName)
            {
                if (!isValid)
                {
                    Debug.LogError($"[Validator] Event '{eventName}' validation failed:
{string.Join("
", errors)}");
                }

                if (warnings.Count > 0)
                {
                    Debug.LogWarning($"[Validator] Event '{eventName}' warnings:
{string.Join("
", warnings)}");
                }

                if (piiDetected.Count > 0)
                {
                    Debug.LogError($"[Validator] PII detected in event '{eventName}':
{string.Join("
", piiDetected)}");
                }
            }
        }

        [Serializable]
        public class EventSchema
        {
            public string eventName;
            public List<string> requiredParameters = new List<string>();
            public Dictionary<string, Type> parameterTypes = new Dictionary<string, Type>();
        }

        #endregion
    }
}