import json
import math

from django.db.models import Count, Sum
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import Course, SectionARecord, SectionBScale, SectionBScore, SectionCRecord, SectionDEntry, SectionEEntry, SectionFEntry, SectionGEntry, SectionHEntry
from .section_a import (
    FILTERABLE_FIELDS,
    SORTABLE_FIELDS,
    apply_section_a_updates,
    build_section_a_record,
    map_sort_field,
    serialize_section_a,
    validate_section_a,
)
from .section_b import (
    VALID_SCORES,
    compute_summary,
    serialize_scale_entry,
    serialize_score_entry,
    validate_scale_entry,
    validate_score_entry,
    build_scale_entry,
    build_score_entry,
    apply_score_updates,
)
from .section_c import (
    build_section_c_record,
    validate_section_c,
    apply_section_c_updates,
    serialize_section_c,
)
from .section_d import (
    SECTION_D_INDICATORS,
    build_section_d_entry,
    validate_section_d_entry,
    apply_section_d_updates,
    serialize_section_d_entry,
    serialize_section_d_indicator,
    compute_section_d_summary,
)
from .section_e import (
    SECTION_E_INDICATORS,
    build_section_e_entry,
    validate_section_e_entry,
    apply_section_e_updates,
    serialize_section_e_entry,
    serialize_section_e_indicator,
    compute_section_e_summary,
)
from .section_f import (
    SECTION_F_INDICATORS,
    build_section_f_entry,
    validate_section_f_entry,
    apply_section_f_updates,
    serialize_section_f_entry,
    serialize_section_f_indicator,
    compute_section_f_summary,
)
from .section_g import (
    SECTION_G_INDICATORS,
    build_section_g_entry,
    validate_section_g_entry,
    apply_section_g_updates,
    serialize_section_g_entry,
    serialize_section_g_indicator,
    compute_section_g_summary,
)
from .section_h import (
    SECTION_H_INDICATORS,
    build_section_h_entry,
    validate_section_h_entry,
    apply_section_h_updates,
    serialize_section_h_entry,
    serialize_section_h_indicator,
    compute_section_h_summary,
)
from .section_i import serialize_overall_performance
from .section_j import serialize_interpretation_scale


def json_response(payload, status=200):
    return JsonResponse(payload, status=status)


def success_response(data=None, message="", status=200, meta=None):
    payload = {
        "status": "success",
        "message": message,
        "data": data,
    }
    if meta is not None:
        payload["meta"] = meta
    return json_response(payload, status=status)


def error_response(message, errors=None, status=400):
    payload = {"status": "error", "message": message}
    if errors is not None:
        payload["errors"] = errors
    return json_response(payload, status=status)


def parse_pagination(request):
    try:
        page = max(int(request.GET.get("page", 1)), 1)
    except ValueError:
        page = 1

    try:
        limit = max(int(request.GET.get("limit", 10)), 1)
    except ValueError:
        limit = 10

    offset = (page - 1) * limit
    return page, limit, offset


def build_filters(request):
    mapping = {
        "faculty": "faculty",
        "department": "department",
        "academicRank": "academic_rank",
        "evaluatorName": "evaluator_name",
    }
    filters = {}
    for query_key, model_key in mapping.items():
        value = request.GET.get(query_key)
        if value:
            filters[model_key] = value
    return filters


def home(request):
    courses = Course.objects.all()
    course_list = ''.join(f'<li>{course.code}: {course.title}</li>' for course in courses)
    html = f"""
    <html>
      <head><title>Academic Evaluation Tool</title></head>
      <body>
        <h1>Academic Evaluation Dashboard</h1>
        <p>Welcome to the Django academic evaluation tool.</p>
        <h2>Courses</h2>
        <ul>{course_list or '<li>No courses available</li>'}</ul>
      </body>
    </html>
    """
    return HttpResponse(html)


