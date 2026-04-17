from google import genai
from google.genai import types
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

# --- Nástroj ---

tools = [
    {
        "name": "add",
        "description": "Sečte dvě čísla a vrátí výsledek.",
        "parameters": {
            "type": "object",
            "properties": {
                "a": {"type": "number", "description": "První číslo"},
                "b": {"type": "number", "description": "Druhé číslo"},
            },
            "required": ["a", "b"],
        },
    }
]

def add(a: float, b: float) -> dict:
    return {"result": a + b}

# --- Krok 1: Gemini dostane otázku a rozhodne zavolat nástroj ---

gemini_tools = types.Tool(function_declarations=tools)
config = types.GenerateContentConfig(tools=[gemini_tools])

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Kolik je 555 + 111?",
    config=config,
)

function_call = response.candidates[0].content.parts[0].function_call
print(f"Gemini volá nástroj: {function_call.name}({dict(function_call.args)})")

# --- Krok 2: Spustíme nástroj a výsledek vrátíme Gemini ---

tool_result = add(**function_call.args)
print(f"Výsledek nástroje: {tool_result}")

final_response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=[
        types.Content(role="user", parts=[types.Part(text="Kolik je 555 + 111?")]),
        types.Content(role="model", parts=[types.Part(function_call=function_call)]),
        types.Content(role="tool", parts=[types.Part(
            function_response=types.FunctionResponse(name=function_call.name, response=tool_result)
        )]),
    ],
    config=config,
)

print("\n--- Odpověď ---")
print(final_response.text)
