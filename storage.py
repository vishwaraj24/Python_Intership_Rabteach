import csv
import json
from pathlib import Path


def save_json(data, filename="students.json"):
    path = Path(filename)
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def load_json(filename="students.json"):
    path = Path(filename)
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_csv(data, filename="students.csv"):
    path = Path(filename)
    fieldnames = ["student_id", "name", "age", "course"]
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
