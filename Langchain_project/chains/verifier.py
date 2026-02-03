import re
from datetime import datetime

class LatexValidator:
    """
    Validates LaTeX expressions for common structural errors.
    """

    INVALID_PATTERNS = [
        r'\^frac',           # ^frac instead of \frac
        r'(?<!\\)frac',      # missing backslash
        r'(?<!\\)cdot',
        r'\$\$[^$]*$',       # unclosed $$
        r'\$[^$]*$',         # unclosed $
    ]

    @classmethod
    def validate(cls, text: str) -> list[str]:
        errors = []
        for pattern in cls.INVALID_PATTERNS:
            if re.search(pattern, text):
                errors.append(f"Invalid LaTeX pattern detected: {pattern}")
        return errors

class MathSanitizer:
    """
    Fixes common LaTeX mistakes produced by LLMs.
    """

    FIXES = {
        r'\^frac': r'\\frac',
        r'(?<!\\)frac': r'\\frac',
        r'(?<!\\)cdot': r'\\cdot',
    }

    @classmethod
    def sanitize(cls, text: str) -> str:
        for bad, good in cls.FIXES.items():
            text = re.sub(bad, good, text)
        return text

class MathPostProcessor:
    """
    End-to-end math response normalizer.
    """

    @staticmethod
    def wrap_equations(text: str) -> str:
        lines = text.splitlines()
        out = []

        eq_pattern = re.compile(
            r'^[\s\\]*(\\frac|x\s*=|[0-9a-zA-Z+\-*/=()^ ]+)$'
        )

        for line in lines:
            stripped = line.strip()
            if eq_pattern.match(stripped):
                out.append(f"\n$$\n{stripped}\n$$\n")
            else:
                out.append(line)

        return "\n".join(out)

    @classmethod
    def process(cls, solution: str) -> str:
        # Decode escaped newlines
        solution = solution.encode().decode("unicode_escape")

        # Fix LaTeX
        solution = MathSanitizer.sanitize(solution)

        # Wrap equations
        solution = cls.wrap_equations(solution)

        # Validate
        errors = LatexValidator.validate(solution)
        if errors:
            solution += "\n\n⚠️ **LaTeX Validation Warnings:**\n"
            for e in errors:
                solution += f"- {e}\n"

        return solution.strip()

    @staticmethod
    def build_response(question, qtype, solution) -> str:
        solution = MathPostProcessor.process(solution)

        return f"""# Math Problem Solution

## Problem
{question}

## Question Type
**Classification:** {qtype}

## Solution
{solution}

---
*Generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}*
"""