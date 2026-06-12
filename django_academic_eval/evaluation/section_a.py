import re
from datetime import datetime

from django.utils.dateparse import parse_date

DATE_REGEX = re.compile(r'^\d{4}-\d{2}-\d{2}$')

ACADEMIC_RANKS = [
    "Tutorial Fellow",
    "Lecturer",
    "Senior Lecturer",
    "Associate Professor",
    "Professor",
]

SECTION_A_FIELDS = [
    {"key": "faculty",          "label": "Faculty / School",      "required": True,  "type": "string"},
    {"key": "department",       "label": "Department",            "required": True,  "type": "string"},
    {"key": "lecturerName",     "label": "Name of Lecturer",      "required": True,  "type": "string"},
    {"key": "academicRank",     "label": "Academic Rank",         "required": True,  "type": "enum",   "enum": ACADEMIC_RANKS},
    {"key": "evaluationPeriod", "label": "Evaluation Period",     "required": True,  "type": "string"},
    {"key": "evaluatorName",    "label": "Evaluator / Supervisor", "required": True,  "type": "string"},
    {"key": "evaluationDate",   "label": "Date of Evaluation",    "required": True,  "type": "date"},
    {"key": "staffNumber",      "label": "Staff Number",          "required": False, "type": "string"},
    {"key": "employmentType",   "label": "Employment Type",       "required": False, "type": "string"},
]

FILTERABLE_FIELDS = ["faculty", "department", "academicRank", "evaluatorName"]
SORTABLE_FIELDS = ["lecturerName", "faculty", "department", "evaluationDate", "createdAt"]

FIELD_NAME_MAP = {
    "faculty": "faculty",
    "department": "department",
    "lecturerName": "lecturer_name",
    "academicRank": "academic_rank",
    "evaluationPeriod": "evaluation_period",
    "evaluatorName": "evaluator_name",
    "evaluationDate": "evaluation_date",
    "staffNumber": "staff_number",
    "employmentType": "employment_type",
}

MODEL_TO_JSON = {
    "faculty": "faculty",
    "department": "department",
    "lecturer_name": "lecturerName",
    "academic_rank": "academicRank",
    "evaluation_period": "evaluationPeriod",
    "evaluator_name": "evaluatorName",
    "evaluation_date": "evaluationDate",
    "staff_number": "staffNumber",
    "employment_type": "employmentType",
}


def _clean_value(field, raw):
    if raw is None:
        return None

    value = str(raw).strip()
    if field["type"] == "date":
        if value == "":
            return None
        return parse_date(value)
    return value


def validate_section_a(data, partial=False):
    errors = []

    for field in SECTION_A_FIELDS:
        raw = data.get(field["key"])
        value = None if raw is None else str(raw).strip()
        empty = value == ""

        if not partial and field["required"] and empty:
            errors.append(f"{field['label']} is required.")
            continue

        if not empty:
            if field["type"] == "enum":
                if value not in field["enum"]:
                    errors.append(f"{field['label']} must be one of: {', '.join(field['enum'])}.")
            elif field["type"] == "date":
                if not DATE_REGEX.match(value):
                    errors.append(f"{field['label']} must be in YYYY-MM-DD format.")
                elif parse_date(value) is None:
                    errors.append(f"{field['label']} is not a valid date.")
            elif field["type"] == "string":
                if len(value) > 255:
                    errors.append(f"{field['label']} must not exceed 255 characters.")

    return {"valid": len(errors) == 0, "errors": errors}


def build_section_a_record(data):
    record = {}

    for field in SECTION_A_FIELDS:
        raw = data.get(field["key"])
        if raw is not None:
            record[FIELD_NAME_MAP[field["key"]]] = _clean_value(field, raw)

    return record


def apply_section_a_updates(record, updates):
    for field in SECTION_A_FIELDS:
        if field["key"] in updates:
            raw = updates[field["key"]]
            setattr(record, FIELD_NAME_MAP[field["key"]], _clean_value(field, raw))
    return record


def serialize_section_a(record):
    result = {
        "id": str(record.id),
        "createdAt": record.created_at.isoformat() if record.created_at else None,
        "updatedAt": record.updated_at.isoformat() if record.updated_at else None,
    }
    for model_field, json_field in MODEL_TO_JSON.items():
        value = getattr(record, model_field)
        if model_field == "evaluation_date" and value is not None:
            result[json_field] = value.isoformat()
        else:
            result[json_field] = value
    return result


def map_sort_field(sort_by):
    return {
        "lecturerName": "lecturer_name",
        "faculty": "faculty",
        "department": "department",
        "evaluationDate": "evaluation_date",
        "createdAt": "created_at",
    }.get(sort_by, "created_at")
