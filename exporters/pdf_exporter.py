import io
from typing import List
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

from core.models import SubmissionResult
from core.security import escape_html


def export_marked_papers_pdf(results: List[SubmissionResult]) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    for idx, r in enumerate(results):
        story.append(Paragraph("<b>OmniaGrade AI — Marked Paper Report</b>", styles["Title"]))
        story.append(Paragraph(
            f"Student: {escape_html(r.student_id)} | File: {escape_html(r.filename)} | "
            f"Final Score: {r.final_percentage if r.final_percentage is not None else 'N/A'}%",
            styles["Normal"],
        ))
        story.append(Spacer(1, 12))

        if r.questions:
            data = [["Question", "Marks", "Confidence", "RAG Sources"]]
            for q in r.questions:
                data.append([
                    escape_html(q.question_number),
                    f"{q.final_score} / {q.max_marks}",
                    f"{q.confidence:.2f}",
                    escape_html(", ".join(q.rag_sources) or "None"),
                ])
            tbl = Table(data, hAlign="LEFT")
            tbl.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A5F")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ]))
            story.append(tbl)
            story.append(Spacer(1, 12))

        if r.ai_feedback_summary:
            story.append(Paragraph("<b>PhD-Style Formative Feedback</b>", styles["Heading3"]))
            story.append(Paragraph(escape_html(r.ai_feedback_summary), styles["Normal"]))
            story.append(Spacer(1, 10))

        story.append(Paragraph(
            "<i>Disclaimer: Decision-support output. Heuristic CT indicators are linguistic signals, "
            "not validated psychometric grades. Instructor review is required before final publication.</i>",
            styles["Italic"],
        ))

        if idx < len(results) - 1:
            story.append(PageBreak())

    doc.build(story)
    return buf.getvalue()
