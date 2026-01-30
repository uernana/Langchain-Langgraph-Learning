
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from pathlib import Path

def load_prompt():
    return Path("prompts/classifier.txt").read_text()

def build_classifier(llm):
    prompt = PromptTemplate(
        input_variables=["question"],
        template=load_prompt()
    )
    
    # Use LCEL (LangChain Expression Language)
    chain = prompt | llm | StrOutputParser()
    
    # Wrapper class to maintain backward compatibility with .run()
    class ChainWrapper:
        def __init__(self, chain):
            self.chain = chain
        
        def run(self, question):
            return self.chain.invoke({"question": question})
        
        def invoke(self, input_dict):
            return self.chain.invoke(input_dict)
    
    return ChainWrapper(chain)
