from django.apps import AppConfig
from django.db.models.signals import post_migrate


class EvaluationConfig(AppConfig):
    name = 'evaluation'

    def ready(self):
        from .models import SectionBScale
        from .section_b import SCORE_SCALE

        def seed_section_b_scale(sender, **kwargs):
            for entry in SCORE_SCALE:
                SectionBScale.objects.update_or_create(
                    score=entry['score'],
                    defaults={
                        'label': entry['label'],
                        'description': entry['description'],
                    },
                )

        post_migrate.connect(seed_section_b_scale, sender=self)
