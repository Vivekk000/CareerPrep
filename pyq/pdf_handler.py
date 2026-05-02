from dis import Positions
import logging
import re
from typing import Dict, List, Tuple

import pdfplumber

from .models import Question

logger = logging.getLogger(__name__)


def clean_text(value: str) -> str:
    if not value:
        return ""
    value = value.replace("\r", " ").replace("\n", " ")
    value = re.sub(r"\s+", " ", value).strip()
    return value


def extract_full_text(pdf_path: str) -> str:
    """
    PDF ka sara text nikaalo.
    """
    full_text = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            try:
                text = page.extract_text() or ""
                if text:
                    full_text.append(text)
            except Exception as exc:
                logger.exception("Error reading page %s: %s", page_number, exc)

    return "\n".join(full_text)


def split_questions_and_solutions(full_text: str) -> Tuple[str, str]:
    """
    Questions aur solutions section split karo.
    Example marker: 'Solutions'
    """
    parts = re.split(r"\bSolutions\b", full_text, maxsplit=1, flags=re.IGNORECASE)
    if len(parts) == 2:
        return parts[0], parts[1]
    return full_text, ""


def parse_questions(question_block: str) -> List[Dict]:
    """
    Pattern:
    Q1. Question...
    (a) ...
    (b) ...
    (c) ...
    (d) ...

    Yeh mixed SSC style paper ke liye design kiya gaya hai.
    """
    pattern = re.compile(
        r"Q(\d+)\.\s*(.*?)\s*"
        r"\(a\)\s*(.*?)\s*"
        r"\(b\)\s*(.*?)\s*"
        r"\(c\)\s*(.*?)\s*"
        r"\(d\)\s*(.*?)(?=Q\d+\.|\Z)",
        re.DOTALL | re.IGNORECASE,
    )

    questions = []

    for match in pattern.finditer(question_block):
        q_number = int(match.group(1))
        q_text = clean_text(match.group(2))
        opt1 = clean_text(match.group(3))
        opt2 = clean_text(match.group(4))
        opt3 = clean_text(match.group(5))
        opt4 = clean_text(match.group(6))

        questions.append({
            "question_number": q_number,
            "question_text": q_text,
            "option1": opt1,
            "option2": opt2,
            "option3": opt3,
            "option4": opt4,
        })

    return questions


def parse_solutions(solution_block: str):
    solution_block = clean_text(solution_block)

    pattern = re.compile(
        r"S(\d+)\.\s*Ans\.\(([a-dA-D])\)\s*Sol\.\s*(.*?)(?=S\d+\.|$)",
        re.DOTALL | re.IGNORECASE,
    )

    solutions = {}

    for match in pattern.finditer(solution_block):
        q_no = int(match.group(1))
        answer = match.group(2).lower()
        explanation = clean_text(match.group(3))

        solutions[q_no] = {
            "correct_answer": answer,
            "explanation": explanation,
        }

    return solutions


def detect_subject(question_text: str) -> str:
    """
    Question text se subject auto-detect karo.
    """
    text = question_text.lower()

    reasoning_keywords = [
        "analogy",
        "series",
        "blood relation",
        "letter-cluster",
        "odd one out",
        "coding",
        "rearrangement",
        "seated",
        "addresses are identical",
        "related word",
    ]
    gk_keywords = [
        "constitution",
        "article",
        "treaty",
        "river",
        "viceroy",
        "mitochondria",
        "ramsar",
        "harappan",
        "battle of",
        "railways",
        "india",
        "science",
        "gland",
        "atmosphere",
        "history",
        "author",
    ]
    maths_keywords = [
        "profit",
        "loss",
        "average",
        "ratio",
        "interest",
        "distance",
        "speed",
        "principal",
        "mixture",
        "litres",
        "cm",
        "radius",
        "triangle",
        "fraction",
        "evaluate",
        "simplify",
        "days",
        "hours",
        "per litre",
    ]
    english_keywords = [
        "active",
        "passive",
        "synonym",
        "antonym",
        "idiom",
        "spelling",
        "sentence",
        "passage",
        "indirect speech",
        "direct speech",
        "error",
        "one-word substitute",
        "replace the highlighted part",
    ]

    if any(word in text for word in reasoning_keywords):
        return "reasoning"
    if any(word in text for word in gk_keywords):
        return "gk"
    if any(word in text for word in maths_keywords):
        return "maths"
    if any(word in text for word in english_keywords):
        return "english"

    return "unknown"


def resolve_tier(upload_tier: str, subject: str) -> str:
    """
    Agar upload tier mixed ho to default tier1 use kar rahe hain.
    Baad me advanced logic add kar sakte ho.
    """
    if upload_tier in ["tier1", "tier2"]:
        return upload_tier
    return "tier1"


def extract_questions_from_pdf(pdf_instance) -> None:
    """
    Main parser function.
    """
    pdf_path = pdf_instance.question_pdf.path
    full_text = extract_full_text(pdf_path)

    logger.info("===== PDF TEXT START =====")
    logger.info(full_text[:5000])
    logger.info("===== PDF TEXT END =====")

    question_block, solution_block = split_questions_and_solutions(full_text)

    parsed_questions = parse_questions(question_block)
    parsed_solutions = parse_solutions(solution_block)

    logger.info("TOTAL QUESTIONS FOUND: %s", len(parsed_questions))
    logger.info("TOTAL SOLUTIONS FOUND: %s", len(parsed_solutions))

    created_count = 0

    for item in parsed_questions:
        q_no = item["question_number"]
        detected_subject = detect_subject(item["question_text"])
        final_tier = resolve_tier(pdf_instance.tier, detected_subject)

        solution_data = parsed_solutions.get(q_no, {})
        answer_letter = solution_data.get("correct_answer")
        explanation = solution_data.get("explanation", "")

        correct_option = {
            "a": "option1",
            "b": "option2",
            "c": "option3",
            "d": "option4",
        }.get(answer_letter, "")

        _, created = Question.objects.get_or_create(
            source_pdf=pdf_instance,
            question_number=q_no,
            defaults={
                "exam": pdf_instance.exam,
                "year": pdf_instance.year,
                "shift": pdf_instance.shift,
                "tier": final_tier,
                "detected_subject": detected_subject,
                "question_text": item["question_text"],
                "option1": item["option1"],
                "option2": item["option2"],
                "option3": item["option3"],
                "option4": item["option4"],
                "correct_answer": correct_option,
                "explanation": explanation,
            },
        )

        if created:
            created_count += 1

    logger.info("TOTAL QUESTIONS SAVED: %s", created_count)