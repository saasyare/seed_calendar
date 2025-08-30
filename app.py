from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from database import init_db, get_cursor, init_db_tables, get_db
from datetime import datetime, timedelta
import calendar

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key'

init_db(app)
init_db_tables(app)

month_name = {
    1: "January", 2: "February", 3: "March", 4: "April", 5: "May", 6: "June",
    7: "July", 8: "August", 9: "September", 10: "October", 11: "November", 12: "December"
}

def get_calendar_data(year, month):
    cal = calendar.Calendar()
    month_days = cal.monthdatescalendar(year, month)
    return {"weeks": month_days}

app.jinja_env.globals.update(month_name=month_name, get_calendar_data=get_calendar_data)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# User model (to be integrated with database later)
class User(UserMixin):
    def __init__(self, id, username, password):
        self.id = id
        self.username = username
        self.password = password

    @staticmethod
    def get(user_id):
        cursor = get_cursor()
        cursor.execute("SELECT id, username, password FROM users WHERE id = %s", (user_id,))
        user_data = cursor.fetchone()
        cursor.close()
        if user_data:
            return User(user_data[0], user_data[1], user_data[2])
        return None

    @staticmethod
    def get_by_username(username):
        cursor = get_cursor()
        cursor.execute("SELECT id, username, password FROM users WHERE username = %s", (username,))
        user_data = cursor.fetchone()
        cursor.close()
        if user_data:
            return User(user_data[0], user_data[1], user_data[2])
        return None

@login_manager.user_loader
def load_user(user_id):
    return User.get(user_id)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed_password = generate_password_hash(password)

        cursor = get_cursor()
        try:
            cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, hashed_password))
            get_db().commit()
            flash('Registration successful! Please log in.')
            return redirect(url_for('login'))
        except Exception as e:
            flash(f'Registration failed: {e}')
            get_db().rollback()
        finally:
            cursor.close()

    return render_template('register.html')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.get_by_username(username)

        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))  # Redirect to dashboard after login
        else:
            flash('Invalid username or password')

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    cursor = get_cursor()
    # Get all available crops
    cursor.execute("SELECT id, crop_name, planting_month_start, planting_month_end, harvest_time_days FROM crops")
    crops = cursor.fetchall()

    # Get user's planted crops
    cursor.execute(
        "SELECT uc.id, c.crop_name, uc.planting_date, uc.harvest_date, uc.notes "
        "FROM user_crops uc JOIN crops c ON uc.crop_id = c.id WHERE uc.user_id = %s ORDER BY uc.harvest_date ASC",
        (current_user.id,)
    )
    planted_crops = cursor.fetchall()
    cursor.close()

    # Calculate upcoming harvest alerts
    today = datetime.now().date()
    upcoming_harvests = []
    for pc in planted_crops:
        harvest_date = pc[3]
        if harvest_date >= today and (harvest_date - today).days <= 30: # Upcoming within 30 days
            upcoming_harvests.append(pc)

    return render_template('dashboard.html', crops=crops, planted_crops=planted_crops, upcoming_harvests=upcoming_harvests)

@app.route('/calendar')
@login_required
def calendar():
    current_month = datetime.now().month
    current_year = datetime.now().year

    cursor = get_cursor()
    cursor.execute("SELECT id, crop_name, planting_month_start, planting_month_end FROM crops")
    all_crops = cursor.fetchall()
    cursor.close()

    suitable_crops = []
    for crop in all_crops:
        start_month = crop[2]
        end_month = crop[3]
        if start_month <= end_month:
            if start_month <= current_month <= end_month:
                suitable_crops.append(crop)
        else:  # Spans across year end (e.g., Nov-Feb)
            if current_month >= start_month or current_month <= end_month:
                suitable_crops.append(crop)

    # Fetch all user's planted crops for the calendar view
    cursor = get_cursor()
    cursor.execute(
        "SELECT c.crop_name, uc.planting_date, uc.harvest_date "
        "FROM user_crops uc JOIN crops c ON uc.crop_id = c.id WHERE uc.user_id = %s",
        (current_user.id,)
    )
    user_planted_crops = cursor.fetchall()
    cursor.close()

    calendar_events = {}
    for planted_crop in user_planted_crops:
        crop_name = planted_crop[0]
        planting_date = planted_crop[1]
        harvest_date = planted_crop[2]

        # Add planting date to calendar events
        p_date_str = planting_date.strftime('%Y-%m-%d')
        if p_date_str not in calendar_events:
            calendar_events[p_date_str] = []
        calendar_events[p_date_str].append(f'{crop_name} (Planting)')

        # Add harvest date to calendar events
        h_date_str = harvest_date.strftime('%Y-%m-%d')
        if h_date_str not in calendar_events:
            calendar_events[h_date_str] = []
        calendar_events[h_date_str].append(f'{crop_name} (Harvest)')

    return render_template('calendar.html', 
                           current_month=current_month, 
                           current_year=current_year, 
                           suitable_crops=suitable_crops,
                           calendar_events=calendar_events)

