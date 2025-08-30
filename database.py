from flask_mysqldb import MySQL

mysql = MySQL()

def init_db(app):
    app.config['MYSQL_HOST'] = 'localhost'
    app.config['MYSQL_USER'] = 'root'  # Replace with your MySQL username
    app.config['MYSQL_PASSWORD'] = ''  # Replace with your MySQL password
    app.config['MYSQL_DB'] = 'seed_calendar'
    mysql.init_app(app)

def get_db():
    return mysql.connection

def get_cursor():
    return mysql.connection.cursor()

def init_db_tables(app):
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        with open('database.sql', 'r') as f:
            sql_script = f.read()
            # Execute each command separately
            for command in sql_script.split(';'):
                if command.strip():
                    cursor.execute(command)
        db.commit()
        cursor.close()
