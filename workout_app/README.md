# Workout Tracker App

A simple, mobile-friendly Flask web application for tracking your workouts and monitoring progress over time.

## Features

- **Log Workouts**: Record exercises with sets, reps, weight, and notes
- **View Current Routine**: See your most frequent exercises from the last 7 days
- **Track Progress**: Visualize your progress with charts and statistics
- **Import CSV**: Bulk import workout data from CSV files
- **Mobile-Friendly**: Responsive design that works great on all devices

## Installation

1. Navigate to the app directory:
```bash
cd workout_app
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the App

Start the Flask development server:
```bash
python app.py
```

The app will be available at `http://localhost:5000`

## Usage

### Logging a Workout

1. Click "Log Workout" in the navigation
2. Fill in the exercise details:
   - Date (defaults to today)
   - Exercise name (autocomplete suggestions available)
   - Sets, reps, and weight (optional)
   - Notes (optional)
3. Click "Log Workout" to save

### Importing from CSV

1. Click "Import CSV" in the navigation
2. Prepare your CSV file with these columns:
   - `date` (YYYY-MM-DD format) - required
   - `exercise_name` or `exercise` - required
   - `sets`, `reps`, `weight`, `notes` - optional
3. Upload your CSV file

Example CSV:
```csv
date,exercise_name,sets,reps,weight,notes
2024-01-15,Bench Press,3,10,135,Felt strong
2024-01-15,Squats,4,8,185,Good depth
2024-01-17,Deadlift,3,5,225,New PR!
```

### Viewing Progress

1. Click "Progress" in the navigation
2. Select an exercise from the dropdown
3. View:
   - Statistics (total sessions, max weight, average weight)
   - Detailed history table
   - Progress chart showing weight over time

## Database

The app uses SQLite with a simple schema:

- `workouts` table:
  - `id`: Primary key
  - `date`: Workout date
  - `exercise_name`: Name of the exercise
  - `sets`: Number of sets
  - `reps`: Number of reps
  - `weight`: Weight in pounds
  - `notes`: Additional notes
  - `created_at`: Timestamp of when the record was created

The database file (`workouts.db`) is created automatically when you first run the app.

## Technologies Used

- **Backend**: Flask (Python web framework)
- **Database**: SQLite
- **Frontend**: HTML5, CSS3, JavaScript
- **Charts**: Chart.js
- **Data Processing**: Pandas (for CSV import)

## Mobile Optimization

The app is fully responsive and optimized for mobile devices with:
- Touch-friendly buttons and inputs
- Responsive layout that adapts to screen size
- Mobile-first CSS design
- Easy-to-use forms with proper input types

## Security Notes

- Change the `app.secret_key` in `app.py` before deploying to production
- File uploads are validated and sanitized
- The app is designed for personal use; add authentication before exposing publicly

## Tips

- Use consistent exercise naming for better progress tracking
- Log workouts immediately after completing them
- Review your progress weekly to stay motivated
- Add notes to track how exercises feel and identify patterns
