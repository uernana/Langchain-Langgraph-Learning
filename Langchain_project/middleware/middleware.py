"""
SolverMiddleware: Handles input validation and output processing.
Manages error handling, logging, and response normalization.
"""

import logging
import re
from typing import Dict, Any, Optional, Union

logger = logging.getLogger(__name__)


class SolverMiddleware:
    """
    Middleware for processing inputs and outputs of the math solver agent.
    Provides validation, normalization, and error handling.
    """

    def __init__(self, enable_logging: bool = True):
        """
        Initialize middleware.

        Args:
            enable_logging: Whether to enable debug logging
        """
        self.enable_logging = enable_logging
        self.request_count = 0
        self.error_count = 0

        if self.enable_logging:
            logging.basicConfig(
                level=logging.INFO,
                format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )

    def validate_input(self, question: str) -> tuple[bool, str, Optional[str]]:
        """
        Validate and normalize math question input.

        Args:
            question: The math question to validate

        Returns:
            Tuple of (is_valid, normalized_question, error_message)
            - is_valid: True if question is valid
            - normalized_question: Cleaned and normalized question
            - error_message: Error message if invalid, None otherwise
        """
        self.request_count += 1

        # Check if question is provided
        if not question or not isinstance(question, str):
            error = "Question must be a non-empty string."
            self._log_error(error)
            return False, "", error

        # Normalize whitespace
        normalized = self._normalize_text(question)

        # Check minimum length
        if len(normalized) < 5:
            error = "Question is too short. Please provide more details."
            self._log_error(error)
            return False, "", error

        # Check maximum length (prevent DOS)
        if len(normalized) > 5000:
            error = "Question is too long. Please keep it under 5000 characters."
            self._log_error(error)
            return False, "", error

        # Check for mathematical content
        if not self._has_mathematical_content(normalized):
            error = "Question doesn't appear to contain mathematical content."
            self._log_warning(error)
            # Still allow it to proceed with warning

        self._log_info(f"Input validated: {normalized[:100]}...")
        return True, normalized, None

    def process_response(self, raw_response: Union[str, Dict]) -> Dict[str, Any]:
        """
        Process and clean raw response from agent.

        Args:
            raw_response: Raw response (string or dict)

        Returns:
            Processed response dictionary
        """
        try:
            # Handle different response types
            if isinstance(raw_response, dict):
                response = raw_response.copy()
            elif isinstance(raw_response, str):
                response = {"content": raw_response}
            else:
                response = {"content": str(raw_response)}

            # Clean content
            for key in list(response.keys()):
                if isinstance(response[key], str):
                    response[key] = self._clean_content(response[key])

            self._log_info("Response processed successfully")
            return response

        except Exception as e:
            self._log_error(f"Error processing response: {str(e)}")
            return {
                "content": "Error processing response",
                "error": str(e)
            }

    def handle_error(self, error: Exception, context: str = "") -> str:
        """
        Handle exceptions gracefully.

        Args:
            error: The exception that occurred
            context: Additional context about the error

        Returns:
            User-friendly error message
        """
        self.error_count += 1
        error_type = type(error).__name__
        error_msg = str(error)

        self._log_error(f"{error_type} in {context}: {error_msg}")

        # Generate user-friendly messages based on error type
        if isinstance(error, ImportError):
            return (
                "⚠️ **Error:** Missing required module. "
                "Please install dependencies: pip install -r requirements.txt"
            )
        elif isinstance(error, ValueError):
            return f"⚠️ **Error:** Invalid input - {error_msg}"
        elif isinstance(error, TimeoutError):
            return "⚠️ **Error:** Request timed out. Please try again."
        elif isinstance(error, RuntimeError):
            return f"⚠️ **Error:** {error_msg}"
        else:
            return (
                f"⚠️ **Error:** An unexpected error occurred. "
                f"Please try a different question or check logs."
            )

    def _normalize_text(self, text: str) -> str:
        """
        Normalize text: remove extra whitespace, fix formatting.

        Args:
            text: Text to normalize

        Returns:
            Normalized text
        """
        # Remove leading/trailing whitespace
        text = text.strip()

        # Replace multiple spaces with single space
        text = re.sub(r'\s+', ' ', text)

        # Replace common unicode quotes with standard quotes
        text = text.replace('“', '"').replace('”', '"')
        text = text.replace('‘', "'").replace('’', "'")

        return text

    def _clean_content(self, content: str) -> str:
        """
        Clean content: remove artifacts, fix formatting.

        Args:
            content: Content to clean

        Returns:
            Cleaned content
        """
        if not isinstance(content, str):
            return str(content)

        # Remove common artifacts from LLM outputs
        content = content.strip()

        # Remove excessive line breaks
        content = re.sub(r'\n{3,}', '\n\n', content)

        # Remove markdown code block markers if present
        if content.startswith('```') and content.endswith('```'):
            content = content[3:-3].strip()

        # Remove language identifier if present (basic heuristic)
        lines = content.split('\n')
        if lines and lines[0].startswith(('python', 'java', 'javascript', 'c++')):
            lines = lines[1:]
        content = '\n'.join(lines)

        # Remove duplicate "Step X:" prefixes
        lines = content.split('\n')
        seen_steps = set()
        cleaned_lines = []
        for line in lines:
            step_match = re.match(r'^(Step\s+\d+:.*)', line)
            if step_match:
                step_key = step_match.group(1).split(':')[0]
                if step_key not in seen_steps:
                    seen_steps.add(step_key)
                    cleaned_lines.append(line)
            else:
                cleaned_lines.append(line)

        content = '\n'.join(cleaned_lines)
        return content.strip()

    def _has_mathematical_content(self, text: str) -> bool:
        """
        Check if text contains mathematical content.

        Args:
            text: Text to check

        Returns:
            True if mathematical content detected
        """
        # Look for common math indicators
        math_indicators = [
            r'\d+',  # Numbers
            r'[x-z](?:\s*[=+\-*/<>]|\^|\[|\()',  # Variables (rough heuristic)
            r'(?:solve|find|calculate|equation|formula|integral|derivative)',
            r'(?:sin|cos|tan|log|sqrt|∑|∫|√|π)',
            r'[=+\-*/^()]',  # Math operators
        ]

        for pattern in math_indicators:
            if re.search(pattern, text, re.IGNORECASE):
                return True

        return False

    def _log_info(self, message: str):
        """Log info level message."""
        if self.enable_logging:
            logger.info(message)

    def _log_error(self, message: str):
        """Log error level message."""
        if self.enable_logging:
            logger.error(message)

    def _log_warning(self, message: str):
        """Log warning level message."""
        if self.enable_logging:
            logger.warning(message)

    def get_stats(self) -> Dict[str, int]:
        """
        Get middleware statistics.

        Returns:
            Dictionary with request and error counts
        """
        return {
            "total_requests": self.request_count,
            "total_errors": self.error_count,
            "error_rate": (
                self.error_count / self.request_count
                if self.request_count > 0 else 0
            ),
        }

    def reset_stats(self):
        """Reset statistics counters."""
        self.request_count = 0
        self.error_count = 0