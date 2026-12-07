# Car Catalog -- Used Car Selling Website

A used-car marketplace project built with **Django**, **Django REST
Framework (DRF)** and **PostgreSQL** for the backend, with a **Flutter**
client.

## Overview

The application provides one login flow for regular users and
administrators. The backend identifies the account's role and protects
features accordingly.

### User features

-   Register and log in.
-   Browse available cars and view their details.
-   Submit a purchase form with buyer details.
-   Manage profile information where profile editing is enabled.

### Administrator features

-   Log in through the same login page.
-   Add and edit car listings.
-   View all cars, including sold cars.
-   View sold-car purchase records and buyer details.
-   Restore sold cars to the available listings.

### Purchase flow

There is no real payment gateway. Submitting the purchase form records
the purchase, creates an order record and changes the car's status to
`sold`. Restoring a car changes its status back to `available`; it
should not delete the previous order history.

## Technology stack

  Area             Technology
  ---------------- -----------------------
  Backend          Python, Django
  API              Django REST Framework
  Authentication   JWT with Simple JWT
  Database         PostgreSQL
  Client           Flutter

## Main backend applications

-   **`user`** -- registration, login-related user functionality and
    user profiles.
-   **`cars`** -- car listings, available-car retrieval and
    administrator car management.
-   **`orders`** -- purchase submission and order records.

## Main data models

### Car

Stores vehicle information such as name, brand, model, year, price,
mileage, transmission, fuel type, description, service record, image
URL, status and creation date.

The `status` field uses: - `available` -- can be browsed and
purchased. - `sold` -- has been purchased and is not included in the
available-car listing.

### Orders

Stores the buyer, purchased car, buyer contact details, address, notes,
purchase date and order status.

### UserProfile

Stores additional information for a Django user, such as phone number,
address and profile picture. The application uses the profile role to
distinguish regular users from administrators.

## Getting started -- Django backend

### Prerequisites

-   Python
-   PostgreSQL
-   Git (if cloning the repository)

### 1. Get the project

``` bash
git clone <repository-url>
cd carCatalogSite
```

If the project is already on your computer, open a terminal in the
folder containing `manage.py`.

### 2. Create and activate a virtual environment

Windows PowerShell:

``` powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Windows Command Prompt:

``` bat
venv\Scripts\activate
```

### 3. Install dependencies

If a `requirements.txt` file exists:

``` bash
python -m pip install -r requirements.txt
```

Otherwise, install the core backend packages:

``` bash
python -m pip install django djangorestframework djangorestframework-simplejwt "psycopg[binary]"
```

Use package versions compatible with the Python and Django versions
configured in the project.

### 4. Create a PostgreSQL database

For example, in the PostgreSQL shell:

``` sql
CREATE DATABASE car_catalog_db;
```

Configure the connection in the Django project's `settings.py`. Example:

``` python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "car_catalog_db",
        "USER": "postgres",
        "PASSWORD": "your_postgres_password",
        "HOST": "localhost",
        "PORT": "5432",
    }
}
```

Replace the example values with your local PostgreSQL credentials. Do
not commit real passwords or Django secret keys to the repository.

### 5. Apply migrations

Run these commands from the directory containing `manage.py`:

``` bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create an administrator account

Create a Django account:

``` bash
python manage.py createsuperuser
```

The website's administrator permissions are based on the project's
`UserProfile` role, which is separate from Django's `is_staff` and
`is_superuser` flags. Ensure the administrator has a profile with
`role='admin'`.

If the profile is not created automatically and your `UserProfile` model
has a `role` field, you can create it through the Django shell:

``` bash
python manage.py shell
```

``` python
from django.contrib.auth.models import User
from user.models import UserProfile

admin_user = User.objects.get(username="your_admin_username")
UserProfile.objects.get_or_create(
    user=admin_user,
    defaults={"role": "admin"}
)
```

If the profile already exists, update its role:

``` python
profile = UserProfile.objects.get(user=admin_user)
profile.role = "admin"
profile.save()
```

Replace the example username. Public registration should not allow users
to assign themselves the administrator role.

### 7. Start the backend

``` bash
python manage.py runserver
```

The development server normally runs at:

``` text
http://127.0.0.1:8000/
```

API routes are mounted under `/api/`. Refer to the project's URL
configuration for the complete endpoint list.

## Authentication

The backend uses JWT authentication. The typical flow is:

1.  The client sends login credentials to the login endpoint.
2.  The backend validates the credentials.
3.  The response returns tokens and, if configured, the user's role.
4.  The client uses the role to show the appropriate user or
    administrator interface.
5.  Protected API requests include the access token:

``` http
Authorization: Bearer <access_token>
```

Frontend role-based navigation is not enough on its own. The backend
must enforce authentication and role permissions on protected endpoints.

## API areas

  Area     Purpose
  -------- --------------------------------------------------------
  Users    Registration, login and profile operations
  Cars     Available-car listing and administrator car management
  Orders   Purchase submission and order information

The administrator car viewset includes a custom restore action. With the
current URL design, an example request is:

``` http
POST /api/cars/admin/cars/<car_id>/restore/
```

Check the actual `urls.py`, views and serializers for the final routes,
required request fields and response formats.

## Important business rules

-   Protected application features require authentication.
-   Regular users must not be allowed to add, edit, delete or restore
    car listings.
-   Administrator APIs must verify the user's administrator role on the
    backend.
-   Public registration must create regular-user accounts only.
-   A purchase should only complete if the car is currently available.
-   A completed purchase creates an order and marks the car as sold.
-   Restoring a car must preserve its previous order records.
-   The application does not process real payments.

## Running the Flutter client

From the Flutter project directory:

``` bash
flutter pub get
flutter run
```

Configure the Flutter app's API base URL so it can reach the Django
backend.

For the standard Android emulator, the host computer is usually
reachable at:

``` text
http://10.0.2.2:8000
```

For a physical Android device, use the computer's local network IP
address and make sure both devices are on a network that allows them to
communicate. Update the base URL for your environment.

## Development notes

-   Run Django commands from the folder containing `manage.py`.
-   Activate the project's virtual environment before installing
    packages or running commands.
-   Keep credentials and secret keys out of source control.
-   Use migrations after changing Django models.
-   Test administrator endpoints using both regular-user and
    administrator accounts.
-   Back up the database before running scripts that replace or delete
    demo data.

## Testing checklist

-   [ ] A new user can register and log in.
-   [ ] Public registration creates a regular-user account.
-   [ ] Unauthenticated users cannot access protected endpoints.
-   [ ] A regular user can retrieve available cars.
-   [ ] A regular user cannot use administrator car-management actions.
-   [ ] An administrator can add and edit cars.
-   [ ] An administrator can view sold cars and buyer information.
-   [ ] A successful purchase creates an order and marks the car as
    sold.
-   [ ] Sold cars are excluded from the available-car listing.
-   [ ] An administrator can restore a sold car.
-   [ ] Restoring a car does not delete its previous order history.

## License

Add the license that applies to this project before publishing the
repository.
