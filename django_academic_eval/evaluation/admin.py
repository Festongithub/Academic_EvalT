from django.contrib import admin

from .models import (
    Assignment,
    Course,
    Evaluation,
    EvaluationCriteria,
    SectionARecord,
    SectionBScale,
    SectionBScore,
    SectionCRecord,
    SectionDEntry,
    SectionEEntry,
    SectionFEntry,
    SectionGEntry,
    SectionHEntry,
    Student,
)


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('name', 'enrollment_id', 'email')
    search_fields = ('name', 'enrollment_id', 'email')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'title')
    search_fields = ('code', 'title')


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'due_date', 'max_score')
    list_filter = ('course',)


@admin.register(EvaluationCriteria)
class EvaluationCriteriaAdmin(admin.ModelAdmin):
    list_display = ('name', 'course', 'weight')
    list_filter = ('course',)


@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = ('student', 'assignment', 'score', 'graded_at')
    list_filter = ('assignment__course',)
    search_fields = ('student__name', 'assignment__title')


@admin.register(SectionARecord)
class SectionARecordAdmin(admin.ModelAdmin):
    list_display = ('lecturer_name', 'academic_rank', 'faculty', 'department', 'evaluation_date', 'created_at')
    list_filter = ('academic_rank', 'faculty', 'department')
    search_fields = ('lecturer_name', 'evaluator_name', 'department')


@admin.register(SectionBScale)
class SectionBScaleAdmin(admin.ModelAdmin):
    list_display = ('score', 'label', 'description')
    ordering = ('-score',)


@admin.register(SectionBScore)
class SectionBScoreAdmin(admin.ModelAdmin):
    list_display = ('evaluation', 'section', 'indicator', 'score', 'created_at')
    list_filter = ('section', 'score')
    search_fields = ('indicator', 'evaluation__lecturer_name')


@admin.register(SectionCRecord)
class SectionCRecordAdmin(admin.ModelAdmin):
    list_display = ('evaluation', 'overall_rating', 'created_at')
    list_filter = ('overall_rating',)
    search_fields = ('evaluation__lecturer_name', 'overall_comments', 'recommendations')


@admin.register(SectionDEntry)
class SectionDEntryAdmin(admin.ModelAdmin):
    list_display = ('evaluation', 'indicator', 'score', 'created_at')
    list_filter = ('indicator', 'score')
    search_fields = ('indicator', 'comments', 'evaluation__lecturer_name')


@admin.register(SectionEEntry)
class SectionEEntryAdmin(admin.ModelAdmin):
    list_display = ('evaluation', 'indicator', 'score', 'created_at')
    list_filter = ('indicator', 'score')
    search_fields = ('indicator', 'comments', 'evaluation__lecturer_name')


@admin.register(SectionFEntry)
class SectionFEntryAdmin(admin.ModelAdmin):
    list_display = ('evaluation', 'indicator', 'score', 'created_at')
    list_filter = ('indicator', 'score')
    search_fields = ('indicator', 'comments', 'evaluation__lecturer_name')


@admin.register(SectionGEntry)
class SectionGEntryAdmin(admin.ModelAdmin):
    list_display = ('evaluation', 'indicator', 'score', 'created_at')
    list_filter = ('indicator', 'score')
    search_fields = ('indicator', 'comments', 'evaluation__lecturer_name')


@admin.register(SectionHEntry)
class SectionHEntryAdmin(admin.ModelAdmin):
    list_display = ('evaluation', 'indicator', 'score', 'created_at')
    list_filter = ('indicator', 'score')
    search_fields = ('indicator', 'comments', 'evaluation__lecturer_name')
