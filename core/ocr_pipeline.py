import base64
import io
from typing import List, Tuple

import pdfplumber
from PIL import Image
import pytesseract

from config.settings import CONFIG


def _image_to_b64_png(image: Image.Image) -> str:
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    buf.seek(0)
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def _groq_vision_ocr(image: Image.Image, groq_client) -> str:
    b64 = _image_to_b64_png(image)
    prompt = (
        "Transcribe this page verbatim. Preserve wording, spelling, and structure. "
        "Use LaTeX for math. Mark unreadable words as [?]. Output only extracted text."
    )
    for model in CONFIG.vision_models:
        try:
            resp = groq_client.chat.completions.create(
                model=model,
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
                    ],
                }],
                temperature=0.0,
            )
            text = (resp.choices[0].message.content or "").strip()
            if text:
                return text
        except Exception:
            continue
    return ""


def extract_pdf_with_3tier_ocr(pdf_bytes: bytes, groq_client=None) -> Tuple[str, List[str]]:
    """
    Tier 1: pdfplumber digital text
    Tier 2: Groq Vision (handwritten/scanned)
    Tier 3: local pytesseract fallback
    """
    extracted_pages: List[str] = []
    tiers_used: set[str] = set()

    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        total_pages = min(len(pdf.pages), CONFIG.max_pdf_pages)
        ocr_count = 0

        for idx in range(total_pages):
            try:
                page = pdf.pages[idx]
                digital_text = (page.extract_text() or "").strip()

                if len(digital_text) >= CONFIG.digital_text_threshold:
                    extracted_pages.append(digital_text)
                    tiers_used.add("pdfplumber")
                    continue

                if ocr_count >= CONFIG.max_ocr_pages:
                    extracted_pages.append("[OCR page limit reached]")
                    continue
                ocr_count += 1

                pil_img = page.to_image(resolution=CONFIG.ocr_dpi).original
                vision_text = _groq_vision_ocr(pil_img, groq_client) if groq_client else ""
                tess_text = pytesseract.image_to_string(pil_img).strip()

                if len(vision_text) >= len(tess_text) and vision_text:
                    extracted_pages.append(vision_text)
                    tiers_used.add("groq_vision")
                elif tess_text:
                    extracted_pages.append(tess_text)
                    tiers_used.add("pytesseract")
                else:
                    extracted_pages.append("[?]")
            except Exception:
                extracted_pages.append("[Page extraction failed]")

    full_text = "\n\n".join(extracted_pages)[: CONFIG.max_text_chars]
    return full_text, sorted(tiers_used)
