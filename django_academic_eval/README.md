# Django Academic Evaluation Tool

This Django project provides an academic evaluation backend with data models for students, courses, assignments, rubric criteria, and evaluations.

## Setup

1. Activate the virtual environment:
   - `cd django_academic_eval`
   - `source ../.venv/bin/activate`

2. Apply migrations:
   - `python manage.py migrate`

3. Create a superuser to access the admin:
   - `python manage.py createsuperuser`

4. Run the development server:
   - `python manage.py runserver`

## App structure

- `evaluation`: app containing models and a basic homepage
- `academic_eval_django`: Django project configuration

## Next steps

- Add evaluation forms and APIs
- Build templates or a frontend for grading workflows
- Add authentication and permissions for instructors and students
