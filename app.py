from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)


# Database connection
def get_db_connection():
    conn = sqlite3.connect('records.db')
    conn.row_factory = sqlite3.Row
    return conn


# Create and update database table
def create_table():
    conn = get_db_connection()

    conn.execute('''
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL DEFAULT 0,
            age_group TEXT,
            course TEXT NOT NULL,
            college TEXT NOT NULL,
            city TEXT,
            skills TEXT,
            interests TEXT,
            achievements TEXT,
            about TEXT
        )
    ''')

    # Add new columns to an existing database
    existing_columns = [
        row['name']
        for row in conn.execute(
            "PRAGMA table_info(records)"
        ).fetchall()
    ]

    new_columns = {
        'age_group': 'TEXT',
        'city': 'TEXT',
        'interests': 'TEXT',
        'achievements': 'TEXT'
    }

    for column, data_type in new_columns.items():
        if column not in existing_columns:
            conn.execute(
                f'ALTER TABLE records ADD COLUMN {column} {data_type}'
            )

    conn.commit()
    conn.close()


# Home page
@app.route('/')
def home():
    return render_template('index.html')


# Add profile
@app.route('/add-record', methods=['GET', 'POST'])
def add_record():

    if request.method == 'POST':

        name = request.form.get('name', '').strip()
        age_group = request.form.get('age_group', '').strip()
        course = request.form.get('course', '').strip()
        college = request.form.get('college', '').strip()
        city = request.form.get('city', '').strip()
        skills = request.form.get('skills', '').strip()
        interests = request.form.get('interests', '').strip()
        achievements = request.form.get('achievements', '').strip()
        about = request.form.get('about', '').strip()
        consent = request.form.get('consent')

        if not all([name, age_group, course, college, city]):
            return "Please fill all required fields!", 400

        if consent != 'yes':
            return "Please agree to public profile display.", 400

        conn = get_db_connection()

        conn.execute('''
            INSERT INTO records
            (name, age, age_group, course, college, city,
             skills, interests, achievements, about)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            name, 0, age_group, course, college, city,
            skills, interests, achievements, about
        ))

        conn.commit()
        conn.close()

        return redirect('/view-records')

    return render_template('add_record.html')


# View all profiles
@app.route('/view-records')
def view_records():

    conn = get_db_connection()

    records = conn.execute(
        'SELECT * FROM records ORDER BY id DESC'
    ).fetchall()

    conn.close()

    return render_template(
        'view_records.html',
        records=records
    )


# View individual profile
@app.route('/record/<int:record_id>')
def record_details(record_id):

    conn = get_db_connection()

    record = conn.execute(
        'SELECT * FROM records WHERE id = ?',
        (record_id,)
    ).fetchone()

    conn.close()

    if record is None:
        return "Profile not found!", 404

    return render_template(
        'record_details.html',
        record=record
    )


# Search profiles by name
@app.route('/search-records')
def search_records():

    name = request.args.get('name', '').strip()

    conn = get_db_connection()

    records = conn.execute(
        'SELECT * FROM records WHERE name LIKE ? ORDER BY id DESC',
        ('%' + name + '%',)
    ).fetchall()

    conn.close()

    return render_template(
        'search_records.html',
        records=records
    )


# Edit profile
@app.route('/edit-record/<int:record_id>', methods=['GET', 'POST'])
def edit_record(record_id):

    conn = get_db_connection()

    record = conn.execute(
        'SELECT * FROM records WHERE id = ?',
        (record_id,)
    ).fetchone()

    if record is None:
        conn.close()
        return "Profile not found!", 404

    if request.method == 'POST':

        name = request.form.get('name', '').strip()
        age_group = request.form.get('age_group', '').strip()
        course = request.form.get('course', '').strip()
        college = request.form.get('college', '').strip()
        city = request.form.get('city', '').strip()
        skills = request.form.get('skills', '').strip()
        interests = request.form.get('interests', '').strip()
        achievements = request.form.get('achievements', '').strip()
        about = request.form.get('about', '').strip()

        if not all([name, age_group, course, college, city]):
            conn.close()
            return "Please fill all required fields!", 400

        conn.execute('''
            UPDATE records
            SET name=?, age_group=?, course=?, college=?,
                city=?, skills=?, interests=?, achievements=?, about=?
            WHERE id=?
        ''', (
            name, age_group, course, college, city,
            skills, interests, achievements, about, record_id
        ))

        conn.commit()
        conn.close()

        return redirect('/record/' + str(record_id))

    conn.close()

    return render_template('edit_record.html', record=record)


# Public deletion is disabled
@app.route('/delete-record/<int:record_id>', methods=['POST'])
def delete_record(record_id):
    return "Deleting profiles is not available on this public website.", 403


# create database table when application starts
create_table()

if __name__ == '__main__':
    app.run(debug=False)
