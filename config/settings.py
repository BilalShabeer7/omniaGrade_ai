from dataclasses import dataclass


@dataclass(frozen=True)
class AppConfig:
    # Limits
    max_file_size_mb: int = 25
    max_batch_files: int = 50
    max_text_chars: int = 60_000
    max_pdf_pages: int = 50
    max_ocr_pages: int = 20
    ocr_dpi: int = 200
    digital_text_threshold: int = 300

    # AI Models
    grading_model: str = "openai/gpt-oss-120b"
    vision_models: tuple[str, ...] = (
        "meta-llama/llama-4-scout-17b-16e-instruct",
        "meta-llama/llama-4-maverick-17b-128e-instruct",
    )
    embedding_model: str = "BAAI/bge-large-en-v1.5"

    # RAG Settings
    rag_chunk_words: int = 400
    rag_chunk_overlap: int = 80
    rag_top_k: int = 4
    rag_min_score: float = 0.30

    # Scoring
    grammar_penalty: float = 1.5
    similarity_weight: float = 0.8
    grammar_weight: float = 0.2
    max_workers: int = 3

    # Paul-Elder CT Standards
    ct_standards: tuple[str, ...] = (
        "Clarity", "Accuracy", "Relevance", "Significance", "Logic",
        "Precision", "Fairness", "Depth", "Breadth",
    )


CONFIG = AppConfig()
