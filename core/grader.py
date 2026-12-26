from typing import List
from core.models import QuestionResult
from core.security import wrap_untrusted_text


def build_grading_prompt(
    question_number: str,
    max_marks: float,
    model_answer: str,
    student_answer: str,
    rag_chunks: List[tuple],
    custom_instructions: str = "",
) -> str:
    rag_block = "\n".join(f"[{src} (score={score:.2f})] {txt}" for txt, src, score in rag_chunks) or "None"
    return (
        f"Grade Question {question_number} (Max Marks: {max_marks}).\n"
        f"Model Answer:\n{model_answer}\n\n"
        f"Course RAG Context:\n{rag_block}\n\n"
        f"Instructor Guidance: {custom_instructions or 'None'}\n\n"
        f"{wrap_untrusted_text(student_answer, 'STUDENT_ANSWER')}\n\n"
        "Return strict JSON with keys: score, reasoning, strengths, deductions, feedback, confidence."
    )


def clamp_question_result(q: QuestionResult) -> QuestionResult:
    q.ai_score = max(0.0, min(q.max_marks, float(q.ai_score)))
    q.final_score = max(0.0, min(q.max_marks, float(q.final_score)))
    q.confidence = max(0.0, min(1.0, float(q.confidence)))
    return q
