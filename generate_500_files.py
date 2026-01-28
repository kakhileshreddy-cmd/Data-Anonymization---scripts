
import os
import random
from datetime import datetime, timedelta

# ----- Config -----
OUTPUT_DIR = r"C:\Users\kommua\Documents\Akhilesh_Docs_TDM\Projects\Appian\Death CLaims"
NUM_FILES = 500
NAME_OPTIONS = ["Wealth Claims - Requirements", "Life Claims - Requirements"]
START_DT = datetime(2025, 1, 30, 0, 0, 0)  # 01/30/2025 12:00:00 AM
END_DT   = datetime(2025, 11, 30, 0, 0, 0) # 11/30/2025 12:00:00 AM
# -------------------

# Set a seed if you want reproducibility; remove for fully random
random.seed(42)

def random_8_digits() -> str:
    """Return a random 8-digit numeric string."""
    return "".join(random.choices("0123456789", k=8))

def random_date_in_range(start_dt: datetime, end_dt: datetime) -> str:
    """Return a date string in 'MM/DD/YYYY 12:00:00 AM' between start and end (inclusive)."""
    delta_days = (end_dt.date() - start_dt.date()).days
    offset = random.randint(0, delta_days)  # uniform over days
    d = start_dt + timedelta(days=offset)
    return d.strftime("%m/%d/%Y 12:00:00 AM")

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for i in range(1, NUM_FILES + 1):
        # Generate values
        req_name = random.choice(NAME_OPTIONS)
        request_id = random_8_digits()
        request_date = random_date_in_range(START_DT, END_DT)

        # Compose content (values only, one per line)
        content = f"{req_name}\n{request_id}\n{request_date}\n"

        # Write file
        file_path = os.path.join(OUTPUT_DIR, f"file_{i}.txt")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

    print(f"Done. Created {NUM_FILES} files in: {OUTPUT_DIR}")

if __name__ == "__main__":
    main()