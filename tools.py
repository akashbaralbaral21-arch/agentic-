# day-03/agent_with_tools.py

import json
from datetime import date, datetime
from openai import OpenAI

client = OpenAI()

# ─── Part 1: Python Functions ───────────────────────────────────────────────

def get_current_date():
    return date.today().strftime("%Y-%m-%d")

def calculate_revenue(units, price_per_unit):
    total = units * price_per_unit
    return f"Revenue: ${total:,.2f}"

def save_advice(topic, advice):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("advice_log.txt", "a") as f:
        f.write(f"[{timestamp}] Topic: {topic}\n")
        f.write(f"Advice: {advice}\n")
        f.write("-" * 40 + "\n")
    return "Saved."

# ─── Part 2: Tools Schema ────────────────────────────────────────────────────

tools_list = [
    {
        "type": "function",
        "function": {
            "name": "get_current_date",
            "description": "Use this tool when the user asks about today's date, the current date, or what day it is.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_revenue",
            "description": "Use this tool when the user wants to calculate revenue, total sales, or earnings based on units sold and a price per unit.",
            "parameters": {
                "type": "object",
                "properties": {
                    "units": {
                        "type": "number",
                        "description": "The number of units sold"
                    },
                    "price_per_unit": {
                        "type": "number",
                        "description": "The price of each unit"
                    }
                },
                "required": ["units", "price_per_unit"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "save_advice",
            "description": "Use this tool when the user wants to save, store, or log a piece of advice with a topic.",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "The topic or category of the advice"
                    },
                    "advice": {
                        "type": "string",
                        "description": "The advice text to save"
                    }
                },
                "required": ["topic", "advice"]
            }
        }
    }
]

# ─── Part 3: Tool Dispatcher ─────────────────────────────────────────────────

def run_tool(tool_call):
    name = tool_call.function.name
    args = json.loads(tool_call.function.arguments)

    if name == "get_current_date":
        return get_current_date()
    elif name == "calculate_revenue":
        return calculate_revenue(args["units"], args["price_per_unit"])
    elif name == "save_advice":
        return save_advice(args["topic"], args["advice"])
    else:
        return f"Unknown tool: {name}"

# ─── Part 4: Chat Function ───────────────────────────────────────────────────

conversation_history = []

def chat(user_message):
    conversation_history.append({"role": "user", "content": user_message})

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=conversation_history,
        tools=tools_list
    )

    message = response.choices[0].message
    finish_reason = response.choices[0].finish_reason

    if finish_reason == "tool_calls":
        conversation_history.append(message)

        for tool_call in message.tool_calls:
            result = run_tool(tool_call)
            conversation_history.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })

        second_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=conversation_history
        )

        final_message = second_response.choices[0].message
        conversation_history.append({"role": "assistant", "content": final_message.content})
        return final_message.content

    else:
        conversation_history.append({"role": "assistant", "content": message.content})
        return message.content

# ─── Test Loop ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    tests = [
        "What is today's date?",
        "what is the revenue if i sell 500 units for $1000 and that is the revenue of this month and it will grow 10 percent next month"
        "what is my revenue of this month and what will be my revenue after 6 months."
      
    ]

    for question in tests:
        print(f"\nYou: {question}")
        print(f"AI: {chat(question)}")