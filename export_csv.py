"""Loop through every record in MongoDB and write data/users.csv"""
import csv
import os

from db import get_collection
from user import User, CSV_COLUMNS


def export_to_csv(path="data/users.csv", collection=None):
    collection = collection if collection is not None else get_collection()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    count = 0
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for doc in collection.find():          # loop through collected data
            writer.writerow(User.from_document(doc).to_csv_row())
            count += 1
    return count


if __name__ == "__main__":
    print(f"Exported {export_to_csv()} records to data/users.csv")
