
import os
from dotenv import load_dotenv
import gradio as gr
from langchain_google_genai import ChatGoogleGenerativeAI
from chains.classifier import build_classifier
from chains.solver_agent import build_solver_agent
from chains.verifier import build_verifier

load_dotenv()

# Initialize Gemini model
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash-lite",
    temperature=0
)

# Build chains
classifier = build_classifier(llm)
solver_agent = build_solver_agent(llm)
verifier = build_verifier(llm)

def solve_math(question: str):
    # Step 1: Classify the question
    question_type = classifier.run(question)
    
    # Step 2: Solve using agent
    solution = solver_agent.run(question)
    
    # Step 3: Verify the solution
    verification = verifier.run(
        {"question": question, "answer": solution}
    )
    
    return {
        "Question Type": question_type,
        "Solution": solution,
        "Verification": verification
    }

# Gradio interface
interface = gr.Interface(
    fn=solve_math,
    inputs=gr.Textbox(label="Math Question"),
    outputs=gr.JSON(label="Result"),
    title="Math Solver Agent",
    description="Enter a math question and get a detailed solution."
)

if __name__ == "__main__":
    interface.launch()
