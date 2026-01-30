from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()

client = OpenAI()

resp = client.responses.create(
    model="gpt-4o-mini",
    input="Solve 3x + 6 = 0"
)

print(resp.output_text)
