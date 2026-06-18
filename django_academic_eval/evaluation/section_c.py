from .section_b import VALID_SCORES

SECTION_C_FIELDS = [
    {"key": "evaluationId", "label": "Evaluation ID", "required": True, "type": "string"},
    {"key": "overallRating", "label": "Overall Rating", "required": True, "type": "score"},
    {"key": "overallComments", "label": "Overall Comments", "required": True, "type": "string"},
    {"key": "recommendations", "label": "Recommendations", "required": False, "type": "string"},
]

STRING_MAX = 1000


def validate_section_c(data, partial=False):
    errors = []

    for field in SECTION_C_FIELDS:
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
                    errors.append(f"{field['label']} must be one of: {', '.join(str(x) for x in VALID_SCORES)}.")
            elif field["type"] == "string":
                if len(value) > STRING_MAX:
                    errors.append(f"{field['label']} must not exceed {STRING_MAX} characters.")

    return {"valid": len(errors) == 0, "errors": errors}


def build_section_c_record(data, evaluation):
    return {
        "evaluation": evaluation,
        "overall_rating": int(data.get("overallRating")),
        "overall_comments": str(data.get("overallComments", "")).strip(),
        "recommendations": str(data.get("recommendations", "")).strip(),
    }


def apply_section_c_updates(entry, updates):
    if "overallRating" in updates and updates.get("overallRating") is not None:
        entry.overall_rating = int(updates["overallRating"])
    if "overallComments" in updates and updates.get("overallComments") is not None:
        entry.overall_comments = str(updates["overallComments"]).strip()
    if "recommendations" in updates and updates.get("recommendations") is not None:
        entry.recommendations = str(updates["recommendations"]).strip()
    return entry


def serialize_section_c(entry):
    return {
        "id": str(entry.id),
        "evaluationId": str(entry.evaluation_id),
        "overallRating": entry.overall_rating,
        "overallComments": entry.overall_comments,
        "recommendations": entry.recommendations,
        "createdAt": entry.created_at.isoformat() if entry.created_at else None,
        "updatedAt": entry.updated_at.isoformat() if entry.updated_at else None,
    }