@csrf_exempt
@require_http_methods(["GET", "POST"])
def section_a_collection(request):
    if request.method == "GET":
        page, limit, offset = parse_pagination(request)
        filters = build_filters(request)

        sort_by = request.GET.get("sortBy")
        model_sort = map_sort_field(sort_by) if sort_by in SORTABLE_FIELDS else "created_at"
        order = request.GET.get("order", "desc")
        ordering = model_sort if order == "asc" else f"-{model_sort}"

        queryset = SectionARecord.objects.filter(**filters).order_by(ordering)
        total = queryset.count()
        items = queryset[offset : offset + limit]
        records = [serialize_section_a(item) for item in items]

        meta = {
            "page": page,
            "limit": limit,
            "total": total,
            "pages": math.ceil(total / limit) if limit else 0,
        }
        return success_response(records, "Records retrieved.", status=200, meta=meta)

    if request.method == "POST":
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return error_response("Invalid JSON.", status=400)

        validation = validate_section_a(data, partial=False)
        if not validation["valid"]:
            return error_response("Validation failed.", validation["errors"], status=400)

        record = SectionARecord.objects.create(**build_section_a_record(data))
        return success_response(serialize_section_a(record), "Section A saved successfully.", status=201)


@csrf_exempt
@require_http_methods(["GET", "PUT", "PATCH", "DELETE"])
def section_a_detail(request, id):
    try:
        record = SectionARecord.objects.get(pk=id)
    except SectionARecord.DoesNotExist:
        return error_response(f"No record found with id: {id}", status=404)

    if request.method == "GET":
        return success_response(serialize_section_a(record), "Record retrieved.")

    try:
        data = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return error_response("Invalid JSON.", status=400)

    if request.method == "PUT":
        validation = validate_section_a(data, partial=False)
        if not validation["valid"]:
            return error_response("Validation failed.", validation["errors"], status=400)

        record = apply_section_a_updates(record, data)
        record.save()
        return success_response(serialize_section_a(record), "Section A updated successfully.")

    if request.method == "PATCH":
        validation = validate_section_a(data, partial=True)
        if not validation["valid"]:
            return error_response("Validation failed.", validation["errors"], status=400)

        record = apply_section_a_updates(record, data)
        record.save()
        return success_response(serialize_section_a(record), "Section A partially updated.")

    if request.method == "DELETE":
        record.delete()
        return success_response(None, "Record deleted.")


@csrf_exempt
@require_http_methods(["GET", "POST"])
def section_b_scale_collection(request):
    if request.method == "GET":
        entries = SectionBScale.objects.all().order_by("-score")
        return success_response([serialize_scale_entry(entry) for entry in entries], "Score scale retrieved.")


@csrf_exempt
@require_http_methods(["GET", "PUT", "PATCH"])
def section_b_scale_detail(request, score):
    try:
        entry = SectionBScale.objects.get(score=score)
    except SectionBScale.DoesNotExist:
        return error_response(f"No scale entry for score: {score}", status=404)

    if request.method == "GET":
        return success_response(serialize_scale_entry(entry), "Scale entry retrieved.")

    try:
        data = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return error_response("Invalid JSON.", status=400)

    validation = validate_scale_entry(data, partial=(request.method == "PATCH"))
    if not validation["valid"]:
        return error_response("Validation failed.", validation["errors"], status=400)

    entry = build_scale_entry(entry, data)
    entry.save()
    return success_response(serialize_scale_entry(entry), "Scale entry updated.")


@csrf_exempt
@require_http_methods(["GET", "POST"])
def section_b_score_collection(request):
    if request.method == "GET":
        evaluation_id = request.GET.get("evaluationId")
        section = request.GET.get("section")
        queryset = SectionBScore.objects.all()
        if evaluation_id:
            queryset = queryset.filter(evaluation_id=evaluation_id)
        if section:
            queryset = queryset.filter(section__iexact=section)

        entries = queryset.order_by("-created_at")
        return success_response([serialize_score_entry(entry) for entry in entries], "Score entries retrieved.", status=200, meta={"total": entries.count()})

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return error_response("Invalid JSON.", status=400)

    validation = validate_score_entry(data, partial=False)
    if not validation["valid"]:
        return error_response("Validation failed.", validation["errors"], status=400)

    try:
        evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
    except SectionARecord.DoesNotExist:
        return error_response("Evaluation record not found.", status=404)

    score = SectionBScore.objects.create(**build_score_entry(data, evaluation))
    return success_response(serialize_score_entry(score), "Score entry saved.", status=201)


