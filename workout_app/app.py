import sqlite3
import os
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import pandas as pd
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

DATABASE = 'workouts.db'
ALLOWED_EXTENSIONS = {'csv'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS workouts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            exercise_name TEXT NOT NULL,
            sets INTEGER,
            reps INTEGER,
            weight REAL,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = get_db_connection()
    recent_workouts = conn.execute('''
        SELECT * FROM workouts
        ORDER BY date DESC, created_at DESC
        LIMIT 10
    ''').fetchall()

    # Get current routine (exercises from last 7 days)
    week_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
    current_routine = conn.execute('''
        SELECT exercise_name,
               COUNT(*) as frequency,
               AVG(weight) as avg_weight,
               AVG(sets) as avg_sets,
               AVG(reps) as avg_reps
        FROM workouts
        WHERE date >= ?
        GROUP BY exercise_name
        ORDER BY frequency DESC
    ''', (week_ago,)).fetchall()

    conn.close()
    return render_template('index.html',
                         recent_workouts=recent_workouts,
                         current_routine=current_routine)

@app.route('/log', methods=['GET', 'POST'])
def log_workout():
    if request.method == 'POST':
        date = request.form['date']
        exercise_name = request.form['exercise_name']
        sets = request.form.get('sets', type=int)
        reps = request.form.get('reps', type=int)
        weight = request.form.get('weight', type=float)
        notes = request.form.get('notes', '')

        conn = get_db_connection()
        conn.execute('''
            INSERT INTO workouts (date, exercise_name, sets, reps, weight, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (date, exercise_name, sets, reps, weight, notes))
        conn.commit()
        conn.close()

        flash('Workout logged successfully!', 'success')
        return redirect(url_for('index'))

    # Pre-fill with today's date
    today = datetime.now().strftime('%Y-%m-%d')
    return render_template('log.html', today=today)

@app.route('/progress')
def progress():
    conn = get_db_connection()

    # Get all unique exercises
    exercises = conn.execute('''
        SELECT DISTINCT exercise_name
        FROM workouts
        ORDER BY exercise_name
    ''').fetchall()

    conn.close()
    return render_template('progress.html', exercises=exercises)

@app.route('/api/progress/<exercise_name>')
def get_progress_data(exercise_name):
    conn = get_db_connection()

    data = conn.execute('''
        SELECT date, sets, reps, weight
        FROM workouts
        WHERE exercise_name = ?
        ORDER BY date ASC
    ''', (exercise_name,)).fetchall()

    conn.close()

    # Convert to list of dicts for JSON
    result = []
    for row in data:
        result.append({
            'date': row['date'],
            'sets': row['sets'],
            'reps': row['reps'],
            'weight': row['weight']
        })

    return jsonify(result)

@app.route('/upload', methods=['GET', 'POST'])
def upload_csv():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file selected', 'error')
            return redirect(request.url)

        file = request.files['file']

        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(request.url)

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            try:
                # Read CSV and import to database
                df = pd.read_csv(filepath)

                # Expected columns: date, exercise_name, sets, reps, weight, notes
                # Make columns case-insensitive
                df.columns = df.columns.str.lower().str.strip()

                conn = get_db_connection()
                imported = 0

                for _, row in df.iterrows():
                    # Handle different possible column names
                    date = row.get('date', '')
                    exercise = row.get('exercise_name') or row.get('exercise', '')
                    sets = row.get('sets', None)
                    reps = row.get('reps', None)
                    weight = row.get('weight', None)
                    notes = row.get('notes', '')

                    if date and exercise:
                        conn.execute('''
                            INSERT INTO workouts (date, exercise_name, sets, reps, weight, notes)
                            VALUES (?, ?, ?, ?, ?, ?)
                        ''', (date, exercise, sets, reps, weight, notes))
                        imported += 1

                conn.commit()
                conn.close()

                # Clean up uploaded file
                os.remove(filepath)

                flash(f'Successfully imported {imported} workout entries!', 'success')
                return redirect(url_for('index'))

            except Exception as e:
                flash(f'Error processing CSV: {str(e)}', 'error')
                return redirect(request.url)
        else:
            flash('Invalid file type. Please upload a CSV file.', 'error')
            return redirect(request.url)

    return render_template('upload.html')

@app.route('/delete/<int:workout_id>', methods=['POST'])
def delete_workout(workout_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM workouts WHERE id = ?', (workout_id,))
    conn.commit()
    conn.close()
    flash('Workout deleted successfully!', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
