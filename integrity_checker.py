
import hashlib
import csv
from pathlib import Path
from datetime import datetime


# Project directory and file locations
BASE_DIR = Path(__file__).resolve().parent

TARGET_FOLDER = BASE_DIR / "lab files"
BASELINE_FILE = BASE_DIR / "baseline.csv"
LOG_FILE = BASE_DIR / "verification_log.txt"


# Calculate SHA-256 hash of a file
def calculate_hash(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        while True:

            data = file.read(4096)

            if not data:
                break

            sha256.update(data)

    return sha256.hexdigest()


# Save activity in log file
def write_log(message):

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(LOG_FILE, "a", encoding="utf-8") as log:

        log.write(f"[{timestamp}] {message}\n")


# Create original file baseline
def create_baseline():

    if not TARGET_FOLDER.is_dir():

        print("\nError: Lab folder not found.")
        return

    files = sorted(
        file for file in TARGET_FOLDER.rglob("*")
        if file.is_file()
    )

    if not files:

        print("\nNo files found in lab folder.")
        return

    records = []

    for file_path in files:

        relative_path = file_path.relative_to(TARGET_FOLDER)

        file_hash = calculate_hash(file_path)

        records.append([str(relative_path), file_hash])

    # Save hashes in CSV
    with open(BASELINE_FILE, "w", newline="", encoding="utf-8") as csvfile:

        writer = csv.writer(csvfile)

        writer.writerow(["File Name", "SHA-256 Hash"])

        writer.writerows(records)

    print("\n========== BASELINE CREATED ==========")

    for name, file_hash in records:

        print(f"[SAVED] {name}")

    print(f"\nTotal files recorded: {len(records)}")
    print("Baseline saved successfully!")

    write_log(f"Baseline created with {len(records)} files.")


# Verify file integrity
def verify_integrity():

    if not BASELINE_FILE.exists():

        print("\nBaseline not found. Create it first.")
        return

    if not TARGET_FOLDER.is_dir():

        print("\nError: Lab folder not found.")
        return

    original_hashes = {}

    # Read original baseline
    try:

        with open(BASELINE_FILE, "r", newline="", encoding="utf-8") as csvfile:

            reader = csv.DictReader(csvfile)

            if not {"File Name", "SHA-256 Hash"}.issubset(reader.fieldnames or []):
                print("\nError: Invalid baseline format.")
                return

            for row in reader:

                name = row["File Name"]
                file_hash = row["SHA-256 Hash"]

                if not name or len(file_hash) != 64:
                    print("\nError: Invalid baseline entry.")
                    return

                original_hashes[name] = file_hash

    except (OSError, csv.Error, UnicodeError) as error:

        print(f"\nCould not read baseline: {error}")
        return

    current_hashes = {}

    # Calculate current hashes
    for file_path in TARGET_FOLDER.rglob("*"):

        if file_path.is_file():

            relative_path = file_path.relative_to(TARGET_FOLDER)

            current_hashes[str(relative_path)] = calculate_hash(file_path)

    unchanged = []
    modified = []
    deleted = []
    new_files = []

    # Compare original and current files
    for name, old_hash in original_hashes.items():

        if name not in current_hashes:

            deleted.append(name)

        elif current_hashes[name] == old_hash:

            unchanged.append(name)

        else:

            modified.append(name)

    # Identify newly added files
    for name in current_hashes:

        if name not in original_hashes:

            new_files.append(name)

    # Display report
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print("\n========== FILE INTEGRITY REPORT ==========")
    print(f"Date and Time: {timestamp}\n")

    for name in unchanged:
        print(f"[UNCHANGED] {name}")

    for name in modified:
        print(f"[MODIFIED] {name}")

    for name in deleted:
        print(f"[DELETED] {name}")

    for name in new_files:
        print(f"[NEW] {name}")

    total = len(unchanged) + len(modified) + len(deleted) + len(new_files)

    print("\n-------------- SUMMARY --------------")
    print(f"Unchanged files : {len(unchanged)}")
    print(f"Modified files  : {len(modified)}")
    print(f"Deleted files   : {len(deleted)}")
    print(f"New files       : {len(new_files)}")
    print(f"Total detected  : {total}")

    if not modified and not deleted and not new_files:

        print("\nRESULT: All files are intact.")

    else:

        print("\nRESULT: File integrity changes detected!")

    print("\n========== VERIFICATION COMPLETE ==========")

    # Save verification history
    write_log(
        f"Verification | Unchanged: {len(unchanged)} | "
        f"Modified: {len(modified)} | Deleted: {len(deleted)} | "
        f"New: {len(new_files)}"
    )


# Display activity history
def view_logs():

    if not LOG_FILE.exists():

        print("\nNo activity history available.")
        return

    print("\n========== ACTIVITY HISTORY ==========\n")

    with open(LOG_FILE, "r", encoding="utf-8") as log:

        content = log.read()

        print(content if content else "No activity recorded.")


# Main menu
def main():

    while True:

        print("\n========================================")
        print("       FILE INTEGRITY VERIFICATION")
        print("========================================")
        print("1. Create Baseline")
        print("2. Verify File Integrity")
        print("3. View Activity Logs")
        print("4. Exit")
        print("========================================")

        choice = input("Enter your choice (1-4): ").strip()

        if choice == "1":

            create_baseline()

        elif choice == "2":

            verify_integrity()

        elif choice == "3":

            view_logs()

        elif choice == "4":

            print("\nThank you for using the system!")
            break

        else:

            print("\nInvalid choice. Please try again.")


if __name__ == "__main__":

    main()