@csrf_exempt
@require_http_methods(["GET"])
def section_b_score_summary(request, evaluation_id):
    queryset = SectionBScore.objects.filter(evaluation_id=evaluation_id)
    summary = compute_summary(list(queryset))
    return success_response({"evaluationId": str(evaluation_id), **summary}, "Score summary retrieved.")


@csrf_exempt
@require_http_methods(["GET", "PUT", "PATCH", "DELETE"])
def section_b_score_detail(request, id):
    try:
        score_entry = SectionBScore.objects.get(pk=id)
    except SectionBScore.DoesNotExist:
        return error_response(f"No score entry found with id: {id}", status=404)

    if request.method == "GET":
        return success_response(serialize_score_entry(score_entry), "Score entry retrieved.")

    try:
        data = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return error_response("Invalid JSON.", status=400)

    if request.method in ["PUT", "PATCH"]:
        validation = validate_score_entry(data, partial=(request.method == "PATCH"))
        if not validation["valid"]:
            return error_response("Validation failed.", validation["errors"], status=400)

        score_entry = apply_score_updates(score_entry, data)
        score_entry.save()
        return success_response(serialize_score_entry(score_entry), "Score entry updated.")

    if request.method == "DELETE":
        score_entry.delete()
        return success_response(None, "Score entry deleted.")


@csrf_exempt
@require_http_methods(["GET", "POST"])
def section_c_collection(request):
    if request.method == "GET":
        evaluation_id = request.GET.get("evaluationId")
        queryset = SectionCRecord.objects.all()
        if evaluation_id:
            queryset = queryset.filter(evaluation_id=evaluation_id)
        entries = queryset.order_by("-created_at")
        return success_response(
            [serialize_section_c(entry) for entry in entries],
            "Section C entries retrieved.",
            status=200,
            meta={"total": entries.count()},
        )

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return error_response("Invalid JSON.", status=400)

    validation = validate_section_c(data, partial=False)
    if not validation["valid"]:
        return error_response("Validation failed.", validation["errors"], status=400)

    try:
        evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
    except SectionARecord.DoesNotExist:
        return error_response("Evaluation record not found.", status=404)

    record = SectionCRecord.objects.create(**build_section_c_record(data, evaluation))
    return success_response(serialize_section_c(record), "Section C saved successfully.", status=201)


@csrf_exempt
@require_http_methods(["GET", "PUT", "PATCH", "DELETE"])
def section_c_detail(request, id):
    try:
        record = SectionCRecord.objects.get(pk=id)
    except SectionCRecord.DoesNotExist:
        return error_response(f"No Section C record found with id: {id}", status=404)

    if request.method == "GET":
        return success_response(serialize_section_c(record), "Section C record retrieved.")

    try:
        data = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return error_response("Invalid JSON.", status=400)

    if request.method == "PUT":
        validation = validate_section_c(data, partial=False)
        if not validation["valid"]:
            return error_response("Validation failed.", validation["errors"], status=400)

        try:
            evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
        except SectionARecord.DoesNotExist:
            return error_response("Evaluation record not found.", status=404)

        record.evaluation = evaluation
        record = apply_section_c_updates(record, data)
        record.save()
        return success_response(serialize_section_c(record), "Section C updated successfully.")

    if request.method == "PATCH":
        validation = validate_section_c(data, partial=True)
        if not validation["valid"]:
            return error_response("Validation failed.", validation["errors"], status=400)

        if data.get("evaluationId"):
            try:
                evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
            except SectionARecord.DoesNotExist:
                return error_response("Evaluation record not found.", status=404)
            record.evaluation = evaluation

        record = apply_section_c_updates(record, data)
        record.save()
        return success_response(serialize_section_c(record), "Section C partially updated.")

    if request.method == "DELETE":
        record.delete()
        return success_response(None, "Section C record deleted.")


@csrf_exempt
@require_http_methods(["GET"])
def section_d_indicators(request):
    return success_response(serialize_section_d_indicator(), "Section D indicators retrieved.")


