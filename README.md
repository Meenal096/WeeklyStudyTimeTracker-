# Weekly Study Time Tracker

A menu-driven Python application for recording and analysing study time over one week.

## Features
- Add a study session with day, subject, and minutes.
- Save sessions in `study_log.csv` and load them on later runs.
- Display saved sessions.
- Calculate total minutes, average session length, and longest session using NumPy.
- Use Pandas to group total minutes by subject and day.
- Generate a subject-wise bar chart and a day-wise line chart using Matplotlib.
- Handle invalid input and missing or malformed CSV data.
- Run basic validation tests.

## Requirements
- Python 3.9 or later
- numpy
- pandas
- matplotlib

## Installation
Open a terminal in this project folder and run:

```bash
pip install numpy pandas matplotlib
```

## Run
```bash
python study_tracker.py
```

The application includes 10 sample study sessions across three subjects (Python, Mathematics, Physics) and five days (Monday to Friday). The sample CSV is supplied as `study_log.csv`.

## Menu
1. Add a Study Session
2. View Saved Sessions
3. Show Study Summary
4. Display Charts
5. Run Tests
6. Exit

## Files
- `study_tracker.py` — main application
- `study_log.csv` — sample study records
- `charts/` — destination for generated charts
- `observations.txt` — sample observations to review after running the charts
- `test_results.txt` — testing checklist and expected outcomes

## Testing
Choose option 5 to run basic checks. Also manually test:
1. Add a valid session (for example, day 1, Python, 45).
2. Enter invalid minutes such as 0 or a non-number; the program should reject the entry.
3. Temporarily rename `study_log.csv`, run the program, and check that the analysis reports the missing file clearly. Restore the CSV afterward.

## Important
The supplied CSV is a starter sample dataset. Add your own sessions to demonstrate that the application can save new records. Generated chart images appear in the `charts` folder after selecting option 4.
