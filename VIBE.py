#Kealee Dixon
#CIS261
#WK10 VIBE Coding - Student Grade Calculator

import os
import sys

FILENAME = "student_grades.txt"


class Student:
    """Represents a student record, test scores, calculated average, and letter grade."""

    def __init__(self, name: str, student_id: str, test1: float, test2: float, test3: float):
        self.name = name.strip()
        self.id = student_id.strip()
        self.test1 = float(test1)
        self.test2 = float(test2)
        self.test3 = float(test3)
        self.average = self.calculate_average()
        self.grade = self.calculate_grade()

    def calculate_average(self) -> float:
        """Calculate the arithmetic mean of the three test scores."""
        return (self.test1 + self.test2 + self.test3) / 3.0

    def calculate_grade(self) -> str:
        """Determine the letter grade from the calculated average."""
        if self.average >= 90.0:
            return "A"
        if self.average >= 80.0:
            return "B"
        if self.average >= 70.0:
            return "C"
        if self.average >= 60.0:
            return "D"
        return "F"

    def to_pipe_line(self) -> str:
        """Serialize the student record into pipe-delimited format."""
        return (
            f"{self.name}|{self.id}|"
            f"{self.test1:.2f}|{self.test2:.2f}|{self.test3:.2f}|"
            f"{self.average:.2f}|{self.grade}"
        )

    @classmethod
    def from_pipe_line(cls, line: str) -> "Student":
        """Deserialize a pipe-delimited line into a Student instance."""
        parts = line.strip().split("|")
        if len(parts) != 7:
            raise ValueError(f"Expected 7 fields, got {len(parts)}")

        name, student_id, t1_str, t2_str, t3_str, _, _ = parts
        t1 = float(t1_str)
        t2 = float(t2_str)
        t3 = float(t3_str)
        return cls(name, student_id, t1, t2, t3)


def prompt_non_empty(prompt_text: str) -> str:
    """Prompt until a non-empty string is entered."""
    while True:
        value = input(prompt_text).strip()
        if value:
            return value
        print("Input cannot be empty. Please try again.")


def prompt_score(prompt_text: str) -> float:
    """Prompt for a valid numeric test score between 0 and 100."""
    while True:
        raw = input(prompt_text).strip()
        try:
            score = float(raw)
            if 0.0 <= score <= 100.0:
                return score
            print("Please enter a score between 0 and 100.")
        except ValueError:
            print("Invalid number. Please enter a numeric score (e.g., 85.5).")


def add_student(students: list[Student]) -> None:
    """Prompt the user to add one or more student records."""
    while True:
        print("\n--- Add New Student ---")
        name = prompt_non_empty("Student Name: ")
        student_id = prompt_non_empty("Student ID: ")
        test1 = prompt_score("Test 1 Score: ")
        test2 = prompt_score("Test 2 Score: ")
        test3 = prompt_score("Test 3 Score: ")

        student = Student(name, student_id, test1, test2, test3)
        students.append(student)
        print(
            f"Added {student.name} (ID: {student.id}) — "
            f"Average: {student.average:.2f}, Grade: {student.grade}"
        )

        choice = input("\nAdd another student? (y/n): ").strip().lower()
        if choice not in ("y", "yes"):
            break


def display_all_students(students: list[Student]) -> None:
    """Display all student records in a formatted table."""
    if not students:
        print("\nNo student records available.")
        return

    print("\n" + "=" * 86)
    print(
        f"{'Name':<22} {'ID':<12} {'Test 1':>8} {'Test 2':>8} "
        f"{'Test 3':>8} {'Average':>9} {'Grade':>7}"
    )
    print("=" * 86)
    for s in students:
        print(
            f"{s.name:<22} {s.id:<12} {s.test1:>8.2f} {s.test2:>8.2f} "
            f"{s.test3:>8.2f} {s.average:>9.2f} {s.grade:>7}"
        )
    print("=" * 86)