@csrf_exempt
@require_http_methods(["GET", "POST"])
def section_d_collection(request):
    if request.method == "GET":
        evaluation_id = request.GET.get("evaluationId")
        queryset = SectionDEntry.objects.all()
        if evaluation_id:
            queryset = queryset.filter(evaluation_id=evaluation_id)
        entries = queryset.order_by("-created_at")
        return success_response(
            [serialize_section_d_entry(entry) for entry in entries],
            "Section D entries retrieved.",
            status=200,
            meta={"total": entries.count()},
        )

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return error_response("Invalid JSON.", status=400)

    validation = validate_section_d_entry(data, partial=False)
    if not validation["valid"]:
        return error_response("Validation failed.", validation["errors"], status=400)

    try:
        evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
    except SectionARecord.DoesNotExist:
        return error_response("Evaluation record not found.", status=404)

    record = SectionDEntry.objects.create(**build_section_d_entry(data, evaluation))
    return success_response(serialize_section_d_entry(record), "Section D entry saved successfully.", status=201)


@csrf_exempt
@require_http_methods(["GET"])
def section_d_summary(request, evaluation_id):
    queryset = SectionDEntry.objects.filter(evaluation_id=evaluation_id)
    summary = compute_section_d_summary(list(queryset))
    return success_response({"evaluationId": str(evaluation_id), **summary}, "Section D summary retrieved.")


@csrf_exempt
@require_http_methods(["GET", "PUT", "PATCH", "DELETE"])
def section_d_detail(request, id):
    try:
        record = SectionDEntry.objects.get(pk=id)
    except SectionDEntry.DoesNotExist:
        return error_response(f"No Section D entry found with id: {id}", status=404)

    if request.method == "GET":
        return success_response(serialize_section_d_entry(record), "Section D entry retrieved.")

    try:
        data = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return error_response("Invalid JSON.", status=400)

    if request.method == "PUT":
        validation = validate_section_d_entry(data, partial=False)
        if not validation["valid"]:
            return error_response("Validation failed.", validation["errors"], status=400)

        try:
            evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
        except SectionARecord.DoesNotExist:
            return error_response("Evaluation record not found.", status=404)

        record.evaluation = evaluation
        record = apply_section_d_updates(record, data)
        record.save()
        return success_response(serialize_section_d_entry(record), "Section D entry updated successfully.")

    if request.method == "PATCH":
        validation = validate_section_d_entry(data, partial=True)
        if not validation["valid"]:
            return error_response("Validation failed.", validation["errors"], status=400)

        if data.get("evaluationId"):
            try:
                evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
            except SectionARecord.DoesNotExist:
                return error_response("Evaluation record not found.", status=404)
            record.evaluation = evaluation

        record = apply_section_d_updates(record, data)
        record.save()
        return success_response(serialize_section_d_entry(record), "Section D entry partially updated.")

    if request.method == "DELETE":
        record.delete()
        return success_response(None, "Section D entry deleted.")


@csrf_exempt
@require_http_methods(["GET"])
def section_e_indicators(request):
    return success_response(serialize_section_e_indicator(), "Section E indicators retrieved.")


@csrf_exempt
@require_http_methods(["GET", "POST"])
def section_e_collection(request):
    if request.method == "GET":
        evaluation_id = request.GET.get("evaluationId")
        queryset = SectionEEntry.objects.all()
        if evaluation_id:
            queryset = queryset.filter(evaluation_id=evaluation_id)
        entries = queryset.order_by("-created_at")
        return success_response(
            [serialize_section_e_entry(entry) for entry in entries],
            "Section E entries retrieved.",
            status=200,
            meta={"total": entries.count()},
        )

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return error_response("Invalid JSON.", status=400)

    validation = validate_section_e_entry(data, partial=False)
    if not validation["valid"]:
        return error_response("Validation failed.", validation["errors"], status=400)

    try:
        evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
    except SectionARecord.DoesNotExist:
        return error_response("Evaluation record not found.", status=404)

    record = SectionEEntry.objects.create(**build_section_e_entry(data, evaluation))
    return success_response(serialize_section_e_entry(record), "Section E entry saved successfully.", status=201)


