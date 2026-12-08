import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.db import connection

with connection.cursor() as cursor:
    cursor.execute(
        """
        SELECT table_name, column_name, data_type, character_maximum_length
        FROM information_schema.columns
        WHERE (table_name = 'cars_car' AND column_name = 'image_url')
           OR (table_name = 'user_userprofile' AND column_name = 'profile_picture')
        """
    )
    print("columns", cursor.fetchall())
    cursor.execute("SELECT id, image_url FROM cars_car")
    print("cars", cursor.fetchall())
    cursor.execute("SELECT id, profile_picture FROM user_userprofile")
    print("profiles", cursor.fetchall())
    cursor.execute(
        "SELECT app, name FROM django_migrations WHERE app IN ('cars', 'user') ORDER BY app, id"
    )
    print("migrations", cursor.fetchall())
