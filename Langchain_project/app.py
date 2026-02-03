
"""
Math Solver Agent Application with Middleware and Formatting
"""

import os
import logging
from dotenv import load_dotenv
import gradio as gr
from langchain_google_genai import ChatGoogleGenerativeAI
from chains.classifier import build_classifier
from chains.solver_agent import build_solver_agent
from middleware import ResponseFormatter, SolverMiddleware
from chains.verifier import MathPostProcessor

load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize components
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0
)

# Build chains
classifier = build_classifier(llm)
solver_agent = build_solver_agent(llm)

# Initialize middleware and formatter
middleware = SolverMiddleware(enable_logging=True)
formatter = ResponseFormatter()


def solve_math(question: str) -> str:
    """
    Solve a math problem using the agent pipeline with middleware.
    
    Args:
        question: The math question to solve
        
    Returns:
        Formatted markdown response
    """
    try:
        # Step 1: Validate input using middleware
        is_valid, normalized_question, error_msg = middleware.validate_input(question)
        
        if not is_valid:
            return formatter.format_full_response(
                question=question,
                question_type="Invalid Input",
                solution="Input validation failed"
            )
        
        # Step 2: Classify the question
        try:
            question_type = classifier.run(normalized_question)
        except Exception as e:
            question_type = "Unknown Type"
            logger.warning(f"Classification failed: {str(e)}")
        
        # Step 3: Solve using agent
        try:
            solution = solver_agent.run(normalized_question)
            solution = middleware.process_response(solution)
            if isinstance(solution, dict):
                solution = solution.get("content", str(solution))
        except Exception as e:
            solution = middleware.handle_error(e, "solve_math - solver_agent")
            logger.error(f"Solver agent failed: {str(e)}")
        
        # Step 4: Format complete response
        formatted_response = MathPostProcessor.build_response(
            question=normalized_question,
            question_type=question_type,
            solution=solution
        )
        
        return formatted_response
        
    except Exception as e:
        error_msg = middleware.handle_error(e, "solve_math")
        logger.error(f"Unexpected error in solve_math: {str(e)}")
        return error_msg


def get_stats() -> str:
    """Get middleware statistics."""
    stats = middleware.get_stats()
    return f"""
## Statistics
- Total Requests: {stats['total_requests']}
- Total Errors: {stats['total_errors']}
- Error Rate: {stats['error_rate']:.2%}
"""


# Create Gradio interface
with gr.Blocks(title="Math Solver Agent") as interface:
    gr.Markdown("""
    # 🧮 Math Solver Agent
    
    Enter a math question and get a detailed and step-by-step solution.
    
    **Supported:** Algebra, Calculus, Geometry, and more
    """)
    
    with gr.Row():
        with gr.Column(scale=2):
            question_input = gr.Textbox(
                label="Math Question",
                placeholder="Enter your math question here...",
                lines=4,
                info="Be specific and include all relevant information"
            )
            solve_button = gr.Button("Solve", variant="primary", scale=1)
        
        with gr.Column(scale=1):
            clear_button = gr.Button("Clear")
    
    output = gr.Markdown(label="Solution")
    
    with gr.Accordion("Statistics", open=False):
        stats_output = gr.Markdown()
    
    # Button interactions
    solve_button.click(
        fn=solve_math,
        inputs=[question_input],
        outputs=[output]
    ).then(
        fn=get_stats,
        outputs=[stats_output]
    )
    
    clear_button.click(
        fn=lambda: ("", ""),
        outputs=[question_input, output]
    )
    
    # Example questions
    gr.Examples(
        examples=[
            "Solve: 2x + 5 = 13",
            "Find the derivative of f(x) = x³ + 2x²",
            "What is the area of a circle with radius 5?",
        ],
        inputs=[question_input],
        outputs=[output],
        fn=solve_math,
        cache_examples=False,
    )


if __name__ == "__main__":
    logger.info("Starting Math Solver Agent")
    interface.launch(share=False)