@app.route('/add_note/<int:user_crop_id>', methods=['POST'])
@login_required
def add_note(user_crop_id):
    note_content = request.form['note_content']
    cursor = get_cursor()
    try:
        cursor.execute(
            "UPDATE user_crops SET notes = %s WHERE id = %s AND user_id = %s",
            (note_content, user_crop_id, current_user.id)
        )
        get_db().commit()
        flash('Note saved successfully!')
    except Exception as e:
        flash(f'Error saving note: {e}')
        get_db().rollback()
    finally:
        cursor.close()
    return redirect(url_for('dashboard'))

@app.route('/delete_user_crop/<int:user_crop_id>', methods=['POST'])
@login_required
def delete_user_crop(user_crop_id):
    cursor = get_cursor()
    try:
        cursor.execute("DELETE FROM user_crops WHERE id = %s AND user_id = %s", (user_crop_id, current_user.id))
        get_db().commit()
        flash('Planted crop removed successfully!')
    except Exception as e:
        flash(f'Error removing planted crop: {e}')
        get_db().rollback()
    finally:
        cursor.close()
    return redirect(url_for('dashboard'))

@app.route('/add_crop', methods=['GET', 'POST'])
@login_required
def add_crop():
    if request.method == 'POST':
        crop_name = request.form['crop_name']
        planting_month_start = int(request.form['planting_month_start'])
        planting_month_end = int(request.form['planting_month_end'])
        harvest_time_days = int(request.form['harvest_time_days'])

        cursor = get_cursor()
        try:
            cursor.execute(
                "INSERT INTO crops (crop_name, planting_month_start, planting_month_end, harvest_time_days) VALUES (%s, %s, %s, %s)",
                (crop_name, planting_month_start, planting_month_end, harvest_time_days)
            )
            get_db().commit()
            flash('Crop added successfully!')
            return redirect(url_for('dashboard'))
        except Exception as e:
            flash(f'Error adding crop: {e}')
            get_db().rollback()
        finally:
            cursor.close()

    return render_template('add_crop.html')

@app.route('/edit_crop/<int:crop_id>', methods=['GET', 'POST'])
@login_required
def edit_crop(crop_id):
    cursor = get_cursor()
    cursor.execute("SELECT id, crop_name, planting_month_start, planting_month_end, harvest_time_days FROM crops WHERE id = %s", (crop_id,))
    crop = cursor.fetchone()

    if request.method == 'POST':
        crop_name = request.form['crop_name']
        planting_month_start = int(request.form['planting_month_start'])
        planting_month_end = int(request.form['planting_month_end'])
        harvest_time_days = int(request.form['harvest_time_days'])
        try:
            cursor.execute(
                "UPDATE crops SET crop_name = %s, planting_month_start = %s, planting_month_end = %s, harvest_time_days = %s WHERE id = %s",
                (crop_name, planting_month_start, planting_month_end, harvest_time_days, crop_id)
            )
            get_db().commit()
            flash('Crop updated successfully!')
            return redirect(url_for('dashboard'))
        except Exception as e:
            flash(f'Error updating crop: {e}')
            get_db().rollback()
        finally:
            cursor.close()

    cursor.close()
    if crop:
        return render_template('edit_crop.html', crop=crop)
    flash('Crop not found.')
    return redirect(url_for('dashboard'))

@app.route('/delete_crop/<int:crop_id>', methods=['POST'])
@login_required
def delete_crop(crop_id):
    cursor = get_cursor()
    try:
        cursor.execute("DELETE FROM crops WHERE id = %s", (crop_id,))
        get_db().commit()
        flash('Crop deleted successfully!')
    except Exception as e:
        flash(f'Error deleting crop: {e}')
        get_db().rollback()
    finally:
        cursor.close()
    return redirect(url_for('dashboard'))

@app.route('/plant_crop/<int:crop_id>', methods=['POST'])
@login_required
def plant_crop(crop_id):
    planting_date_str = request.form['planting_date']
    planting_date = datetime.strptime(planting_date_str, '%Y-%m-%d').date()

    cursor = get_cursor()
    cursor.execute("SELECT harvest_time_days FROM crops WHERE id = %s", (crop_id,))
    harvest_time_days = cursor.fetchone()[0]
    cursor.close()

    harvest_date = planting_date + timedelta(days=harvest_time_days)

    cursor = get_cursor()
    try:
        cursor.execute(
            "INSERT INTO user_crops (user_id, crop_id, planting_date, harvest_date) VALUES (%s, %s, %s, %s)",
            (current_user.id, crop_id, planting_date, harvest_date)
        )
        get_db().commit()
        flash('Crop planted successfully! Harvest date calculated.')
    except Exception as e:
        flash(f'Error planting crop: {e}')
        get_db().rollback()
    finally:
        cursor.close()
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    app.run(debug=True)
