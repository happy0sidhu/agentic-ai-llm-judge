import json
import sys
import os
import time

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agent.agent_loop import run_agent
from evaluation.judge import judge_answer
from langfuse import Langfuse
from config import *


langfuse = Langfuse(
    public_key=LANGFUSE_PUBLIC_KEY,
    secret_key=LANGFUSE_SECRET_KEY,
    host=LANGFUSE_HOST
)


with open("evaluation/dataset.json") as f:
    dataset = json.load(f)


correct_tool = 0
correct_answer = 0
total = len(dataset)


for item in dataset:

    query = item["query"]
    expected_tool = item["expected_tool"]

    trace = langfuse.start_span(name="evaluation_run")

    result = run_agent(query, parent_span=trace)

    answer = result["answer"]
    used_tool = result["tool_used"]

    tool_success = used_tool == expected_tool
    answer_success = judge_answer(query, answer)

    if tool_success:
        correct_tool += 1

    if answer_success:
        correct_answer += 1

    trace.update(
        input={
            "query": query,
            "expected_tool": expected_tool
        },
        output={
            "tool_used": used_tool,
            "answer": answer
        }
    )

    trace.score(
        name="tool_selection_correct",
        value=1 if tool_success else 0
    )

    trace.score(
        name="answer_correct",
        value=1 if answer_success else 0
    )

    trace.end()

    print(
        query,
        "| expected:", expected_tool,
        "| used:", used_tool,
        "| tool_correct:", tool_success,
        "| answer_correct:", answer_success
    )

    time.sleep(15)


tool_accuracy = correct_tool / total
answer_accuracy = correct_answer / total

print("\nTool Selection Accuracy:", tool_accuracy)
print("Answer Correctness (LLM Judge):", answer_accuracy)

langfuse.flush()