@csrf_exempt
@require_http_methods(["GET"])
def section_e_summary(request, evaluation_id):
    queryset = SectionEEntry.objects.filter(evaluation_id=evaluation_id)
    summary = compute_section_e_summary(list(queryset))
    return success_response({"evaluationId": str(evaluation_id), **summary}, "Section E summary retrieved.")


@csrf_exempt
@require_http_methods(["GET", "PUT", "PATCH", "DELETE"])
def section_e_detail(request, id):
    try:
        record = SectionEEntry.objects.get(pk=id)
    except SectionEEntry.DoesNotExist:
        return error_response(f"No Section E entry found with id: {id}", status=404)

    if request.method == "GET":
        return success_response(serialize_section_e_entry(record), "Section E entry retrieved.")

    try:
        data = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return error_response("Invalid JSON.", status=400)

    if request.method == "PUT":
        validation = validate_section_e_entry(data, partial=False)
        if not validation["valid"]:
            return error_response("Validation failed.", validation["errors"], status=400)

        try:
            evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
        except SectionARecord.DoesNotExist:
            return error_response("Evaluation record not found.", status=404)

        record.evaluation = evaluation
        record = apply_section_e_updates(record, data)
        record.save()
        return success_response(serialize_section_e_entry(record), "Section E entry updated successfully.")

    if request.method == "PATCH":
        validation = validate_section_e_entry(data, partial=True)
        if not validation["valid"]:
            return error_response("Validation failed.", validation["errors"], status=400)

        if data.get("evaluationId"):
            try:
                evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
            except SectionARecord.DoesNotExist:
                return error_response("Evaluation record not found.", status=404)
            record.evaluation = evaluation

        record = apply_section_e_updates(record, data)
        record.save()
        return success_response(serialize_section_e_entry(record), "Section E entry partially updated.")

    if request.method == "DELETE":
        record.delete()
        return success_response(None, "Section E entry deleted.")


@csrf_exempt
@require_http_methods(["GET"])
def section_f_indicators(request):
    return success_response(serialize_section_f_indicator(), "Section F indicators retrieved.")


@csrf_exempt
@require_http_methods(["GET", "POST"])
def section_f_collection(request):
    if request.method == "GET":
        evaluation_id = request.GET.get("evaluationId")
        queryset = SectionFEntry.objects.all()
        if evaluation_id:
            queryset = queryset.filter(evaluation_id=evaluation_id)
        entries = queryset.order_by("-created_at")
        return success_response(
            [serialize_section_f_entry(entry) for entry in entries],
            "Section F entries retrieved.",
            status=200,
            meta={"total": entries.count()},
        )

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return error_response("Invalid JSON.", status=400)

    validation = validate_section_f_entry(data, partial=False)
    if not validation["valid"]:
        return error_response("Validation failed.", validation["errors"], status=400)

    try:
        evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
    except SectionARecord.DoesNotExist:
        return error_response("Evaluation record not found.", status=404)

    record = SectionFEntry.objects.create(**build_section_f_entry(data, evaluation))
    return success_response(serialize_section_f_entry(record), "Section F entry saved successfully.", status=201)


@csrf_exempt
@require_http_methods(["GET"])
def section_f_summary(request, evaluation_id):
    queryset = SectionFEntry.objects.filter(evaluation_id=evaluation_id)
    summary = compute_section_f_summary(list(queryset))
    return success_response({"evaluationId": str(evaluation_id), **summary}, "Section F summary retrieved.")


