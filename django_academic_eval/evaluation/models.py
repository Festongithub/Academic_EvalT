import uuid

from django.db import models

from .section_a import ACADEMIC_RANKS
from .section_b import VALID_SCORES


class Student(models.Model):
    name = models.CharField(max_length=128)
    email = models.EmailField(unique=True)
    enrollment_id = models.CharField(max_length=32, unique=True)

    def __str__(self):
        return f"{self.name} ({self.enrollment_id})"


class Course(models.Model):
    code = models.CharField(max_length=16, unique=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.code} - {self.title}"


class Assignment(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='assignments')
    title = models.CharField(max_length=200)
    due_date = models.DateField(null=True, blank=True)
    max_score = models.PositiveSmallIntegerField(default=100)

    def __str__(self):
        return f"{self.title} ({self.course.code})"


class EvaluationCriteria(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='criteria')
    name = models.CharField(max_length=128)
    weight = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name} ({self.course.code})"


class Evaluation(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='evaluations')
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='evaluations')
    score = models.DecimalField(max_digits=6, decimal_places=2)
    feedback = models.TextField(blank=True)
    graded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'assignment')

    def __str__(self):
        return f"{self.student} - {self.assignment}: {self.score}/{self.assignment.max_score}"


class SectionARecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    faculty = models.CharField(max_length=255)
    department = models.CharField(max_length=255)
    lecturer_name = models.CharField(max_length=255)
    academic_rank = models.CharField(max_length=32, choices=[(rank, rank) for rank in ACADEMIC_RANKS])
    evaluation_period = models.CharField(max_length=255)
    evaluator_name = models.CharField(max_length=255)
    evaluation_date = models.DateField(null=True, blank=True)
    staff_number = models.CharField(max_length=255, blank=True, default='')
    employment_type = models.CharField(max_length=255, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.lecturer_name} — {self.academic_rank} ({self.faculty})"


class SectionBScale(models.Model):
    score = models.PositiveSmallIntegerField(primary_key=True)
    label = models.CharField(max_length=255)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-score']

    def __str__(self):
        return f"{self.score} — {self.label}"


class SectionBScore(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    evaluation = models.ForeignKey(SectionARecord, on_delete=models.CASCADE, related_name='section_b_scores')
    section = models.CharField(max_length=64)
    indicator = models.CharField(max_length=255)
    score = models.PositiveSmallIntegerField()
    comments = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.indicator} ({self.section}) — {self.score}"


class SectionDEntry(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    evaluation = models.ForeignKey(SectionARecord, on_delete=models.CASCADE, related_name='section_d_entries')
    indicator = models.CharField(max_length=255, choices=[(indicator, indicator) for indicator in [
        "Publishes in refereed journals",
        "Publishes in journals indexed in recognized databases",
        "Authors books/book chapters/monographs",
        "Participates in academic conferences",
        "Wins research grants/funding",
        "Supervises postgraduate theses/dissertations",
        "Demonstrates research impact and citations",
        "Participates in collaborative/interdisciplinary research",
        "Develops innovations, patents, or policy outputs",
        "Mentors junior scholars and graduate students",
    ]])
    score = models.PositiveSmallIntegerField(choices=[(score, score) for score in VALID_SCORES])
    comments = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('evaluation', 'indicator')

    def __str__(self):
        return f"{self.indicator} — {self.score}"


class SectionEEntry(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    evaluation = models.ForeignKey(SectionARecord, on_delete=models.CASCADE, related_name='section_e_entries')
    indicator = models.CharField(max_length=255, choices=[(indicator, indicator) for indicator in [
        "Participates in national development initiatives",
        "Participates in public lectures/media engagements",
        "Promotes university visibility and partnerships",
    ]])
    score = models.PositiveSmallIntegerField(choices=[(score, score) for score in VALID_SCORES])
    comments = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('evaluation', 'indicator')

    def __str__(self):
        return f"{self.indicator} — {self.score}"


class SectionFEntry(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    evaluation = models.ForeignKey(SectionARecord, on_delete=models.CASCADE, related_name='section_f_entries')
    indicator = models.CharField(max_length=255, choices=[(indicator, indicator) for indicator in [
        "Attends departmental/faculty meetings regularly",
        "Serves in committees and taskforces",
        "Demonstrates effective leadership and teamwork",
        "Adheres to university policies and procedures",
        "Supports quality assurance initiatives",
        "Participates in examination invigilation/moderation",
        "Meets reporting and documentation requirements",
    ]])
    score = models.PositiveSmallIntegerField(choices=[(score, score) for score in VALID_SCORES])
    comments = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('evaluation', 'indicator')

    def __str__(self):
        return f"{self.indicator} — {self.score}"


class SectionGEntry(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    evaluation = models.ForeignKey(SectionARecord, on_delete=models.CASCADE, related_name='section_g_entries')
    indicator = models.CharField(max_length=255, choices=[(indicator, indicator) for indicator in [
        "Upholds academic honesty and integrity",
        "Adheres to the university code of conduct",
        "Maintains professional appearance and behaviour",
        "Demonstrates respect toward students and colleagues",
        "Avoids sexual harassment and discrimination",
        "Observes confidentiality in academic processes",
        "Demonstrates punctuality and reliability",
    ]])
    score = models.PositiveSmallIntegerField(choices=[(score, score) for score in VALID_SCORES])
    comments = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('evaluation', 'indicator')

    def __str__(self):
        return f"{self.indicator} — {self.score}"


class SectionHEntry(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    evaluation = models.ForeignKey(SectionARecord, on_delete=models.CASCADE, related_name='section_h_entries')
    indicator = models.CharField(max_length=255, choices=[(indicator, indicator) for indicator in [
        "Participates in online/blended learning delivery",
        "Complies with internal quality audits",
        "Maintains updated course files and records",
        "Participates in staff development/training programmes",
    ]])
    score = models.PositiveSmallIntegerField(choices=[(score, score) for score in VALID_SCORES])
    comments = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('evaluation', 'indicator')

    def __str__(self):
        return f"{self.indicator} — {self.score}"


class SectionCRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    evaluation = models.ForeignKey(SectionARecord, on_delete=models.CASCADE, related_name='section_c_entries')
    overall_rating = models.PositiveSmallIntegerField(choices=[(score, score) for score in VALID_SCORES])
    overall_comments = models.TextField()
    recommendations = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Section C for {self.evaluation} — {self.overall_rating}"
