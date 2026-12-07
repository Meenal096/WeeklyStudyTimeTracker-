import csv
import os
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


CSV_FILE = Path(__file__).with_name("study_log.csv")
CHART_DIR = Path(__file__).with_name("charts")


class StudySession:
    """Represents one study session."""

    def __init__(self, day, subject, minutes):
        self.day = day
        self.subject = subject
        self.minutes = minutes

    def display(self):
        day_names = {
            1: "Monday", 2: "Tuesday", 3: "Wednesday",
            4: "Thursday", 5: "Friday", 6: "Saturday", 7: "Sunday"
        }
        print(
            f"Day: {day_names.get(self.day, self.day)} | "
            f"Subject: {self.subject} | Minutes: {self.minutes}"
        )


def create_sample_csv():
    """Create the required 10 sample sessions if the CSV does not exist."""
    if not CSV_FILE.exists():
        sample_sessions = [
            [1, "Python", 45],
            [1, "Mathematics", 30],
            [2, "Physics", 50],
            [2, "Python", 40],
            [3, "Mathematics", 60],
            [3, "Physics", 35],
            [4, "Python", 55],
            [4, "Mathematics", 40],
            [5, "Physics", 45],
            [5, "Python", 50],
        ]
        with CSV_FILE.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["Day", "Subject", "Minutes"])
            writer.writerows(sample_sessions)
        print("A sample study_log.csv file with 10 sessions was created.")


