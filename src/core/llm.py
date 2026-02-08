import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY")
)

def query_llm(messages):
    try:
        response = client.chat.completions.create(
            model=os.getenv("MODEL_NAME"),
            messages=messages,
            temperature=0.0, # Keep it deterministic for code generation
            stop=["Observation:"] # Stop it from hallucinating the tool output
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"LLM Error: {e}"