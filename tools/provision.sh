# Create and apply migrations
python manage.py makemigrations botserver
python manage.py migrate

# Optional: Create a superuser to access admin
python manage.py createsuperuser
