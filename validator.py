"""
Rule-based Maintenance Document Validator (MVP)
------------------------------------------------
Checks each task card for:
1. Missing required fields
2. Valid task code format (XX-XXX-XX pattern)
3. ATA chapter exists in reference data
4. ATA chapter applicable to the given aircraft model
5. Task code prefix matches its stated ATA chapter

This is Phase 1 (rule-based, no AI/LLM) -- deterministic, explainable,
zero hallucination risk. This becomes the "ground truth" layer that
a future AI/RAG semantic layer will be cross-checked against.
"""

import re
from dataclasses import dataclass, field
from ata_reference import ATA_CHAPTERS, MODEL_APPLICABILITY

TASK_CODE_PATTERN = re.compile(r"^(\d{2})-(\d{3})-(\d{2})$")


@dataclass
class ValidationResult:
    task_id: str
    status: str  # "PASS", "FAIL", "REVIEW"
    issues: list = field(default_factory=list)

    def add_issue(self, severity, message):
        self.issues.append({"severity": severity, "message": message})


def validate_task_card(card: dict) -> ValidationResult:
    result = ValidationResult(task_id=card.get("id", "UNKNOWN"), status="PASS")

    model = card.get("aircraft_model", "").strip()
    chapter = card.get("ata_chapter", "").strip()
    code = card.get("task_code", "").strip()
    description = card.get("description", "").strip()

    # 1. Required fields check
    required = {"aircraft_model": model, "ata_chapter": chapter,
                "task_code": code, "description": description}
    for field_name, value in required.items():
        if not value:
            result.add_issue("ERROR", f"Missing required field: '{field_name}'")

    # If model unknown, can't do model-specific checks
    if model and model not in MODEL_APPLICABILITY:
        result.add_issue("ERROR", f"Unknown aircraft model: '{model}' (not in reference DB)")

    # 2. Task code format check
    match = TASK_CODE_PATTERN.match(code) if code else None
    if code and not match:
        result.add_issue("ERROR", f"Invalid task code format: '{code}' (expected XX-XXX-XX)")

    # 3. ATA chapter exists check
    if chapter and chapter not in ATA_CHAPTERS:
        result.add_issue("ERROR", f"Invalid/unknown ATA chapter: '{chapter}'")

    # 4. Chapter applicable to model
    if model in MODEL_APPLICABILITY and chapter in ATA_CHAPTERS:
        if chapter not in MODEL_APPLICABILITY[model]["valid_chapters"]:
            result.add_issue(
                "ERROR",
                f"ATA chapter '{chapter}' ({ATA_CHAPTERS[chapter]['name']}) "
                f"is not applicable to aircraft model '{model}'"
            )

    # 5. Task code prefix matches stated chapter
    if match and chapter:
        code_prefix = match.group(1)
        if code_prefix != chapter:
            result.add_issue(
                "WARNING",
                f"Task code prefix '{code_prefix}' does not match stated ATA chapter '{chapter}'"
            )

    # Determine final status
    severities = [i["severity"] for i in result.issues]
    if "ERROR" in severities:
        result.status = "FAIL"
    elif "WARNING" in severities:
        result.status = "REVIEW"
    else:
        result.status = "PASS"

    return result


def validate_batch(cards: list) -> list:
    return [validate_task_card(card) for card in cards]
