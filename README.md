# Seed Calendar Web App

A simple web application built with Flask and MySQL to help farmers manage their crops, planting schedules, and harvest reminders.

## Features

*   **User Authentication:** Register, log in, and log out functionality.
*   **Crop Management:** Add, edit, and delete crops with details like planting months and harvest time.
*   **Calendar System:** Visualize planting and harvest reminders in a calendar view, highlighting suitable crops for the current month.
*   **Reminder System:** Automatically calculates harvest dates and displays upcoming harvest alerts on the dashboard.
*   **User Notes:** Allows farmers to add custom notes for each planted crop.

## Setup Instructions

### 1. Clone the repository (if applicable)

```bash
git clone <repository-url>
cd seed-calendar-app
```

### 2. Create a Python Virtual Environment (recommended)

```bash
python -m venv venv
.\venv\Scripts\activate  # On Windows
source venv/bin/activate  # On macOS/Linux
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. MySQL Database Setup

1.  **Install MySQL:** Ensure MySQL server is installed and running on your system.
2.  **Configure `database.py`:** Open `database.py` and update the `MYSQL_USER` and `MYSQL_PASSWORD` with your MySQL credentials.

    ```python
    app.config['MYSQL_USER'] = 'your_mysql_username'
    app.config['MYSQL_PASSWORD'] = 'your_mysql_password'
    ```

3.  **Run the SQL script:** The `app.py` script will automatically create the `seed_calendar` database and necessary tables (`users`, `crops`, `user_crops`) when it first runs, using `database.sql`.

### 5. Run the Application

```bash
python app.py
```

The application will be accessible at `http://127.0.0.1:5000/`.

## Usage

1.  **Register:** Create a new user account.
2.  **Login:** Log in with your credentials.
3.  **Dashboard:** View upcoming harvests, your planted crops, and available crops.
4.  **Crop Management:**
    *   Add new crops to the database.
    *   Edit existing crop details.
    *   Delete crops from the database.
5.  **Plant Crops:** From the dashboard, select a crop and a planting date to add it to your planted crops.
6.  **Calendar:** View a monthly calendar highlighting suitable planting months and displaying your planting and harvest events.
7.  **Notes:** Add or edit notes for your planted crops directly from the dashboard.

## Optional: Notifications

(This feature is not implemented in the current version but can be added in the future.)

## Project Structure

```
. # project root
├── app.py
├── requirements.txt
├── database.sql
├── database.py
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── add_crop.html
│   ├── edit_crop.html
│   └── calendar.html
└── static/
    └── # Your static files (CSS, JS, images) go here
```
