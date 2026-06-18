"""
Section I: Overall Performance Summary
Aggregates scores from all evaluated sections (C, D, E, F, G, H)
into a unified summary with maximum and obtained scores.
"""

SECTION_MAPPINGS = {
    "Teaching & Curriculum Delivery": {
        "section": "C",
        "model_name": "SectionCRecord",
        "field": "overall_rating",
    },
    "Research & Innovation": {
        "section": "D",
        "model_name": "SectionDEntry",
        "field": "score",
    },
    "Community Service": {
        "section": "E",
        "model_name": "SectionEEntry",
        "field": "score",
    },
    "Administration & Leadership": {
        "section": "F",
        "model_name": "SectionFEntry",
        "field": "score",
    },
    "Ethics & Professional Conduct": {
        "section": "G",
        "model_name": "SectionGEntry",
        "field": "score",
    },
    "Digital Learning & QA Compliance": {
        "section": "H",
        "model_name": "SectionHEntry",
        "field": "score",
    },
}

SCORE_SCALE = {
    "Outstanding": (90, 100),
    "Very Good": (80, 89),
    "Good": (70, 79),
    "Fair": (60, 69),
    "Unsatisfactory": (0, 59),
}


def compute_section_summary(evaluation_id, SectionCRecord, SectionDEntry, SectionEEntry, SectionFEntry, SectionGEntry, SectionHEntry):
    """
    Compute the overall performance summary for an evaluation.
    Returns aggregated scores from all sections with interpretation.
    """
    summary = {}
    total_score = 0
    section_count = 0

    # Section C: Teaching & Curriculum Delivery
    try:
        section_c = SectionCRecord.objects.get(evaluation_id=evaluation_id)
        section_c_score = section_c.overall_rating * 20  # Scale 1-5 to 20-100
        summary["Teaching & Curriculum Delivery"] = {
            "maximum": 100,
            "obtained": section_c_score,
            "percentage": round((section_c_score / 100) * 100, 2),
        }
        total_score += section_c_score
        section_count += 1
    except SectionCRecord.DoesNotExist:
        summary["Teaching & Curriculum Delivery"] = {
            "maximum": 100,
            "obtained": 0,
            "percentage": 0,
        }

    # Sections D-H: Aggregate from entries
    entry_sections = [
        ("Research & Innovation", SectionDEntry),
        ("Community Service", SectionEEntry),
        ("Administration & Leadership", SectionFEntry),
        ("Ethics & Professional Conduct", SectionGEntry),
        ("Digital Learning & QA Compliance", SectionHEntry),
    ]

    for section_name, model_class in entry_sections:
        entries = model_class.objects.filter(evaluation_id=evaluation_id)
        if entries.exists():
            # Calculate average score and scale to 0-100
            scores = [entry.score for entry in entries]
            average_score = sum(scores) / len(scores) if scores else 0
            scaled_score = (average_score / 5) * 100  # Scale 1-5 to 0-100
            summary[section_name] = {
                "maximum": 100,
                "obtained": round(scaled_score, 2),
                "percentage": round(scaled_score, 2),
            }
            total_score += scaled_score
            section_count += 1
        else:
            summary[section_name] = {
                "maximum": 100,
                "obtained": 0,
                "percentage": 0,
            }

    # Compute overall metrics
    overall_score = (total_score / section_count) if section_count > 0 else 0
    interpretation = interpret_score(overall_score)

    return {
        "sections": summary,
        "overall": {
            "totalScore": round(overall_score, 2),
            "maximumScore": 100,
            "percentage": round(overall_score, 2),
            "interpretation": interpretation,
        },
    }


def interpret_score(score):
    """Interpret a score into a performance category."""
    if 90 <= score <= 100:
        return "Outstanding"
    elif 80 <= score < 90:
        return "Very Good"
    elif 70 <= score < 80:
        return "Good"
    elif 60 <= score < 70:
        return "Fair"
    else:
        return "Unsatisfactory"


def serialize_overall_performance(evaluation_id, SectionCRecord, SectionDEntry, SectionEEntry, SectionFEntry, SectionGEntry, SectionHEntry):
    """Serialize the overall performance summary."""
    summary = compute_section_summary(
        evaluation_id,
        SectionCRecord,
        SectionDEntry,
        SectionEEntry,
        SectionFEntry,
        SectionGEntry,
        SectionHEntry,
    )
    return {
        "evaluationId": str(evaluation_id),
        **summary,
    }