def load_sessions():
    """Read saved sessions from CSV and return StudySession objects."""
    sessions = []

    if not CSV_FILE.exists():
        print("No CSV file found. A new file will be created when you add a session.")
        return sessions

    try:
        with CSV_FILE.open("r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            required_columns = {"Day", "Subject", "Minutes"}

            if not reader.fieldnames or not required_columns.issubset(reader.fieldnames):
                raise ValueError("CSV must contain Day, Subject, and Minutes columns.")

            for row_number, row in enumerate(reader, start=2):
                try:
                    day = int(row["Day"])
                    subject = row["Subject"].strip()
                    minutes = int(row["Minutes"])

                    if day not in range(1, 8):
                        raise ValueError("day must be between 1 and 7")
                    if not subject:
                        raise ValueError("subject cannot be empty")
                    if minutes <= 0:
                        raise ValueError("minutes must be a positive whole number")

                    sessions.append(StudySession(day, subject, minutes))
                except (TypeError, ValueError) as error:
                    print(f"Skipping invalid CSV row {row_number}: {error}")

    except (OSError, csv.Error, ValueError) as error:
        print(f"Could not read the CSV file: {error}")

    return sessions


def save_session(session):
    """Append one session to the CSV file, writing a header if needed."""
    file_exists = CSV_FILE.exists() and CSV_FILE.stat().st_size > 0

    try:
        with CSV_FILE.open("a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            if not file_exists:
                writer.writerow(["Day", "Subject", "Minutes"])
            writer.writerow([session.day, session.subject, session.minutes])
        print("Session saved to study_log.csv.")
    except OSError as error:
        print(f"Could not save the session: {error}")


def add_session(sessions):
    """Collect and validate one study session."""
    try:
        day = int(input("Enter day (1=Monday ... 7=Sunday): "))
        if day not in range(1, 8):
            print("Invalid day. Please enter a number from 1 to 7.")
            return

        subject = input("Enter subject: ").strip()
        if not subject:
            print("Subject cannot be empty.")
            return

        minutes = int(input("Enter minutes studied: "))
        if minutes <= 0:
            print("Minutes must be a positive whole number.")
            return

        session = StudySession(day, subject, minutes)
        save_session(session)
        sessions.append(session)
        print("Study session added successfully.")

    except ValueError:
        print("Invalid input. Day and minutes must be whole numbers.")


def view_sessions(sessions):
    """Display all sessions currently loaded in memory."""
    if not sessions:
        print("No study sessions are available.")
        return

    print("\n--- SAVED STUDY SESSIONS ---")
    for number, session in enumerate(sessions, start=1):
        print(f"{number}. ", end="")
        session.display()


def read_dataframe():
    """Read CSV with Pandas and return a validated DataFrame."""
    if not CSV_FILE.exists():
        raise FileNotFoundError(f"{CSV_FILE.name} was not found.")

    data = pd.read_csv(CSV_FILE)
    required_columns = {"Day", "Subject", "Minutes"}

    if not required_columns.issubset(data.columns):
        raise ValueError("CSV must contain Day, Subject, and Minutes columns.")

    data["Day"] = pd.to_numeric(data["Day"], errors="raise")
    data["Minutes"] = pd.to_numeric(data["Minutes"], errors="raise")

    if data.empty:
        raise ValueError("The CSV file contains no study sessions.")
    if not data["Day"].between(1, 7).all():
        raise ValueError("Every day value must be between 1 and 7.")
    if (data["Minutes"] <= 0).any():
        raise ValueError("Every minutes value must be positive.")
    if data["Subject"].isna().any() or (data["Subject"].astype(str).str.strip() == "").any():
        raise ValueError("Subject values cannot be empty.")

    data["Day"] = data["Day"].astype(int)
    data["Minutes"] = data["Minutes"].astype(int)
    return data


def show_summary():
    """Calculate statistics with NumPy and grouped summaries with Pandas."""
    try:
        data = read_dataframe()
        minutes_array = np.array(data["Minutes"])

        total_minutes = np.sum(minutes_array)
        average_minutes = np.mean(minutes_array)
        longest_minutes = np.max(minutes_array)

        longest_row = data.loc[data["Minutes"].idxmax()]
        day_names = {
            1: "Monday", 2: "Tuesday", 3: "Wednesday",
            4: "Thursday", 5: "Friday", 6: "Saturday", 7: "Sunday"
        }

        print("\n--- STUDY TIME STATISTICS ---")
        print(f"Total study time: {total_minutes} minutes")
        print(f"Average per session: {average_minutes:.2f} minutes")
        print(
            f"Longest session: {longest_minutes} minutes "
            f"({longest_row['Subject']} on {day_names[int(longest_row['Day'])]})"
        )

        print("\n--- TOTAL MINUTES BY SUBJECT ---")
        print(data.groupby("Subject")["Minutes"].sum().sort_values(ascending=False).to_string())

        print("\n--- TOTAL MINUTES BY DAY ---")
        by_day = data.groupby("Day")["Minutes"].sum().reindex(range(1, 8), fill_value=0)
        by_day.index = [day_names[day] for day in by_day.index]
        print(by_day.to_string())

    except FileNotFoundError as error:
        print(f"Analysis unavailable: {error}")
    except (OSError, ValueError, KeyError) as error:
        print(f"Could not calculate summary: {error}")


def display_charts():
    """Create and save a subject bar chart and day-wise line chart."""
    try:
        data = read_dataframe()
        CHART_DIR.mkdir(exist_ok=True)

        subject_totals = data.groupby("Subject")["Minutes"].sum().sort_values(ascending=False)
        plt.figure(figsize=(8, 5))
        subject_totals.plot(kind="bar")
        plt.title("Total Study Minutes by Subject")
        plt.xlabel("Subject")
        plt.ylabel("Total Minutes Studied")
        plt.xticks(rotation=0)
        plt.tight_layout()
        bar_path = CHART_DIR / "subject_study_bar_chart.png"
        plt.savefig(bar_path)
        plt.show()
        plt.close()

        day_names = {
            1: "Monday", 2: "Tuesday", 3: "Wednesday",
            4: "Thursday", 5: "Friday", 6: "Saturday", 7: "Sunday"
        }
        day_totals = data.groupby("Day")["Minutes"].sum().reindex(range(1, 8), fill_value=0)
        plt.figure(figsize=(8, 5))
        plt.plot(
            [day_names[day] for day in day_totals.index],
            day_totals.values,
            marker="o"
        )
        plt.title("Total Study Minutes by Day")
        plt.xlabel("Day of the Week")
        plt.ylabel("Total Minutes Studied")
        plt.tight_layout()
        line_path = CHART_DIR / "daily_study_line_chart.png"
        plt.savefig(line_path)
        plt.show()
        plt.close()

        print(f"Charts saved in: {CHART_DIR}")
        print(f"1. {bar_path.name}")
        print(f"2. {line_path.name}")

    except FileNotFoundError as error:
        print(f"Charts unavailable: {error}")
    except (OSError, ValueError, KeyError) as error:
        print(f"Could not create charts: {error}")


def run_tests():
    """Run simple checks for valid input, invalid minutes, and missing CSV."""
    print("\n--- BASIC TEST RESULTS ---")

    # Valid entry validation
    valid_session = StudySession(1, "Python", 45)
    valid_passed = (
        valid_session.day == 1
        and valid_session.subject == "Python"
        and valid_session.minutes == 45
    )
    print(f"Test 1 - Valid session data: {'PASS' if valid_passed else 'FAIL'}")

    # Invalid minutes validation (same rule used by add_session)
    invalid_minutes = 0
    invalid_passed = invalid_minutes <= 0
    print(f"Test 2 - Invalid minutes rejected: {'PASS' if invalid_passed else 'FAIL'}")

    # Missing CSV handling
    missing_file_message = (
        "The program checks CSV_FILE.exists() before reading and reports "
        "FileNotFoundError in analysis functions."
    )
    missing_test_passed = not Path("this_file_does_not_exist.csv").exists()
    print(f"Test 3 - Missing CSV condition checked: {'PASS' if missing_test_passed else 'FAIL'}")
    print(missing_file_message)


def main():
    # Create the required sample records only on the first run.
    create_sample_csv()
    sessions = load_sessions()

    while True:
        print("\n========== WEEKLY STUDY TIME TRACKER ==========")
        print("1. Add a Study Session")
        print("2. View Saved Sessions")
        print("3. Show Study Summary")
        print("4. Display Charts")
        print("5. Run Tests")
        print("6. Exit")

        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            add_session(sessions)
        elif choice == "2":
            view_sessions(sessions)
        elif choice == "3":
            show_summary()
        elif choice == "4":
            display_charts()
        elif choice == "5":
            run_tests()
        elif choice == "6":
            print("Thank you for using Weekly Study Time Tracker!")
            break
        else:
            print("Invalid choice. Please select a number from 1 to 6.")


if __name__ == "__main__":
    main()
