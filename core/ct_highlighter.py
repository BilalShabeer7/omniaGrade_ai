import re
from typing import Dict, List, Optional, Tuple
from core.models import SentenceCTFlag
from core.security import escape_html

POSITIVE_PATTERNS: Dict[str, List[str]] = {
    "Clarity": ["for example", "specifically", "in other words"],
    "Accuracy": ["according to", "cited", "verified", "data shows"],
    "Logic": ["therefore", "consequently", "because", "thus"],
    "Fairness": ["however", "on the other hand", "alternatively", "critics argue"],
}

NEGATIVE_PATTERNS: Dict[str, List[str]] = {
    "Clarity": ["stuff", "things", "somehow"],
    "Accuracy": ["always", "never", "everyone knows"],
    "Logic": ["obviously", "clearly proves"],
}


def split_sentences_with_offsets(text: str) -> List[Tuple[str, int, int]]:
    pattern = re.compile(r"[^.!?\n]+[.!?]?")
    results = []
    for match in pattern.finditer(text):
        seg = match.group().strip()
        if seg:
            results.append((seg, match.start(), match.end()))
    return results


def analyze_ct_signals(text: str, standards: List[str]) -> Tuple[List[SentenceCTFlag], Dict[str, Optional[float]]]:
    sentences = split_sentences_with_offsets(text)
    flags: List[SentenceCTFlag] = []

    for idx, (sent, start, end) in enumerate(sentences):
        low = sent.lower()
        severities, evidence, notes = {}, {}, {}

        for std in standards:
            sev = 5
            hits = []
            for p in POSITIVE_PATTERNS.get(std, []):
                if p in low:
                    sev -= 1
                    hits.append(f"+{p}")
            for n in NEGATIVE_PATTERNS.get(std, []):
                if n in low:
                    sev += 2
                    hits.append(f"-{n}")
            sev = max(1, min(10, sev))
            severities[std] = sev
            evidence[std] = hits
            notes[std] = f"{std}: severity {sev}/10 (heuristic signal)"

        flags.append(SentenceCTFlag(idx, sent, start, end, severities, evidence, notes))

    indicators: Dict[str, Optional[float]] = {}
    for std in standards:
        if not flags:
            indicators[std] = None
        else:
            mean_sev = sum(f.severities[std] for f in flags) / len(flags)
            indicators[std] = round(11.0 - mean_sev, 2)

    return flags, indicators


def render_highlighted_html(flags: List[SentenceCTFlag], mode: str = "Auto") -> str:
    spans = []
    for f in flags:
        if mode == "Auto":
            std = max(f.severities, key=f.severities.get)
        else:
            std = mode if mode in f.severities else next(iter(f.severities))
        sev = f.severities[std]
        alpha = round(0.12 + (sev / 10) * 0.45, 2)
        tooltip = escape_html(" | ".join(f.notes.values()))
        safe_text = escape_html(f.text)
        spans.append(
            f'<span title="{tooltip}" style="background-color:rgba(217,119,6,{alpha});'
            f'padding:2px 4px;border-radius:3px;">{safe_text}</span>'
        )
    return " ".join(spans)
