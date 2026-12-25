
import json
from pathlib import Path

catalogue_dir = Path("data/raw/catalogue")


def inspect_file(filename):

    print("\n" + "=" * 50)
    print(f"FILE: {filename}")
    print("=" * 50)

    file_path = catalogue_dir / filename

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    # Display metadata
    print("\n--- META ---")
    print(json.dumps(data.get("meta", {}), indent=2))

    # Display actual records
    records = data.get("data", [])

    print("\n--- TOTAL RECORDS ---")
    print(len(records))

    print("\n--- FIRST 5 RECORDS ---")

    for record in records[:5]:
        print(json.dumps(record, indent=2))

    # Display available columns
    if records:
        print("\n--- AVAILABLE FIELDS ---")
        print(list(records[0].keys()))


# Inspect monitoring stations
inspect_file("stations.json")

# Inspect pollutants
inspect_file("parameters.json")


# Inspect database metadata separately
print("\n" + "=" * 50)
print("DATABASE METADATA")
print("=" * 50)

with open(
    catalogue_dir / "metadata.json",
    "r",
    encoding="utf-8"
) as file:

    metadata = json.load(file)

print(json.dumps(metadata, indent=2))
