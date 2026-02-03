
from langgraph.prebuilt import create_react_agent
from tools.sympy_tool import sympy_tool
from tools.python_tool import python_tool
from langchain_core.prompts import ChatPromptTemplate
from pathlib import Path

def load_prompt():
    """Load solver prompt from file"""
    prompt_path = Path("prompts/solver.txt")
    if prompt_path.exists():
        return prompt_path.read_text()
    # Fallback prompt if file doesn't exist
    return """You are a mathematical problem solver (algebra, calculus, geometry). Solve the problem step by step using the available tools.

Available tools:
- SymPy Solver: For symbolic math and equation solving
- Python REPL: For numerical calculations and general computation

Analyze the problem carefully and choose the appropriate tool(s) to solve it."""

def build_solver_agent(llm):
    """Build a ReAct agent for solving math problems)"""
    tools = [sympy_tool, python_tool]
    
    # Create the agent using LangGraph's prebuilt create_react_agent
    agent = create_react_agent(
        model=llm,
        tools=tools,
        prompt=load_prompt()
    )
    
    # Wrap the agent to provide .run() method for backward compatibility
    class AgentWrapper:
        def __init__(self, agent):
            self.agent = agent
        
        def run(self, input_text):
            """Run the agent with the given input"""
            result = self.agent.invoke({"messages": [("user", input_text)]})
            # Extract the final message content
            messages = result.get("messages", [])
            if messages:
                return messages[-1].content
            return "No response generated"
        
        def invoke(self, *args, **kwargs):
            """Direct invoke method"""
            return self.agent.invoke(*args, **kwargs)
    
    return AgentWrapper(agent)
