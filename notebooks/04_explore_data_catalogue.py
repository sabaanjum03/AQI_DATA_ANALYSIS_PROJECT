
import os
import requests
import json
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("AQI_API_KEY")

BASE_URL = "https://airquality.xkdr.org/v1"

headers = {
    "Authorization": f"Bearer {API_KEY}"
}

output_dir = Path("data/raw/catalogue")
output_dir.mkdir(parents=True, exist_ok=True)


def fetch_catalogue(endpoint, filename):

    print(f"\nFetching {endpoint}...")

    response = requests.get(
        f"{BASE_URL}/{endpoint}",
        headers=headers,
        params={"format": "json"},
        timeout=60
    )

    response.raise_for_status()

    data = response.json()

    output_file = output_dir / filename

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    print("Saved:", output_file)

    if isinstance(data, dict):

        print("Available keys:", list(data.keys()))

        if "results" in data:
            print("Total results:", len(data["results"]))

            if data["results"]:
                print("Sample record:")
                print(data["results"][0])

    elif isinstance(data, list):

        print("Total records:", len(data))

        if data:
            print("Sample record:")
            print(data[0])

    return data


# 1. Explore database metadata
metadata = fetch_catalogue(
    "meta",
    "metadata.json"
)

# 2. Explore all monitoring stations
stations = fetch_catalogue(
    "stations",
    "stations.json"
)

# 3. Explore available pollutants
parameters = fetch_catalogue(
    "parameters",
    "parameters.json"
)

print("\nCATALOGUE EXPLORATION COMPLETED!")
