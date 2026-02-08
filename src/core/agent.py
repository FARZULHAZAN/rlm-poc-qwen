import re
from src.core.llm import query_llm
from src.core.tools import DatabaseTools

SYSTEM_PROMPT = """
You are an intelligent RLM (Recursive Language Model) Agent.
You have access to a SQLite database containing the user's document.

TOOLS AVAILABLE:
1. `search("keyword")`: Finds chunks containing keywords. Supports AND/OR/NOT.
   - Example: `search("budget AND 2024")`
   - Returns: A list of Chunk IDs and snippets.
2. `read_chunk(id)`: Reads the full text of a chunk.
   - Example: `read_chunk(12)`
   - Use this to verify details after searching.

INSTRUCTIONS:
1. Analyse the user's question.
2. Formulate a search query using python code `print(tools.search("..."))`.
3. Analyze the search results.
4. Read specific chunks if needed using `print(tools.read_chunk(id))`.
5. Synthesize the final answer.
6. If you found the answer, output: "FINAL ANSWER: <your answer>"

IMPORTANT:
- You must write Python code inside ```python blocks.
- I will execute the code and give you the "Observation".
"""

def run_agent(question, session_db_path, max_steps=5): # <--- Accepts db_path
    tools = DatabaseTools(session_db_path)
    history = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Question: {question}"}
    ]
    
    logs = []
    local_scope = {"tools": tools}
    for step in range(max_steps):
        # 1. Think
        response = query_llm(history)
        history.append({"role": "assistant", "content": response})
        logs.append(f"🤖 **Step {step+1}:**\n{response}")

        if "FINAL ANSWER:" in response:
            return response.split("FINAL ANSWER:")[-1].strip(), logs

        # 2. Act (Execute Code)
        if "```python" in response:
            try:
                code_block = response.split("```python")[1].split("```")[0].strip()
                
                # Capture output
                # We define 'tools' in the local scope so the LLM can use it
                local_scope = {"tools": tools}
                captured_output = []
                
                # Mock print function to capture output
                def mock_print(*args):
                    captured_output.append(" ".join(map(str, args)))
                
                local_scope["print"] = mock_print
                
                exec(code_block, {}, local_scope)
                
                tool_output = "\n".join(captured_output) if captured_output else "No output."
                
                observation = f"Observation:\n{tool_output}"
                history.append({"role": "user", "content": observation})
                logs.append(f"⚙️ **Tool Output:**\n```\n{tool_output}\n```")
                
            except Exception as e:
                history.append({"role": "user", "content": f"Observation: Python Error: {e}"})
                logs.append(f"❌ **Error:** {e}")

    return "I couldn't find the answer after 5 attempts.", logs