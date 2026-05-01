import json
import os
import logging
from datetime import date, datetime
from dotenv import load_dotenv
from groq import Groq
from tavily import TavilyClient

# ─────────────────────────────
# LOAD ENV
# ─────────────────────────────
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("❌ GROQ_API_KEY missing in .env file")

if not TAVILY_API_KEY:
    raise ValueError("❌ TAVILY_API_KEY missing in .env file")

client = Groq(api_key=GROQ_API_KEY)
tavily = TavilyClient(api_key=TAVILY_API_KEY)

# ─────────────────────────────
# LOGGING
# ─────────────────────────────
logging.basicConfig(
    filename="agent.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ─────────────────────────────
# TOOLS
# ─────────────────────────────

def get_current_date():
    return date.today().strftime("%Y-%m-%d")


def calculate_revenue(units, price):
    try:
        return f"Revenue: ${float(units) * float(price):,.2f}"
    except:
        return "Invalid numbers"


def save_advice(topic, advice):
    with open("advice_log.txt", "a", encoding="utf-8") as f:
        f.write(f"\n[{datetime.now()}] {topic}\n{advice}\n{'-'*40}\n")
    return "Saved"


def summarize_text(text):
    return text[:150] + "..." if len(text) > 150 else text


def web_search(query):
    try:
        result = tavily.search(query=query, max_results=3)
        return json.dumps(result["results"], indent=2)
    except Exception as e:
        return f"Search error: {str(e)}"


# ─────────────────────────────
# TOOL SCHEMA
# ─────────────────────────────

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_current_date",
            "description": "Get today's date",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_revenue",
            "description": "Calculate revenue",
            "parameters": {
                "type": "object",
                "properties": {
                    "units": {"type": "number"},
                    "price": {"type": "number"}
                },
                "required": ["units", "price"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "save_advice",
            "description": "Save advice to file",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {"type": "string"},
                    "advice": {"type": "string"}
                },
                "required": ["topic", "advice"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "summarize_text",
            "description": "Summarize long text",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string"}
                },
                "required": ["text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Search the web for real-time information",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"}
                },
                "required": ["query"]
            }
        }
    }
]

# ─────────────────────────────
# TOOL RUNNER
# ─────────────────────────────

def run_tool(name, args):
    if name == "get_current_date":
        return get_current_date()

    if name == "calculate_revenue":
        return calculate_revenue(args.get("units", 0), args.get("price", 0))

    if name == "save_advice":
        return save_advice(args.get("topic", ""), args.get("advice", ""))

    if name == "summarize_text":
        return summarize_text(args.get("text", ""))

    if name == "web_search":
        return web_search(args.get("query", ""))

    return "Unknown tool"


# ─────────────────────────────
# SYSTEM PROMPT
# ─────────────────────────────

SYSTEM_PROMPT = """
You are an intelligent AI assistant.

Rules:
- Use tools when needed
- Be concise but helpful
- Always format answers clearly
- If calculation is needed, ALWAYS use calculate_revenue tool
- If user asks to save something, ALWAYS use save_advice tool
- If question needs current or real-world info, ALWAYS use web_search
- Do not guess facts when unsure
"""


# ─────────────────────────────
# MEMORY CONTROL
# ─────────────────────────────

history = []
MAX_HISTORY = 10

def trim_history():
    global history
    if len(history) > MAX_HISTORY:
        history = history[-MAX_HISTORY:]


# ─────────────────────────────
# CHAT ENGINE
# ─────────────────────────────

def chat(user_input):
    logging.info(f"User: {user_input}")

    history.append({"role": "user", "content": user_input})
    trim_history()

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            *history
        ],
        tools=tools
    )

    msg = response.choices[0].message

    if getattr(msg, "tool_calls", None):
        history.append(msg)

        for tool_call in msg.tool_calls:
            name = tool_call.function.name

            try:
                args = json.loads(tool_call.function.arguments or "{}")
            except:
                args = {}

            result = run_tool(name, args)
            logging.info(f"Tool: {name} | Args: {args} | Result: {result}")

            history.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })

        final = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                *history
            ]
        )

        answer = final.choices[0].message.content

    else:
        answer = msg.content

    history.append({"role": "assistant", "content": answer})
    logging.info(f"AI: {answer}")

    return answer


# ─────────────────────────────
# CLI
# ─────────────────────────────

if __name__ == "__main__":
    print("🔥 AI Research Agent Ready (type exit to stop)\n")

    while True:
        q = input("You: ")

        if q.lower() in ["exit", "quit", "bye"]:
            print("👋 Goodbye!")
            break

        try:
            print("AI:", chat(q))
        except Exception as e:
            logging.error(str(e))
            print("❌ Error:", e)