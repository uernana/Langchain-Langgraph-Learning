from langchain_core.tools import tool
from io import StringIO
import sys

@tool
def python_tool(code: str) -> str:
    """
    Execute Python code for numerical calculations and return the result.
    
    Use this tool to perform calculations, evaluate expressions, or run Python code.
    The code can use common libraries like math, numpy, etc.
    
    Args:
        code: A string containing valid Python code to execute
        
    Returns:
        The output or result of the executed code as a string
    """
    try:
        # Create a local namespace for execution
        local_vars = {}
        global_vars = {
            '__builtins__': __builtins__,
            'math': __import__('math'),
            'numpy': __import__('numpy'),
            'np': __import__('numpy'),
        }
        
        # Capture stdout
        old_stdout = sys.stdout
        sys.stdout = captured_output = StringIO()
        
        try:
            # Try to eval first (for expressions)
            result = eval(code, global_vars, local_vars)
            output = captured_output.getvalue()
            
            if output:
                return output + (str(result) if result is not None else "")
            elif result is not None:
                return str(result)
            else:
                return "Code executed successfully with no output"
                
        except SyntaxError:
            # If eval fails, use exec (for statements)
            exec(code, global_vars, local_vars)
            output = captured_output.getvalue()
            
            if output:
                return output
            else:
                # Try to return the last assigned variable if no print output
                if local_vars:
                    last_var = list(local_vars.values())[-1]
                    return str(last_var)
                return "Code executed successfully with no output"
                
    except Exception as e:
        return f"Error executing Python code: {type(e).__name__}: {str(e)}"
        
    finally:
        # Restore stdout
        sys.stdout = old_stdout