def display_statistics(students: list[Student]) -> None:
    """Calculate and display highest, lowest, and class average scores."""
    if not students:
        print("\nCannot calculate statistics: no student records found.")
        return

    averages = [s.average for s in students]
    highest_student = max(students, key=lambda s: s.average)
    lowest_student = min(students, key=lambda s: s.average)
    class_avg = sum(averages) / len(averages)

    print("\n--- Class Statistics ---")
    print(f"Total Students : {len(students)}")
    print(
        f"Highest Average: {highest_student.average:.2f} "
        f"({highest_student.name}, ID: {highest_student.id})"
    )
    print(
        f"Lowest Average : {lowest_student.average:.2f} "
        f"({lowest_student.name}, ID: {lowest_student.id})"
    )
    print(f"Class Average  : {class_avg:.2f}")


def search_student_by_name(students: list[Student]) -> None:
    """Search for matching students by name (case-insensitive)."""
    if not students:
        print("\nNo student records available to search.")
        return

    query = prompt_non_empty("\nEnter student name to search: ").lower()
    matches = [s for s in students if query in s.name.lower()]

    if not matches:
        print(f"No students found matching '{query}'.")
        return

    print(f"\nFound {len(matches)} matching record(s):")
    display_all_students(matches)


def save_students_to_file(students: list[Student], filename: str = FILENAME) -> bool:
    """Save all student records to a pipe-delimited text file."""
    try:
        with open(filename, "w", encoding="utf-8") as file:
            for student in students:
                file.write(student.to_pipe_line() + "\n")
        print(f"\nSaved {len(students)} student record(s) to '{filename}'.")
        return True
    except OSError as exc:
        print(f"\nError saving to '{filename}': {exc}")
        return False


def load_students_from_file(filename: str = FILENAME) -> list[Student]:
    """Load student records from the pipe-delimited text file on startup."""
    if not os.path.exists(filename):
        print(f"No existing '{filename}' found. Starting with an empty record list.")
        return []

    loaded_students: list[Student] = []
    skipped_lines = 0

    try:
        with open(filename, "r", encoding="utf-8") as file:
            for line_num, line in enumerate(file, start=1):
                if not line.strip():
                    continue
                try:
                    loaded_students.append(Student.from_pipe_line(line))
                except ValueError as exc:
                    skipped_lines += 1
                    print(f"Warning: Skipped malformed record on line {line_num} ({exc}).")

        print(f"Loaded {len(loaded_students)} student record(s) from '{filename}'.")
        if skipped_lines:
            print(f"Skipped {skipped_lines} invalid line(s) in '{filename}'.")
    except OSError as exc:
        print(f"Error reading '{filename}': {exc}")

    return loaded_students


def read_key_or_esc() -> str:
    """Read a single key press; returns 'ESC' if Escape is pressed, else the character."""
    if os.name == "nt":
        import msvcrt

        ch = msvcrt.getwch()
        if ch == "\x1b":
            return "ESC"
        if ch in ("\x00", "\xe0"):
            msvcrt.getwch()  # Consume special function/arrow prefix
            return ""
        return ch

    import termios
    import tty

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch = sys.stdin.read(1)
        if ch == "\x1b":
            return "ESC"
        return ch
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


def print_menu() -> None:
    """Display the main menu options."""
    print("\n=== Student Grade Calculator ===")
    print("1. Add Student Record(s)")
    print("2. Display All Students")
    print("3. Display Class Statistics")
    print("4. Search Student by Name")
    print("5. Save Records to File")
    print("Press [ESC] to save and exit")


def main() -> None:
    """Main program loop."""
    students = load_students_from_file(FILENAME)

    while True:
        print_menu()
        print("Select an option (1-5) or press ESC to exit: ", end="", flush=True)

        try:
            key = read_key_or_esc()
        except (termios.error, OSError, AttributeError):
            # Fallback if stdin is piped or not a TTY
            fallback = input("\nEnter choice (1-5) or 'q' to quit: ").strip().lower()
            key = "ESC" if fallback in ("q", "esc") else fallback

        if key == "ESC":
            print("\nESC pressed. Saving records before exit...")
            save_students_to_file(students, FILENAME)
            print("Goodbye!")
            break

        if key == "\r" or key == "\n" or not key:
            print()
            continue

        print(key)
        if key == "1":
            add_student(students)
        elif key == "2":
            display_all_students(students)
        elif key == "3":
            display_statistics(students)
        elif key == "4":
            search_student_by_name(students)
        elif key == "5":
            save_students_to_file(students, FILENAME)
        else:
            print("Invalid selection. Choose 1-5 or press ESC to exit.")


if __name__ == "__main__":
    main()