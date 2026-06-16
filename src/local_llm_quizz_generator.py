import json
import os
from copy import deepcopy
from random import shuffle

import requests
from dotenv import load_dotenv


load_dotenv()


QUIZZ_SCHEMA = {
    "type": "object",
    "properties": {
        "questions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "level": {
                        "type": "string",
                        "enum": ["Basic", "Intermediate", "Advanced"]
                    },
                    "category": {
                        "type": "string"
                    },
                    "question": {
                        "type": "string"
                    },
                    "options": {
                        "type": "array",
                        "items": {
                            "type": "string"
                        },
                        "minItems": 4,
                        "maxItems": 4
                    },
                    "answer": {
                        "type": "string"
                    },
                    "explanation": {
                        "type": "string"
                    }
                },
                "required": [
                    "level",
                    "category",
                    "question",
                    "options",
                    "answer",
                    "explanation"
                ]
            }
        }
    },
    "required": ["questions"]
}

# Builds the prompt sent to the local LLM.

def build_prompt(topic: str, difficulty: str, amount: int) -> str:
    """
    Builds the prompt sent to the local LLM.
    """

    return f"""
You are an expert technical interviewer and interview coach.

Create exactly {amount} multiple-choice interview questions.

Topic or role:
{topic}

Difficulty:
{difficulty}

Rules:
- Generate exactly {amount} questions.
- Each question must have exactly 4 options.
- The answer must be the full text of the correct option.
- Do not use letters like A, B, C, or D as the answer.
- Do not use numbers like 1, 2, 3, or 4 as the answer.
- The answer value must match one option exactly.
- Include a clear explanation.
- Use realistic technical interview questions.
- If difficulty is Mixed, include Basic, Intermediate, and Advanced questions.
- Use categories such as Swift Basics, UIKit, SwiftUI, Architecture, Networking, Memory Management, Concurrency, Testing, or Debugging.
- Return only valid JSON that matches the provided schema.
"""

#Validates and normalizes one generated question.
# Returns None if the question is not valid enough to be used by the quizz.
    
def normalize_answer(answer: str, options: list[str]) -> str | None:
    """
    Tries to convert the model answer into one of the option values.

    Some local models return "A", "B", "Option C", or "1" instead of
    repeating the full correct answer text. This function maps those
    formats back to the real option text.
    """

    cleaned_answer = str(answer).strip()

    # Exact match
    for option in options:
        if cleaned_answer == option:
            return option

    # Case-insensitive match
    for option in options:
        if cleaned_answer.lower() == option.lower():
            return option

    # Letter-based answers: A, B, C, D
    letter_map = {
        "A": 0,
        "B": 1,
        "C": 2,
        "D": 3,
    }

    upper_answer = cleaned_answer.upper().replace("OPTION", "").strip()

    if upper_answer in letter_map:
        option_index = letter_map[upper_answer]

        if option_index < len(options):
            return options[option_index]

    # Number-based answers: 1, 2, 3, 4
    if cleaned_answer in ["1", "2", "3", "4"]:
        option_index = int(cleaned_answer) - 1

        if option_index < len(options):
            return options[option_index]

    # Partial text match
    for option in options:
        if cleaned_answer.lower() in option.lower():
            return option

    return None


def normalize_question(question: dict) -> dict | None:
    """
    Validates and normalizes one generated question.

    Returns None if the question is not valid enough to be used by the quizz.
    """

    required_fields = [
        "level",
        "category",
        "question",
        "options",
        "answer",
        "explanation"
    ]

    for field in required_fields:
        if field not in question:
            return None

    raw_options = question["options"]

    if not isinstance(raw_options, list):
        return None

    options = [
        str(option).strip()
        for option in raw_options
        if str(option).strip()
    ]

    if len(options) != 4:
        return None

    normalized_answer = normalize_answer(
        answer=question["answer"],
        options=options
    )

    if normalized_answer is None:
        return None

    normalized_question = {
        "level": str(question["level"]).strip(),
        "category": str(question["category"]).strip(),
        "question": str(question["question"]).strip(),
        "options": deepcopy(options),
        "answer": normalized_answer,
        "explanation": str(question["explanation"]).strip(),
    }

    shuffle(normalized_question["options"])

    return normalized_question

# Generates quizz questions using a local Ollama model.
# This function calls the Ollama API running on the user's machine.
# It returns the same list[dict] format used by the local hardcoded questions.

def generate_questions_with_ollama(
    topic: str,
    difficulty: str,
    amount: int
) -> list[dict]:

    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL", "llama3.2:3b")

    url = f"{base_url}/api/chat"

    payload = {
        "model": model,
        "stream": False,
        "format": QUIZZ_SCHEMA,
        "messages": [
            {
                "role": "user",
                "content": build_prompt(
                    topic=topic,
                    difficulty=difficulty,
                    amount=amount
                )
            }
        ]
    }

    response = requests.post(
        url,
        json=payload,
        timeout=180
    )

    response.raise_for_status()

    response_data = response.json()

    raw_content = response_data["message"]["content"]

    parsed_content = json.loads(raw_content)

    generated_questions = parsed_content.get("questions", [])

    valid_questions = []

    for question in generated_questions:
        normalized_question = normalize_question(question)

        if normalized_question is not None:
            valid_questions.append(normalized_question)

    return valid_questions[:amount]