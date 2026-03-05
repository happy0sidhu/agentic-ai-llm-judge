import json

from google import genai
from langfuse import Langfuse

from config import *
from agent.tools_registry import get_tool


client = genai.Client(api_key=GEMINI_API_KEY)

langfuse = Langfuse(
    public_key=LANGFUSE_PUBLIC_KEY,
    secret_key=LANGFUSE_SECRET_KEY,
    host=LANGFUSE_HOST
)


AGENT_PROMPT = """
You are an AI agent.

You can use tools.

Respond ONLY in JSON.

Tool format:
{
 "action":"tool",
 "tool_name":"calculator",
 "tool_input":"2+2"
}

Final answer format:
{
 "action":"final",
 "answer":"text"
}

Available tools:
calculator
weather
knowledge_base
"""


def clean_llm_response(response: str):

    cleaned = response.strip()

    if cleaned.startswith("```"):
        parts = cleaned.split("```")
        if len(parts) > 1:
            cleaned = parts[1]

    if cleaned.startswith("json"):
        cleaned = cleaned[4:]

    return cleaned.strip()


def run_agent(question, parent_span=None):

    if parent_span:
        trace = parent_span.start_span(name="agent_trace")
    else:
        trace = langfuse.start_span(name="agent_trace")

    context = f"User question: {question}\n"

    tool_used = None

    while True:

        prompt = AGENT_PROMPT + "\n" + context

        llm_span = trace.start_span(name="llm_reasoning")

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        text = response.text

        print("\nLLM Response:\n", text)

        llm_span.update(output=text)
        llm_span.end()

        clean_text = clean_llm_response(text)

        try:
            decision = json.loads(clean_text)
        except Exception:
            trace.update(output="Invalid JSON from model")
            trace.end()
            return {"answer": "Invalid JSON", "tool_used": None}

        action = decision.get("action")

        if action == "final":

            answer = decision.get("answer")

            trace.update(output=answer)
            trace.end()

            return {
                "answer": answer,
                "tool_used": tool_used
            }

        elif action == "tool":

            tool_name = decision.get("tool_name")
            tool_input = decision.get("tool_input")

            tool_function = get_tool(tool_name)

            tool_used = tool_name

            if tool_function is None:
                trace.update(output="Unknown tool")
                trace.end()
                return {"answer": "Unknown tool", "tool_used": tool_name}

            tool_span = trace.start_span(name="tool_execution")

            try:
                result = tool_function(tool_input)
            except TypeError:
                result = tool_function()

            print("\nTool Result:", result)

            tool_span.update(output=result)
            tool_span.end()

            context += f"\nTool used: {tool_name}\n"
            context += f"Tool input: {tool_input}\n"
            context += f"Tool result: {result}\n"

        else:
            trace.update(output="Unknown action")
            trace.end()
            return {"answer": "Unknown action", "tool_used": None}