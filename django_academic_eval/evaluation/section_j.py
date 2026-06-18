"""
Section J: Performance Interpretation
Provides the standardized performance interpretation scale
for mapping scores to performance categories.
"""

INTERPRETATION_SCALE = [
    {"scoreRange": "90-100", "interpretation": "Outstanding"},
    {"scoreRange": "80-89", "interpretation": "Very Good"},
    {"scoreRange": "70-79", "interpretation": "Good"},
    {"scoreRange": "60-69", "interpretation": "Fair"},
    {"scoreRange": "Below 60", "interpretation": "Unsatisfactory"},
]


def serialize_interpretation_scale():
    """Return the standardized performance interpretation scale."""
    return {"scale": INTERPRETATION_SCALE}


def interpret_score(score):
    """
    Interpret a numerical score into a performance category.
    Args:
        score: A numerical score (0-100)
    Returns:
        A string representing the performance interpretation
    """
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
