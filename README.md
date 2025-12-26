# MovieHub - Movie Management System

A comprehensive movie management website with user authentication, movie listings, booking system, and admin panel using Flask and MySQL.

## Features

- User authentication (login, register, profile management)
- Movie browsing and detailed information
- Theater and showings management
- Seat selection and booking system
- Admin panel for managing movies, actors, genres, theaters, and users
- MySQL database with stored procedures, triggers, and views

## Setup Instructions for Local Development

### Prerequisites

- Python 3.11 or higher
- MySQL Server
- pip (Python package manager)

### Installation Steps

1. **Clone the repository** to your local machine

2. **Create a MySQL database**:
   ```sql
   CREATE DATABASE moviedb;
   ```

3. **Set up your environment**:
   - Copy the `.env.example` file to `.env`
   - Edit the `.env` file with your MySQL credentials:
     ```
     DB_USERNAME=your_mysql_username
     DB_PASSWORD=your_mysql_password
     DB_HOST=localhost
     DB_NAME=moviedb
     DB_TYPE=mysql
     SESSION_SECRET=your_secret_key_here
     ```

4. **Install required packages**:
   ```
   pip install -r requirements.txt
   ```

5. **Initialize the database**:
   ```
   python init_db.py
   ```
   This will:
   - Create all the database tables
   - Set up stored procedures, triggers, and views

6. **Run the application**:
   ```
   python main.py
   ```

7. **Access the website** at `http://localhost:5000`

8. **Create an admin user**:
   - Register a new user through the website
   - Make the user an admin by running this SQL command:
     ```sql
     UPDATE user SET is_admin = 1 WHERE id = 1;
     ```

## Folder Structure

```
├── mysql_scripts      # MySQL initialization scripts
│   └── setup.sql
├── static             # Static files (CSS, JS, images)
│   ├── css
│   │   └── style.css
│   └── js
│       ├── booking.js
│       └── main.js
├── templates          # HTML templates
│   ├── admin          # Admin panel templates
│   │   └── ...
│   ├── base.html
│   ├── index.html
│   └── ...
├── .env               # Environment variables
├── admin.py           # Admin panel routes
├── app.py             # Flask application setup
├── auth.py            # Authentication routes
├── booking.py         # Booking functionality
├── database.py        # Database utilities
├── forms.py           # WTForms definitions
├── init_db.py         # Database initialization script
├── main.py            # Main application entry point
├── models.py          # SQLAlchemy models
└── routes.py          # Main routes
```

## Technologies Used

- **Backend**: Flask, SQLAlchemy, Flask-Login, Flask-WTF
- **Frontend**: Bootstrap, JavaScript, jQuery
- **Database**: MySQL
- **Others**: WTForms, Werkzeug, email-validator

## Notes for Local Development

1. The application uses the `dotenv` package to load environment variables from the `.env` file.

2. For MySQL database initialization, custom SQL scripts containing stored procedures, triggers, and views are executed through the `init_db.py` script.

3. To update the database schema, modify the models in `models.py` and run:
   ```
   python init_db.py
   ```

4. Set `DEBUG=True` in the `.env` file for development mode.