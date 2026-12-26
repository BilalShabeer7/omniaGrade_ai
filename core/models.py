from dataclasses import dataclass, field
from typing import List, Optional, Dict


@dataclass
class SentenceCTFlag:
    index: int
    text: str
    start_offset: int
    end_offset: int
    severities: Dict[str, int]        # standard -> 1..10 (higher = more severe)
    evidence: Dict[str, List[str]]    # standard -> matched phrases
    notes: Dict[str, str]             # standard -> diagnostic message


@dataclass
class QuestionResult:
    question_number: str
    max_marks: float
    ai_score: float
    final_score: float
    reasoning: str
    strengths: List[str] = field(default_factory=list)
    deductions: List[str] = field(default_factory=list)
    feedback: str = ""
    rag_sources: List[str] = field(default_factory=list)
    confidence: float = 1.0


@dataclass
class SubmissionResult:
    student_id: str
    filename: str
    raw_text: str
    ocr_tiers_used: List[str] = field(default_factory=list)
    has_illegible_spans: bool = False
    questions: List[QuestionResult] = field(default_factory=list)
    ct_indicators: Dict[str, Optional[float]] = field(default_factory=dict)
    ct_sentences: List[SentenceCTFlag] = field(default_factory=list)
    grammar_issues: List[Dict[str, str]] = field(default_factory=list)
    final_percentage: Optional[float] = None
    ai_feedback_summary: str = ""
    error: Optional[str] = None
