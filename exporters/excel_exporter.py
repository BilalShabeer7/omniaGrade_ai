import io
from typing import List
import openpyxl
from openpyxl.styles import Font, PatternFill

from core.models import SubmissionResult
from core.security import sanitize_excel_cell


def export_marksheet_xlsx(results: List[SubmissionResult]) -> bytes:
    wb = openpyxl.Workbook()
    header_fill = PatternFill("solid", fgColor="1E3A5F")
    header_font = Font(bold=True, color="FFFFFF")

    def init_sheet(ws, headers):
        ws.append(headers)
        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font
        ws.freeze_panes = "A2"

    ws_sum = wb.active
    ws_sum.title = "Summary"
    init_sheet(ws_sum, ["Student ID", "File", "Final %", "OCR Tiers", "Illegible [?]", "Error"])
    for r in results:
        ws_sum.append([
            sanitize_excel_cell(r.student_id),
            sanitize_excel_cell(r.filename),
            r.final_percentage,
            sanitize_excel_cell(", ".join(r.ocr_tiers_used)),
            "Yes" if r.has_illegible_spans else "No",
            sanitize_excel_cell(r.error or ""),
        ])

    ws_q = wb.create_sheet("Q-by-Q & Rubric")
    init_sheet(ws_q, ["Student ID", "Question", "AI Score", "Final Score", "Max", "Confidence", "RAG Sources", "Reasoning"])
    for r in results:
        for q in r.questions:
            ws_q.append([
                sanitize_excel_cell(r.student_id),
                sanitize_excel_cell(q.question_number),
                q.ai_score,
                q.final_score,
                q.max_marks,
                q.confidence,
                sanitize_excel_cell(", ".join(q.rag_sources)),
                sanitize_excel_cell(q.reasoning),
            ])

    ws_ct = wb.create_sheet("CT Signals")
    init_sheet(ws_ct, ["Student ID", "Standard", "Heuristic Indicator (1-10)"])
    for r in results:
        for std, val in r.ct_indicators.items():
            ws_ct.append([sanitize_excel_cell(r.student_id), std, val if val is not None else "N/A"])

    ws_g = wb.create_sheet("Grammar & Audit")
    init_sheet(ws_g, ["Student ID", "Issue", "Correction", "Explanation"])
    for r in results:
        for g in r.grammar_issues:
            ws_g.append([
                sanitize_excel_cell(r.student_id),
                sanitize_excel_cell(g.get("message", "")),
                sanitize_excel_cell(g.get("correction", "")),
                sanitize_excel_cell(g.get("explanation", "")),
            ])

    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()
