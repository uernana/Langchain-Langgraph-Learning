## 1. High-level architecture

```
User (Web / API)
      |
      v
Math Query Router (LangChain)
      |
      ├── Problem Classifier Chain
      |
      ├── Math Agent (ReAct / Tool-calling)
      |       ├── SymPy Tool (symbolic math)
      |       ├── NumPy Tool (numerical)
      |       ├── Wolfram API (optional)
      |       ├── Python Tool
      |
      ├── Step Verifier Chain
      |
      └── Explanation Formatter Chain
      |
      v
Final Answer (Steps + Result)
```

---

## 2. Tech stack (recommended)

| Component   | Choice                                 |
| ----------- | -------------------------------------- |
| LLM         | GPT-4 / GPT-4o / Claude (tool calling) |
| Framework   | **LangChain**                          |
| Math Engine | **SymPy**, NumPy                       |
| UI          | **Gradio** or FastAPI                  |
| Memory      | LangChain Memory                       |
| Deployment  | Local / Docker / Cloud                 |

---

## 3. Project structure

```
math_solver/
├── app.py                  # Entry point (Gradio / FastAPI)
├── chains/
│   ├── classifier.py       # Problem type detection
│   ├── solver_agent.py     # Math agent with tools
│   ├── verifier.py         # Result validation
│   └── formatter.py        # Clean explanations
├── tools/
│   ├── sympy_tool.py
│   ├── numpy_tool.py
│   └── python_tool.py
├── prompts/
│   ├── classifier.txt
│   ├── solver.txt
│   └── verifier.txt
├── requirements.txt
└── README.md
```

---
## 4. How to run
```
cd your-project-directory
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
---
