
import re
import torch
from sentence_transformers import CrossEncoder

MODEL_NAME = "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1"


class PassageReranker:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        print(f"Loading cross-encoder on {self.device.upper()}...")

        self.model = CrossEncoder(
            MODEL_NAME,
            max_length=512,
            device=self.device
        )

        print("Cross-encoder loaded successfully.")

    @staticmethod
    def get_target_qualification(question):
        """Identify an explicitly mentioned qualification."""

        q = question.lower()

        patterns = [
            (
                "Post Basic B.Sc Nursing",
                r"\bpost[\s-]*basic\b.*\b(b\.?\s*sc|bachelor)\b"
                r"|\bpost[\s-]*basic\s+b\.?\s*sc\b"
            ),
            (
                "M.Sc Nursing",
                r"\bm\.?\s*sc\b|\bmsc\b"
            ),
            (
                "B.Sc Nursing",
                r"\bb\.?\s*sc\b|\bbsc\b"
            ),
            (
                "GNM",
                r"\bgnm\b|general nursing and midwifery"
            ),
            (
                "ANM",
                r"\banm\b|auxiliary nurse midwife"
            ),
            (
                "PhD Nursing",
                r"\bph\.?\s*d\b|\bphd\b|doctoral nursing"
            ),
        ]

        for qualification, pattern in patterns:
            if re.search(pattern, q):
                return qualification

        return None

    @staticmethod
    def get_passage_qualification(text, metadata=None):
        """Read the qualification field, metadata, and document scope."""
        # 1. Check structured metadata
        if metadata:
            src = str(metadata.get("source_file", "")).lower()
            if "msc" in src or "m.sc" in src:
                return "M.Sc Nursing"
            if "post_basic" in src or "post-basic" in src or "pb_bsc" in src:
                return "Post Basic B.Sc Nursing"
            if "bsc" in src or "b.sc" in src:
                return "B.Sc Nursing"
            if "dgnm" in src or "gnm" in src:
                return "GNM"
            if "anm" in src:
                return "ANM"

        # 2. Check Document header in text
        doc_match = re.search(r"(?im)^\s*Document\s*:\s*(.+?)\s*$", text)
        if doc_match:
            doc_str = doc_match.group(1).lower()
            if "post basic" in doc_str:
                return "Post Basic B.Sc Nursing"
            if "m.sc" in doc_str or "msc" in doc_str or "master of science" in doc_str:
                return "M.Sc Nursing"
            if "b.sc" in doc_str or "bsc" in doc_str or "bachelor of science" in doc_str:
                return "B.Sc Nursing"
            if "dgnm" in doc_str or "general nursing and midwifery" in doc_str:
                return "GNM"

        match = re.search(
            r"(?im)^\s*Qualification\s*:\s*(.+?)\s*$",
            text
        )

        if not match:
            return None

        value = match.group(1).strip().lower()

        if "general nursing and midwifery" in value or re.search(
            r"\bgnm\b", value
        ):
            return "GNM"

        if "post basic" in value and (
            "b.sc" in value or "bsc" in value or "bachelor" in value
        ):
            return "Post Basic B.Sc Nursing"

        if re.search(r"\bm\.?\s*sc\b|\bmsc\b", value):
            return "M.Sc Nursing"

        if re.search(r"\bb\.?\s*sc\b|\bbsc\b", value):
            return "B.Sc Nursing"

        if "auxiliary nurse midwife" in value or re.search(
            r"\banm\b", value
        ):
            return "ANM"

        if re.search(r"\bph\.?\s*d\b|\bphd\b", value):
            return "PhD Nursing"

        return None

    def rerank(self, question, passages, top_k=5):
        if not passages:
            return []

        pairs = [
            (question, passage["text"])
            for passage in passages
        ]

        scores = self.model.predict(
            pairs,
            batch_size=4,
            show_progress_bar=False
        )

        target = self.get_target_qualification(question)
        question_lower = question.lower()

        career_question = any(
            word in question_lower
            for word in [
                "career", "job", "jobs", "employment",
                "work", "வேலை"
            ]
        )

        ranked_results = []

        for passage, score in zip(passages, scores):
            result = passage.copy()
            raw_score = float(score)
            adjusted_score = raw_score

            metadata = passage.get("metadata") or {}
            passage_qualification = self.get_passage_qualification(
                passage["text"], metadata=metadata
            )

            course_meta = str(metadata.get("course") or metadata.get("qualification_title") or metadata.get("qualification_code") or "").lower()
            
            if target:
                target_lower = target.lower()
                if target_lower in course_meta or (passage_qualification and passage_qualification == target):
                    adjusted_score += 0.25
                elif passage_qualification is not None and passage_qualification != target:
                    # Cross-course contamination penalty (e.g. M.Sc passage on a B.Sc query)
                    adjusted_score -= 0.35

            # Subtle domain alignment for career queries
            record_type = str(
                metadata.get("record_type", "")
            ).lower()

            if career_question and record_type in ["career", "jobs", "qualification_pathway", "clinical_specialization"]:
                adjusted_score += 0.10

            result["reranker_score"] = raw_score
            result["adjusted_score"] = adjusted_score
            result["passage_qualification"] = passage_qualification

            ranked_results.append(result)

        ranked_results.sort(
            key=lambda item: item["adjusted_score"],
            reverse=True
        )

        return ranked_results[:top_k]


if __name__ == "__main__":
    reranker = PassageReranker()

    question = "What career opportunities are available after GNM?"

    sample_passages = [
        {
            "id": "example_1",
            "text": (
                "Qualification: M.Sc Nursing\n"
                "Higher study and postgraduate career progression."
            ),
            "metadata": {
                "source_file": "higher_study.json",
                "record_type": "higher_study"
            }
        },
        {
            "id": "example_2",
            "text": (
                "Qualification: General Nursing and Midwifery (GNM)\n"
                "Career roles include Staff Nurse, Ward Nurse, "
                "ICU Nurse, Emergency Nurse and Community Health Nurse."
            ),
            "metadata": {
                "source_file": "career.json",
                "record_type": "career"
            }
        },
        {
            "id": "example_3",
            "text": (
                "Qualification: Post Basic B.Sc Nursing\n"
                "Degree upgrade for GNM diploma holders."
            ),
            "metadata": {
                "source_file": "career.json",
                "record_type": "career"
            }
        }
    ]

    results = reranker.rerank(
        question,
        sample_passages,
        top_k=3
    )

    print("\nQuestion:", question)

    for rank, result in enumerate(results, start=1):
        print(f"\nRank: {rank}")
        print("ID:", result["id"])
        print("Qualification:", result["passage_qualification"])
        print("Raw score:", round(result["reranker_score"], 4))
        print("Adjusted score:", round(result["adjusted_score"], 4))
        print("Text:", result["text"])
