"""
Evaluate document retrieval quality.
"""

import json
from pathlib import Path

from app.core.config import HANDLER_CONFIG
from app.services.chat_service import ChatHandler


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_ROOT / "evaluation" / "questions.json"
REPORT_PATH = PROJECT_ROOT / "evaluation" / "report.json"


def load_dataset() -> list[dict]:
    """Load evaluation questions from the JSON dataset."""

    with DATASET_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def evaluate_retrieval() -> None:
    """Evaluate whether the expected source is retrieved."""

    dataset = load_dataset()

    chat_handler = ChatHandler(config=HANDLER_CONFIG)

    results = []
    successful_retrievals = 0

    for item in dataset:
        question = item["question"]
        expected_source = item["expected_source"]

        retrieved_chunks = chat_handler.search(
            query=question,
            k=3
        )

        retrieved_sources = {
            chunk["filename"]
            for chunk in retrieved_chunks
        }

        source_found = expected_source in retrieved_sources

        if source_found:
            successful_retrievals += 1

        results.append({
            "question": question,
            "expected_source": expected_source,
            "retrieved_sources": list(retrieved_sources),
            "source_found": source_found,
            "scores": [
                chunk["score"] for chunk in retrieved_chunks
            ]
        })

        print(f"\nQuestion: {question}")
        print(f"Expected source: {expected_source}")
        print(f"Retrieved sources: {retrieved_sources}")
        print(f"Source found: {source_found}")

    hit_rate = successful_retrievals / len(dataset)

    report = {
        "total_questions": len(dataset),
        "successful_retrievals": successful_retrievals,
        "retrieval_hit_rate": round(hit_rate, 2),
        "results": results
    }

    with REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n========== Evaluation Summary ==========")
    print(f"Total questions: {len(dataset)}")
    print(f"Successful retrievals: {successful_retrievals}")
    print(f"Retrieval hit rate: {hit_rate:.2%}")
    print(f"Report saved to: {REPORT_PATH}")


if __name__ == "__main__":
    evaluate_retrieval()