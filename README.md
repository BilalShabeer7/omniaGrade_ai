# OmniaGrade AI — Starter Skeleton (v5.0)

Universal Lens-Style Assessment & Critical Thinking Suite (combining *ai!Auto-Grader Pro v4* + *CT Learner Pro v1.0*).

## Quick Start
```bash
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

## Security Notes
- Never commit real API keys (use session input, environment variables, or Streamlit secrets).
- Student and OCR text is wrapped in delimiters and treated as untrusted input.
- HTML highlights are escaped; Excel exports neutralize formula-injection prefixes.
