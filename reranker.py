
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
    def get_passage_qualification(text):
        """Read the qualification field, not incidental mentions."""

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

            passage_qualification = self.get_passage_qualification(
                passage["text"]
            )

            # Prefer records for the explicitly requested qualification.
            if target and passage_qualification:
                if passage_qualification == target:
                    adjusted_score += 2.0
                else:
                    adjusted_score -= 1.0

            # Prefer career records for career questions.
            metadata = passage.get("metadata") or {}
            record_type = str(
                metadata.get("record_type", "")
            ).lower()

            if career_question and record_type == "career":
                adjusted_score += 0.25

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
