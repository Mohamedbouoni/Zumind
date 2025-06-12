# Create and apply migrations

python manage.py makemigrations botserver
python manage.py makemigrations botscheduler

python manage.py migrate
python manage.py migrate django_celery_beat
python manage.py makemigrations botserver
python manage.py makemigrations botscheduler

# Optional: Create a superuser to access admin
# python manage.py createsuperuser