@csrf_exempt
@require_http_methods(["GET", "PUT", "PATCH", "DELETE"])
def section_f_detail(request, id):
    try:
        record = SectionFEntry.objects.get(pk=id)
    except SectionFEntry.DoesNotExist:
        return error_response(f"No Section F entry found with id: {id}", status=404)

    if request.method == "GET":
        return success_response(serialize_section_f_entry(record), "Section F entry retrieved.")

    try:
        data = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return error_response("Invalid JSON.", status=400)

    if request.method == "PUT":
        validation = validate_section_f_entry(data, partial=False)
        if not validation["valid"]:
            return error_response("Validation failed.", validation["errors"], status=400)

        try:
            evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
        except SectionARecord.DoesNotExist:
            return error_response("Evaluation record not found.", status=404)

        record.evaluation = evaluation
        record = apply_section_f_updates(record, data)
        record.save()
        return success_response(serialize_section_f_entry(record), "Section F entry updated successfully.")

    if request.method == "PATCH":
        validation = validate_section_f_entry(data, partial=True)
        if not validation["valid"]:
            return error_response("Validation failed.", validation["errors"], status=400)

        if data.get("evaluationId"):
            try:
                evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
            except SectionARecord.DoesNotExist:
                return error_response("Evaluation record not found.", status=404)
            record.evaluation = evaluation

        record = apply_section_f_updates(record, data)
        record.save()
        return success_response(serialize_section_f_entry(record), "Section F entry partially updated.")

    if request.method == "DELETE":
        record.delete()
        return success_response(None, "Section F entry deleted.")


@csrf_exempt
@require_http_methods(["GET"])
def section_g_indicators(request):
    return success_response(serialize_section_g_indicator(), "Section G indicators retrieved.")


@csrf_exempt
@require_http_methods(["GET", "POST"])
def section_g_collection(request):
    if request.method == "GET":
        evaluation_id = request.GET.get("evaluationId")
        queryset = SectionGEntry.objects.all()
        if evaluation_id:
            queryset = queryset.filter(evaluation_id=evaluation_id)
        entries = queryset.order_by("-created_at")
        return success_response(
            [serialize_section_g_entry(entry) for entry in entries],
            "Section G entries retrieved.",
            status=200,
            meta={"total": entries.count()},
        )

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return error_response("Invalid JSON.", status=400)

    validation = validate_section_g_entry(data, partial=False)
    if not validation["valid"]:
        return error_response("Validation failed.", validation["errors"], status=400)

    try:
        evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
    except SectionARecord.DoesNotExist:
        return error_response("Evaluation record not found.", status=404)

    record = SectionGEntry.objects.create(**build_section_g_entry(data, evaluation))
    return success_response(serialize_section_g_entry(record), "Section G entry saved successfully.", status=201)


@csrf_exempt
@require_http_methods(["GET"])
def section_g_summary(request, evaluation_id):
    queryset = SectionGEntry.objects.filter(evaluation_id=evaluation_id)
    summary = compute_section_g_summary(list(queryset))
    return success_response({"evaluationId": str(evaluation_id), **summary}, "Section G summary retrieved.")


@csrf_exempt
@require_http_methods(["GET", "PUT", "PATCH", "DELETE"])
def section_g_detail(request, id):
    try:
        record = SectionGEntry.objects.get(pk=id)
    except SectionGEntry.DoesNotExist:
        return error_response(f"No Section G entry found with id: {id}", status=404)

    if request.method == "GET":
        return success_response(serialize_section_g_entry(record), "Section G entry retrieved.")

    try:
        data = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return error_response("Invalid JSON.", status=400)

    if request.method == "PUT":
        validation = validate_section_g_entry(data, partial=False)
        if not validation["valid"]:
            return error_response("Validation failed.", validation["errors"], status=400)

        try:
            evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
        except SectionARecord.DoesNotExist:
            return error_response("Evaluation record not found.", status=404)

        record.evaluation = evaluation
        record = apply_section_g_updates(record, data)
        record.save()
        return success_response(serialize_section_g_entry(record), "Section G entry updated successfully.")

    if request.method == "PATCH":
        validation = validate_section_g_entry(data, partial=True)
        if not validation["valid"]:
            return error_response("Validation failed.", validation["errors"], status=400)

        if data.get("evaluationId"):
            try:
                evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
            except SectionARecord.DoesNotExist:
                return error_response("Evaluation record not found.", status=404)
            record.evaluation = evaluation

        record = apply_section_g_updates(record, data)
        record.save()
        return success_response(serialize_section_g_entry(record), "Section G entry partially updated.")

    if request.method == "DELETE":
        record.delete()
        return success_response(None, "Section G entry deleted.")


