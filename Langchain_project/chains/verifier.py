from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from pathlib import Path

def load_prompt():
    return Path("prompts/verifier.txt").read_text()

def build_verifier(llm):
    prompt = PromptTemplate(
        input_variables=["question", "answer"],
        template=load_prompt()
    )
    
    # Use LCEL (LangChain Expression Language)
    chain = prompt | llm | StrOutputParser()
    
    # Wrapper class to maintain backward compatibility with .run()
    class ChainWrapper:
        def __init__(self, chain):
            self.chain = chain

        def run(self, *args, **kwargs):
            """
            Supports:
            - run(question, answer)
            - run(question=..., answer=...)
            - run({"question": ..., "answer": ...})
            """
            # Case 1: run({"question": ..., "answer": ...})
            if len(args) == 1 and isinstance(args[0], dict):
                return self.chain.invoke(args[0])

            # Case 2: run(question, answer)
            if len(args) == 2:
                question, answer = args
                return self.chain.invoke({
                    "question": question,
                    "answer": answer
                })

            # Case 3: run(question=..., answer=...)
            if "question" in kwargs and "answer" in kwargs:
                return self.chain.invoke(kwargs)

            raise TypeError(
                "run() expects (question, answer), "
                "or keyword args, or a dict"
            )

        def invoke(self, input_dict):
            return self.chain.invoke(input_dict)

    # --- FIX: Return the wrapper instance ---
    return ChainWrapper(chain)