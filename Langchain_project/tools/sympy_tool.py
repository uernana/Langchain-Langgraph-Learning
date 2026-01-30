from sympy import symbols, solve, sympify
from langchain_core.tools import tool

@tool
def sympy_tool(expression: str):
    """
    Solve symbolic math equations using SymPy.
    
    Supports:
    - Expressions: "3*x + 6"
    - Equations:   "3*x + 6 = 0"
    """
    x = symbols("x")

    try:
        # Handle equations like "3*x + 6 = 0"
        if "=" in expression:
            left, right = expression.split("=")
            expr = sympify(left) - sympify(right)
        else:
            expr = sympify(expression)

        result = solve(expr, x)
        return result

    except Exception as e:
        return f"SymPy error: {type(e).__name__}: {str(e)}"