@csrf_exempt
@require_http_methods(["GET"])
def section_h_indicators(request):
    return success_response(serialize_section_h_indicator(), "Section H indicators retrieved.")


@csrf_exempt
@require_http_methods(["GET", "POST"])
def section_h_collection(request):
    if request.method == "GET":
        evaluation_id = request.GET.get("evaluationId")
        queryset = SectionHEntry.objects.all()
        if evaluation_id:
            queryset = queryset.filter(evaluation_id=evaluation_id)
        entries = queryset.order_by("-created_at")
        return success_response(
            [serialize_section_h_entry(entry) for entry in entries],
            "Section H entries retrieved.",
            status=200,
            meta={"total": entries.count()},
        )

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return error_response("Invalid JSON.", status=400)

    validation = validate_section_h_entry(data, partial=False)
    if not validation["valid"]:
        return error_response("Validation failed.", validation["errors"], status=400)

    try:
        evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
    except SectionARecord.DoesNotExist:
        return error_response("Evaluation record not found.", status=404)

    record = SectionHEntry.objects.create(**build_section_h_entry(data, evaluation))
    return success_response(serialize_section_h_entry(record), "Section H entry saved successfully.", status=201)


@csrf_exempt
@require_http_methods(["GET"])
def section_h_summary(request, evaluation_id):
    queryset = SectionHEntry.objects.filter(evaluation_id=evaluation_id)
    summary = compute_section_h_summary(list(queryset))
    return success_response({"evaluationId": str(evaluation_id), **summary}, "Section H summary retrieved.")


@csrf_exempt
@require_http_methods(["GET", "PUT", "PATCH", "DELETE"])
def section_h_detail(request, id):
    try:
        record = SectionHEntry.objects.get(pk=id)
    except SectionHEntry.DoesNotExist:
        return error_response(f"No Section H entry found with id: {id}", status=404)

    if request.method == "GET":
        return success_response(serialize_section_h_entry(record), "Section H entry retrieved.")

    try:
        data = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return error_response("Invalid JSON.", status=400)

    if request.method == "PUT":
        validation = validate_section_h_entry(data, partial=False)
        if not validation["valid"]:
            return error_response("Validation failed.", validation["errors"], status=400)

        try:
            evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
        except SectionARecord.DoesNotExist:
            return error_response("Evaluation record not found.", status=404)

        record.evaluation = evaluation
        record = apply_section_h_updates(record, data)
        record.save()
        return success_response(serialize_section_h_entry(record), "Section H entry updated successfully.")

    if request.method == "PATCH":
        validation = validate_section_h_entry(data, partial=True)
        if not validation["valid"]:
            return error_response("Validation failed.", validation["errors"], status=400)

        if data.get("evaluationId"):
            try:
                evaluation = SectionARecord.objects.get(pk=data.get("evaluationId"))
            except SectionARecord.DoesNotExist:
                return error_response("Evaluation record not found.", status=404)
            record.evaluation = evaluation

        record = apply_section_h_updates(record, data)
        record.save()
        return success_response(serialize_section_h_entry(record), "Section H entry partially updated.")

    if request.method == "DELETE":
        record.delete()
        return success_response(None, "Section H entry deleted.")


@csrf_exempt
@require_http_methods(["GET"])
def section_i_overall(request, evaluation_id):
    """
    Compute and return the overall performance summary for an evaluation.
    Aggregates scores from sections C, D, E, F, G, and H.
    """
    try:
        evaluation = SectionARecord.objects.get(pk=evaluation_id)
    except SectionARecord.DoesNotExist:
        return error_response("Evaluation record not found.", status=404)

    performance = serialize_overall_performance(
        evaluation_id,
        SectionCRecord,
        SectionDEntry,
        SectionEEntry,
        SectionFEntry,
        SectionGEntry,
        SectionHEntry,
    )
    return success_response(performance, "Overall performance summary retrieved.")


@csrf_exempt
@require_http_methods(["GET"])
def section_j_interpretation_scale(request):
    """
    Return the standardized performance interpretation scale.
    This provides the reference table for score ranges and their meanings.
    """
    scale = serialize_interpretation_scale()
    return success_response(scale, "Performance interpretation scale retrieved.")

