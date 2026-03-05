from google import genai
from config import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

JUDGE_PROMPT = """
You are evaluating an AI agent.

Question:
{question}

Agent Answer:
{answer}

Return ONLY one word:

CORRECT
or
WRONG
"""


def judge_answer(question, answer):

    prompt = JUDGE_PROMPT.format(
        question=question,
        answer=answer
    )

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    verdict = response.text.strip().upper()

    if "CORRECT" in verdict:
        return True

    return False