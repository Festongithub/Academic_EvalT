from .section_b import VALID_SCORES

SECTION_G_INDICATORS = [
    "Upholds academic honesty and integrity",
    "Adheres to the university code of conduct",
    "Maintains professional appearance and behaviour",
    "Demonstrates respect toward students and colleagues",
    "Avoids sexual harassment and discrimination",
    "Observes confidentiality in academic processes",
    "Demonstrates punctuality and reliability",
]

SECTION_G_FIELDS = [
    {"key": "evaluationId", "label": "Evaluation ID", "required": True, "type": "string"},
    {"key": "indicator", "label": "Indicator", "required": True, "type": "enum", "enum": SECTION_G_INDICATORS},
    {"key": "score", "label": "Score", "required": True, "type": "score"},
    {"key": "comments", "label": "Comments", "required": False, "type": "string"},
]

STRING_MAX = 500


def validate_section_g_entry(data, partial=False):
    errors = []

    for field in SECTION_G_FIELDS:
        raw = data.get(field["key"])
        value = None if raw is None else str(raw).strip()
        empty = value is None or value == ""

        if not partial and field["required"] and empty:
            errors.append(f"{field['label']} is required.")
            continue

        if not empty and value is not None:
            if field["type"] == "enum":
                if value not in field["enum"]:
                    errors.append(f"{field['label']} must be one of: {', '.join(field['enum'])}.")
            elif field["type"] == "score":
                try:
                    num = int(raw)
                except (TypeError, ValueError):
                    num = None
                if num not in VALID_SCORES:
                    errors.append(f"{field['label']} must be one of: {', '.join(str(x) for x in VALID_SCORES)}.")
            elif field["type"] == "string":
                if value and len(value) > STRING_MAX:
                    errors.append(f"{field['label']} must not exceed {STRING_MAX} characters.")

    return {"valid": len(errors) == 0, "errors": errors}


def build_section_g_entry(data, evaluation):
    return {
        "evaluation": evaluation,
        "indicator": str(data.get("indicator", "")).strip(),
        "score": int(data.get("score")),
        "comments": str(data.get("comments", "")).strip(),
    }


def apply_section_g_updates(entry, updates):
    if "indicator" in updates and updates.get("indicator") is not None:
        entry.indicator = str(updates["indicator"]).strip()
    if "score" in updates and updates.get("score") is not None:
        entry.score = int(updates["score"])
    if "comments" in updates and updates.get("comments") is not None:
        entry.comments = str(updates["comments"]).strip()
    return entry


def serialize_section_g_entry(entry):
    return {
        "id": str(entry.id),
        "evaluationId": str(entry.evaluation_id),
        "indicator": entry.indicator,
        "score": entry.score,
        "comments": entry.comments,
        "createdAt": entry.created_at.isoformat() if entry.created_at else None,
        "updatedAt": entry.updated_at.isoformat() if entry.updated_at else None,
    }


def serialize_section_g_indicator():
    return {"indicators": SECTION_G_INDICATORS}


def compute_section_g_summary(queryset):
    total = sum(entry.score for entry in queryset)
    count = len(queryset)
    return {
        "total": total,
        "count": count,
        "average": round(total / count, 2) if count else 0,
    }
