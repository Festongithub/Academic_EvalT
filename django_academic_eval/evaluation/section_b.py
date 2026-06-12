import re
from datetime import datetime

from django.utils.dateparse import parse_date

SCORE_SCALE = [
    {"score": 5, "label": "Excellent", "description": "Far exceeds expectations"},
    {"score": 4, "label": "Very Good", "description": "Exceeds expectations"},
    {"score": 3, "label": "Good", "description": "Meets expectations"},
    {"score": 2, "label": "Fair", "description": "Below expectations"},
    {"score": 1, "label": "Poor", "description": "Unsatisfactory performance"},
]

VALID_SCORES = [entry["score"] for entry in SCORE_SCALE]

SCORE_ENTRY_FIELDS = [
    {"key": "evaluationId", "label": "Evaluation ID", "required": True, "type": "string"},
    {"key": "indicator", "label": "Indicator", "required": True, "type": "string"},
    {"key": "section", "label": "Section", "required": True, "type": "string"},
    {"key": "score", "label": "Score", "required": True, "type": "score"},
    {"key": "comments", "label": "Comments", "required": False, "type": "string"},
]

SCALE_FIELDS = [
    {"key": "label", "label": "Label", "required": True, "type": "string"},
    {"key": "description", "label": "Description", "required": True, "type": "string"},
]

STRING_FIELD_MAX = 255
COMMENT_FIELD_MAX = 500


def validate_scale_entry(data, partial=False):
    errors = []

    for field in SCALE_FIELDS:
        raw = data.get(field["key"])
        value = None if raw is None else str(raw).strip()
        if not partial and field["required"] and value == "":
            errors.append(f"{field['label']} is required.")
            continue
        if value != "" and len(value) > STRING_FIELD_MAX:
            errors.append(f"{field['label']} must not exceed {STRING_FIELD_MAX} characters.")

    return {"valid": len(errors) == 0, "errors": errors}


def build_scale_entry(existing, updates):
    for field in SCALE_FIELDS:
        raw = updates.get(field["key"])
        if raw is not None:
            setattr(existing, field["key"], str(raw).strip())
    existing.updated_at = datetime.utcnow()
    return existing


def validate_score_entry(data, partial=False):
    errors = []

    for field in SCORE_ENTRY_FIELDS:
        raw = data.get(field["key"])
        value = None if raw is None else str(raw).strip()
        empty = value == ""

        if not partial and field["required"] and empty:
            errors.append(f"{field['label']} is required.")
            continue

        if not empty:
            if field["type"] == "score":
                try:
                    num = int(raw)
                except (TypeError, ValueError):
                    num = None
                if num not in VALID_SCORES:
                    errors.append(f"Score must be one of: {', '.join(str(x) for x in VALID_SCORES)}.")
            elif field["type"] == "string":
                limit = COMMENT_FIELD_MAX if field["key"] == "comments" else STRING_FIELD_MAX
                if len(value) > limit:
                    errors.append(f"{field['label']} must not exceed {limit} characters.")

    return {"valid": len(errors) == 0, "errors": errors}


def build_score_entry(data, evaluation):
    return {
        "evaluation": evaluation,
        "section": str(data.get("section", "")).strip(),
        "indicator": str(data.get("indicator", "")).strip(),
        "score": int(data.get("score")),
        "comments": str(data.get("comments", "")).strip(),
    }


def apply_score_updates(entry, updates):
    for field in SCORE_ENTRY_FIELDS:
        raw = updates.get(field["key"])
        if raw is not None:
            if field["type"] == "score":
                setattr(entry, "score", int(raw))
            elif field["key"] == "comments":
                entry.comments = str(raw).strip()
            elif field["key"] == "evaluationId":
                entry.evaluation_id = str(raw).strip()
            else:
                setattr(entry, field["key"], str(raw).strip())
    entry.updated_at = datetime.utcnow()
    return entry


def serialize_scale_entry(entry):
    return {
        "score": entry.score,
        "label": entry.label,
        "description": entry.description,
        "createdAt": entry.created_at.isoformat() if entry.created_at else None,
        "updatedAt": entry.updated_at.isoformat() if entry.updated_at else None,
    }


def serialize_score_entry(entry):
    return {
        "id": str(entry.id),
        "evaluationId": str(entry.evaluation_id),
        "section": entry.section,
        "indicator": entry.indicator,
        "score": entry.score,
        "comments": entry.comments,
        "createdAt": entry.created_at.isoformat() if entry.created_at else None,
        "updatedAt": entry.updated_at.isoformat() if entry.updated_at else None,
    }


def compute_summary(queryset):
    total = sum(item.score for item in queryset)
    count = len(queryset)
    return {
        "total": total,
        "count": count,
        "average": round(total / count, 2) if count else 0,
    }
