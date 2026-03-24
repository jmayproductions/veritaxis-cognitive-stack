using UnityEngine;
using System;
using System.Text.RegularExpressions;

namespace Security.Management
{
    /// <summary>
    /// Input validation and sanitization system
    /// Prevents injection attacks and malicious input
    /// </summary>
    public static class InputValidator
    {
        private static readonly Regex alphanumericRegex = new Regex(@"^[a-zA-Z0-9]+$");
        private static readonly Regex emailRegex = new Regex(@"^[^@\s]+@[^@\s]+\.[^@\s]+$");
        private static readonly Regex urlRegex = new Regex(@"^https?://[^\s]+$");
        
        private const int MaxInputLength = 1000;
        private const int MaxNameLength = 50;

        public static bool ValidateUsername(string username, out string error)
        {
            error = null;

            if (string.IsNullOrEmpty(username))
            {
                error = "Username cannot be empty";
                return false;
            }

            if (username.Length < 3 || username.Length > MaxNameLength)
            {
                error = $"Username must be between 3 and {MaxNameLength} characters";
                return false;
            }

            if (!alphanumericRegex.IsMatch(username))
            {
                error = "Username must contain only letters and numbers";
                return false;
            }

            return true;
        }

        public static bool ValidateEmail(string email, out string error)
        {
            error = null;

            if (string.IsNullOrEmpty(email))
            {
                error = "Email cannot be empty";
                return false;
            }

            if (!emailRegex.IsMatch(email))
            {
                error = "Invalid email format";
                return false;
            }

            return true;
        }

        public static bool ValidatePassword(string password, out string error)
        {
            error = null;

            if (string.IsNullOrEmpty(password))
            {
                error = "Password cannot be empty";
                return false;
            }

            if (password.Length < 8)
            {
                error = "Password must be at least 8 characters";
                return false;
            }

            bool hasUpper = false;
            bool hasLower = false;
            bool hasDigit = false;

            foreach (char c in password)
            {
                if (char.IsUpper(c)) hasUpper = true;
                if (char.IsLower(c)) hasLower = true;
                if (char.IsDigit(c)) hasDigit = true;
            }

            if (!hasUpper || !hasLower || !hasDigit)
            {
                error = "Password must contain uppercase, lowercase, and digit";
                return false;
            }

            return true;
        }

        public static string SanitizeInput(string input)
        {
            if (string.IsNullOrEmpty(input))
            {
                return string.Empty;
            }

            // Limit length
            if (input.Length > MaxInputLength)
            {
                input = input.Substring(0, MaxInputLength);
            }

            // Remove dangerous characters
            input = input.Replace("<", "");
            input = input.Replace(">", "");
            input = input.Replace("'", "");
            input = input.Replace("\"", "");
            input = input.Replace("\\", "");

            return input.Trim();
        }

        public static bool ValidateNumericInput(string input, out float value)
        {
            return float.TryParse(input, out value);
        }

        public static bool ValidateIntegerInput(string input, out int value)
        {
            return int.TryParse(input, out value);
        }

        public static bool ValidateURL(string url, out string error)
        {
            error = null;

            if (string.IsNullOrEmpty(url))
            {
                error = "URL cannot be empty";
                return false;
            }

            if (!urlRegex.IsMatch(url))
            {
                error = "Invalid URL format";
                return false;
            }

            return true;
        }

        public static bool IsAlphanumeric(string input)
        {
            return alphanumericRegex.IsMatch(input);
        }

        public static string RemoveSpecialCharacters(string input)
        {
            return Regex.Replace(input, "[^a-zA-Z0-9 ]", "");
        }
    }
}
