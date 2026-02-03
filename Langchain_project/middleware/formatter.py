"""
ResponseFormatter: Handles formatting and cleaning of agent responses.
Converts raw outputs into human-readable markdown format.
"""

import re
import logging
from typing import Dict, List, Optional, Union
from datetime import datetime

logger = logging.getLogger(__name__)


class ResponseFormatter:
    """
    Format and clean responses from the math solver agent.
    Handles LaTeX equations, markdown formatting, and structured output.
    """
    
    def __init__(self):
        """Initialize the formatter with default settings."""
        self.step_pattern = re.compile(r'^(?:Step|step)\s+(\d+)[:\.\s]+(.+)$', re.MULTILINE)

    def _sanitize_math(self, text: str) -> str:
        """
        Fix common LaTeX mistakes produced by LLMs.
        """

        fixes = {
            r'\^frac': r'\\frac',
            r'(?<!\\)frac': r'\\frac',
            r'(?<!\\)cdot': r'\\cdot',
        }

        for bad, good in fixes.items():
            text = re.sub(bad, good, text)

        return text


    def _normalize_model_output(self, output) -> str:
        """
        Flatten LLM structured outputs into plain text.
        """
        if isinstance(output, str):
            return output

        if isinstance(output, list):
            parts = []
            for item in output:
                if isinstance(item, dict) and "text" in item:
                    parts.append(item["text"])
                elif isinstance(item, str):
                    parts.append(item)
            return "\n".join(parts)

        if isinstance(output, dict):
            return output.get("text", "")

        return str(output)


        
    def format_solution(self, text) -> str:
        # 1. Normalize structured output
        text = self._normalize_model_output(text)

        # 2. Decode escaped newlines
        text = text.encode("utf-8").decode("unicode_escape")

        # 3. Clean whitespace
        text = self._clean_whitespace(text)

        # 4. Fix LaTeX
        text = self._format_latex(text)

        # 5. Add final answer if missing
        if "final answer" not in text.lower():
            text += "\n\n### Final Answer\n\nSee steps above."

        return text

    
    def format_classification(self, text: str) -> str:
        """
        Format question classification output.
        
        Args:
            text: Raw classification text
            
        Returns:
            Formatted classification text
        """
        if not text or not isinstance(text, str):
            return "Unknown"
        
        text = text.strip()
        text = self._clean_whitespace(text)
        
        # Capitalize first letter
        if text:
            text = text[0].upper() + text[1:]
        
        return text
    
    def format_full_response(
        self,
        question: str,
        question_type: str,
        solution: str
    ) -> str:
        """
        Combine all components into a single human-readable markdown response.
        
        Args:
            question: Original math question
            question_type: Classified question type
            solution: Solution text
    
            
        Returns:
            Complete formatted response in markdown
        """
        # Format each component
        formatted_type = self.format_classification(question_type)
        formatted_solution = self.format_solution(solution)
        
        # Build the complete response
        response = f"""# Math Problem Solution

## Problem
{question}

## Question Type
**Classification:** {formatted_type}

## Solution
{formatted_solution}

---
*Generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}*
"""
        
        return response
    
    def format_full_response_dict(
        self,
        response_dict: Dict[str, str]
    ) -> str:
        """
        Format a response dictionary into markdown.
        
        Args:
            response_dict: Dictionary with keys: question, question_type, solution
            
        Returns:
            Formatted markdown response
        """
        return self.format_full_response(
            question=response_dict.get("question", "Unknown"),
            question_type=response_dict.get("question_type", "Unknown"),
            solution=response_dict.get("solution", "No solution")
        )
    
    def _clean_whitespace(self, text: str) -> str:
        """Remove excessive whitespace while preserving structure."""
        # Remove trailing whitespace from each line
        lines = [line.rstrip() for line in text.split('\n')]
        # Remove excessive blank lines (max 2 consecutive)
        cleaned = []
        blank_count = 0
        for line in lines:
            if not line.strip():
                blank_count += 1
                if blank_count <= 2:
                    cleaned.append(line)
            else:
                blank_count = 0
                cleaned.append(line)
        
        return '\n'.join(cleaned).strip()

    def _repair_common_latex_errors(self, text: str) -> str:
        fixes = {
            r'\\fracd': r'\\frac{d}',
            r'fracd': r'\\frac{d}',
            r'cdot': r'\\cdot',
            r'\$\$\$+': r'$$',
        }

        for bad, good in fixes.items():
            text = re.sub(bad, good, text)

        return text

    
    def _format_latex(self, text: str) -> str:
        # Fix common malformed LaTeX tokens
        replacements = {
            r'fracd': r'\\frac{d}',
            r'\\fracd': r'\\frac{d}',
            r'cdot': r'\\cdot',
        }

        for bad, good in replacements.items():
            text = re.sub(bad, good, text)

        # Normalize $$$, $ $ $, etc → $$
        text = re.sub(r'\${3,}', '$$', text)
        text = re.sub(r'\$\s+\$', '$$', text)

        # Ensure boxed answers are in display math
        text = re.sub(
            r'\\boxed\{([^}]+)\}',
            r'\n\n$$\\boxed{\1}$$\n\n',
            text
        )

        # Normalize display math spacing
        text = re.sub(
            r'\$\$(.*?)\$\$',
            r'\n\n$$\1$$\n\n',
            text,
            flags=re.S
        )

        return text.strip()



    def _extract_steps(self, text: str) -> List[tuple]:
        """
        Extract numbered steps from solution text.
        
        Returns:
            List of (step_number, step_text) tuples
        """
        matches = self.step_pattern.findall(text)
        return [(int(num), content) for num, content in matches]
    
    def _reorganize_steps(self, text: str, steps: List[tuple]) -> str:
        """
        Reorganize text to highlight steps in a structured format.
        
        Args:
            text: Original text
            steps: Extracted steps
            
        Returns:
            Reorganized text with clear step structure
        """
        if not steps:
            return text
        
        # Remove the original steps from text
        text_without_steps = self.step_pattern.sub('', text).strip()
        
        # Rebuild with proper formatting
        formatted_steps = "\n".join(
            f"**Step {num}:** {content}\n"
            for num, content in steps
        )
        
        # Combine
        result = f"## Steps\n\n{formatted_steps}"
        
        if text_without_steps:
            result += f"\n\n{text_without_steps}"
        
        return result
    
    def escape_special_chars(self, text: str) -> str:
        """
        Escape special markdown characters where needed.
        
        Args:
            text: Text to escape
            
        Returns:
            Escaped text
        """
        # Don't escape in code blocks or LaTeX
        # This is a basic implementation
        special_chars = ['*', '_', '`', '[', ']']
        for char in special_chars:
            # Only escape if not part of markdown syntax
            text = text.replace(f'{char}{char}', f'\\{char}\\{char}')
        return text
    
    def validate_output(self, text: str) -> bool:
        """
        Validate that output is reasonable.
        
        Args:
            text: Text to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not text or not isinstance(text, str):
            return False
        if len(text.strip()) == 0:
            return False
        return True
