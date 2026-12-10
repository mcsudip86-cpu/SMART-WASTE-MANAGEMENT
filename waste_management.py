"""
Smart Waste Management - simple automation script
Sudip M C (s24040637) - BCO403 / CYS403 System Automation

What it does:
  1. INPUT    - reads settings.json and bin_data.csv
  2. VALIDATE - rejects broken sensor readings
  3. PROCESS  - sorts each item (Metal / Organic / Plastic / Paper)
                and works out how full the bin is
  4. OUTPUT   - saves a report, an error file and truck alerts
  5. LOG      - adds every step to automation.log
"""

import csv
import json
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).parent
SETTINGS_FILE = BASE / "settings.json"
DATA_FILE = BASE / "bin_data.csv"
OUTPUT_DIR = BASE / "output"


def write_log(message):
    """Add a line with the date and time to automation.log ('a' = append)."""
    OUTPUT_DIR.mkdir(exist_ok=True)
    time_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(OUTPUT_DIR / "automation.log", "a") as log:
        log.write(f"{time_now} | {message}\n")
    print(message)


def load_settings():
    """Read the alert limits from settings.json."""
    with open(SETTINGS_FILE) as f:
        return json.load(f)


def classify_waste(is_metal, moisture, material, moisture_limit=60):
    """Sort an item. Order matters: metal first, so a wet can is still METAL."""
    if is_metal == 1:
        return "METAL"
    if moisture >= moisture_limit:
        return "ORGANIC"
    if material.strip().lower() == "plastic":
        return "PLASTIC"
    return "PAPER"


def fill_percent(distance_cm, bin_height_cm=100):
    """Ultrasonic sensor measures the empty space from the top of the bin."""
    return round((bin_height_cm - distance_cm) / bin_height_cm * 100)


def check_row(row, bin_height_cm=100):
    """Return (reading, None) if the row is good, or (None, reason) if not."""
    bin_id = (row.get("bin_id") or "").strip()
    if not bin_id:
        return None, "Missing bin_id"
    try:
        is_metal = int(row["is_metal"])
        moisture = int(row["moisture"])
        distance = int(row["distance_cm"])
    except (ValueError, KeyError):
        return None, "Sensor value is not a number"
    if not 0 <= distance <= bin_height_cm:
        return None, "Distance out of range"
    reading = {
        "bin_id": bin_id,
        "is_metal": is_metal,
        "moisture": moisture,
        "material": row.get("material", ""),
        "distance": distance,
    }
    return reading, None


def save_chart(results, threshold):
    """Bar chart of fill levels. Red = needs a truck."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        write_log("matplotlib not installed - chart skipped")
        return
    names = [f"{r['bin_id']}\n{r['waste_type']}" for r in results]
    levels = [r["fill_pct"] for r in results]
    colours = ["#d62828" if lvl >= threshold else "#2a9d8f" for lvl in levels]
    plt.figure(figsize=(8, 4.5))
    plt.bar(names, levels, color=colours)
    plt.axhline(threshold, color="black", linestyle="--", label=f"{threshold}% alert")
    plt.ylabel("Fill level (%)")
    plt.ylim(0, 100)
    plt.title("Bin fill levels")
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "fill_chart.png", dpi=120)
    plt.close()


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    write_log("=== Run started ===")

    # 1. INPUT
    settings = load_settings()
    height = settings["bin_height_cm"]
    threshold = settings["alert_threshold_pct"]
    moisture_limit = settings["moisture_organic_min"]
    zone = settings["zone"]

    results, errors, alerts = [], [], []

    with open(DATA_FILE, newline="") as f:
        for row in csv.DictReader(f):
            # 2. VALIDATE
            reading, error = check_row(row, height)
            if error:
                errors.append({"bin_id": row.get("bin_id", ""), "reason": error})
                write_log(f"REJECTED {row.get('bin_id') or '(blank)'}: {error}")
                continue

            # 3. PROCESS
            waste_type = classify_waste(
                reading["is_metal"], reading["moisture"], reading["material"], moisture_limit
            )
            fill = fill_percent(reading["distance"], height)
            results.append({"bin_id": reading["bin_id"], "waste_type": waste_type, "fill_pct": fill})

            if fill >= threshold:
                alert = f"{reading['bin_id']} ({waste_type}) is {fill}% full -> send {zone} truck"
                alerts.append(alert)
                write_log(f"ALERT {alert}")

    # 4. OUTPUT
    with open(OUTPUT_DIR / "report.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["bin_id", "waste_type", "fill_pct"])
        writer.writeheader()
        writer.writerows(results)

    with open(OUTPUT_DIR / "errors.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["bin_id", "reason"])
        writer.writeheader()
        writer.writerows(errors)

    with open(OUTPUT_DIR / "truck_alerts.txt", "w") as f:
        f.write("\n".join(alerts) if alerts else "No bins need collecting.")

    save_chart(results, threshold)

    # 5. LOG
    write_log(f"Done: {len(results)} good readings, {len(errors)} rejected, {len(alerts)} truck alerts")
    return results, errors, alerts


if __name__ == "__main__":
    main()
