import csv
from collections import defaultdict
import matplotlib.pyplot as plt
import os

# --------------------------------------------------
# CONFIG
# --------------------------------------------------
CSV_DIR = "csv"   # folder containing day_000/day_001/...
ENTITY_FILE = "entities.csv"

# --------------------------------------------------
# Load all days and accumulate populations
# --------------------------------------------------
day_data = defaultdict(lambda: defaultdict(int))
all_species = set()

for folder in os.listdir(CSV_DIR):
    if not folder.startswith("day_"):
        continue

    try:
        day = int(folder.split("_")[1])
    except ValueError:
        continue

    path = os.path.join(CSV_DIR, folder, ENTITY_FILE)
    if not os.path.exists(path):
        continue

    with open(path, newline="") as f:
        reader = csv.DictReader(f)

        for row in reader:
            species = row["species"]
            if species == "Krill":
                continue

            count = 0
            if row.get("group_ids"):
                count += len([i for i in row["group_ids"].split(";") if i])
            if row.get("solo_ids"):
                count += len([i for i in row["solo_ids"].split(";") if i])

            day_data[day][species] += count
            all_species.add(species)

# --------------------------------------------------
# Determine first and last day
# --------------------------------------------------
days = sorted(day_data.keys())
start_day = days[0]
end_day = days[-1]

start_pop = day_data[start_day]
end_pop = day_data[end_day]

# --------------------------------------------------
# Prepare chart data
# --------------------------------------------------
labels = sorted(all_species)
start_values = [start_pop.get(s, 0) for s in labels]
end_values = [end_pop.get(s, 0) for s in labels]

x = range(len(labels))
width = 0.4

# --------------------------------------------------
# Plot
# --------------------------------------------------
plt.figure(figsize=(14, 6))

bars_start = plt.bar(
    [i - width / 2 for i in x],
    start_values,
    width=width,
    label=f"Day {start_day}",
)

bars_end = plt.bar(
    [i + width / 2 for i in x],
    end_values,
    width=width,
    label=f"Day {end_day}",
)

plt.xticks(x, labels, rotation=45, ha="right")
plt.ylabel("Population")
plt.title("Starting vs Ending Population per Species")
plt.legend()

# --------------------------------------------------
# Draw value labels
# --------------------------------------------------
def label_bars(bars):
    for bar in bars:
        height = bar.get_height()
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            height,
            f"{int(height)}",
            ha="center",
            va="bottom",
            fontsize=9,
        )

label_bars(bars_start)
label_bars(bars_end)

plt.tight_layout()
plt.show()
