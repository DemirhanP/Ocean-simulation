import csv
import random
import math
import os
from collections import defaultdict

from animal import ANIMALS, Animal
from graph import FoodWebGraph

# ===============================
# CONFIG
# ===============================
CELL_WIDTH = 120     # MUST match settings.py
CELL_HEIGHT = 140    # MUST match settings.py
DAYS = 100

# ===============================
# PATHS
# ===============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BANNED_CSV = os.path.join(BASE_DIR, "banned_cells.csv")

# ===============================
# LOAD BANNED CELLS
# ===============================
BANNED_CELLS = set()

if os.path.exists(BANNED_CSV):
    with open(BANNED_CSV, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                x = int(row["x"])
                y = int(row["y"])
                if 0 <= x < CELL_WIDTH and 0 <= y < CELL_HEIGHT:
                    BANNED_CELLS.add((x, y))
            except Exception:
                pass

print(f"[cell.py] Loaded {len(BANNED_CELLS)} banned cells")

# ===============================
# BANNED-CELL HELPERS
# ===============================
def is_banned(x, y):
    return (x, y) in BANNED_CELLS


# 🔧 PATCHED: robust resolve to avoid coastal traps
def resolve_cell(x, y, fallback_x, fallback_y, max_radius=3):
    if not is_banned(x, y):
        return x, y

    # Search nearby valid cells
    for r in range(1, max_radius + 1):
        for dx in range(-r, r + 1):
            dy = r - abs(dx)
            for sign in (-1, 1):
                nx = x + dx
                ny = y + sign * dy
                if (
                    0 <= nx < CELL_WIDTH
                    and 0 <= ny < CELL_HEIGHT
                    and not is_banned(nx, ny)
                ):
                    return nx, ny

    if not is_banned(fallback_x, fallback_y):
        return fallback_x, fallback_y

    return x, y

# ===============================
# BINOMIAL DRAW
# ===============================
def binomial_draw(n, p):
    if n <= 0 or p <= 0:
        return 0
    if p >= 1:
        return n
    if n < 30:
        return sum(1 for _ in range(n) if random.random() < p)
    mean = n * p
    var = n * p * (1 - p)
    return max(0, min(n, int(random.gauss(mean, math.sqrt(var)))))

# ===============================
# SEASON SYSTEM
# ===============================
class Season:
    SEASONS = ["winter", "spring", "summer", "autumn"]

    def __init__(self, start_season="winter"):
        self.index = self.SEASONS.index(start_season)

    def current(self, day):
        return self.SEASONS[(self.index + day // 90) % 4]

# ===============================
# KRILL SYSTEM
# ===============================
class KrillPatch:
    def __init__(self, x, y, base_population=0):
        self.x = x
        self.y = y

        if is_banned(x, y):
            self.population = 0
            self.disabled = True
        else:
            self.population = base_population
            self.disabled = False

        self.timer = 0

        self.Light = (100, 5)
        self.Moderate = (200, 4)
        self.Heavy = (500, 3)

        self.radius = 3
        self.boost = 2
        self.grazing_pressure = 0

    def distance(self, other):
        return abs(self.x - other.x) + abs(self.y - other.y)

    def update(self, animals, krill_patches):
        if self.disabled:
            self.population = 0
            return

        if self.grazing_pressure > 0:
            self.population = max(0, self.population - self.grazing_pressure * 3)
            self.grazing_pressure = max(0, self.grazing_pressure - 1)

        if self.population >= self.Heavy[0]:
            return

        nearby_animal = any(self.distance(a) <= self.radius for a in animals)

        P, T = self.Moderate
        if nearby_animal:
            P += random.randint(-3, 3)
            T += random.randint(-1, 1)

        nearby_bigger = any(
            self.distance(k) <= self.radius and k.population > self.population
            for k in krill_patches if k is not self
        )
        if nearby_bigger:
            T = max(1, T - self.boost)

        self.timer += random.choice([0, 1, 1, 2])
        if self.timer >= T + random.randint(-2, 2):
            self.population += min(P, max(0, self.Heavy[0] - self.population))
            self.timer = 0

# ===============================
# CELL
# ===============================
class Cell:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.krill = 0
        self.animals = []

# ===============================
# SIMULATION
# ===============================
class CellSimulation:
    def __init__(self, starting_state):
        self.day = 0
        self.season = Season("winter")
        self.food_graph = FoodWebGraph()

        self.grid = [
            [Cell(x, y) for x in range(CELL_WIDTH)]
            for y in range(CELL_HEIGHT)
        ]

        # -------- KRILL PATCHES --------
        self.krill_patches = []
        for y in range(CELL_HEIGHT):
            for x in range(CELL_WIDTH):
                pop = 0
                for sx, sy, s_pop in starting_state.get("krill", []):
                    if (sx, sy) == (x, y):
                        pop = s_pop
                        break

                patch = KrillPatch(x, y, pop)
                self.krill_patches.append(patch)
                self.grid[y][x].krill = patch.population

        # -------- ANIMALS --------
        self.animals = []
        for species, entries in starting_state.items():
            if species.lower() == "krill":
                continue
            for (x, y), count in entries:
                if is_banned(x, y):
                    x, y = resolve_cell(x, y, x, y)
                for _ in range(count):
                    a = Animal(species, x, y)
                    self.animals.append(a)
                    self.grid[y][x].animals.append(a)

    # ===============================
    # PREY GRID
    # ===============================
    def build_prey_grid(self):
        grids = {
            s: [[0] * CELL_WIDTH for _ in range(CELL_HEIGHT)]
            for s in list(ANIMALS.keys()) + ["Krill"]
        }

        for y in range(CELL_HEIGHT):
            for x in range(CELL_WIDTH):
                grids["Krill"][y][x] = self.grid[y][x].krill

        for a in self.animals:
            grids[a.species][a.y][a.x] += 1

        return grids

    # ===============================
    # STEP
    # ===============================
    def step(self):
        for row in self.grid:
            for cell in row:
                cell.animals.clear()

        prey_grid = self.build_prey_grid()

        # -------- GROUPED MOVEMENT --------
        groups = defaultdict(list)
        for a in self.animals:
            key = (a.species, a.group_id if a.group_id is not None else a.id)
            groups[key].append(a)

        for members in groups.values():
            leader = min(members, key=lambda a: a.id)
            target_grid = None

            for prey in leader.prey:
                if prey in prey_grid:
                    target_grid = prey_grid[prey]
                    break

            old_x, old_y = leader.x, leader.y
            leader.move(target_grid)

            leader.x = max(0, min(CELL_WIDTH - 1, leader.x))
            leader.y = max(0, min(CELL_HEIGHT - 1, leader.y))

            leader.x, leader.y = resolve_cell(
                leader.x, leader.y, old_x, old_y
            )

            for a in members:
                a.x, a.y = leader.x, leader.y
                self.grid[a.y][a.x].animals.append(a)

        # 🔒 FAILSAFE: TELEPORT ANY ANIMAL IN BANNED CELL BACK TO SPAWN
        for a in self.animals:
            if is_banned(a.x, a.y):
                a.x = a.spawn_x
                a.y = a.spawn_y

        # -------- BINOMIAL PREDATION --------
        deaths = set()

        for y in range(CELL_HEIGHT):
            for x in range(CELL_WIDTH):
                cell = self.grid[y][x]
                by_species = defaultdict(list)
                for a in cell.animals:
                    by_species[a.species].append(a)

                for predator in cell.animals:
                    for prey_species, prey_list in by_species.items():
                        if prey_species in predator.prey:
                            p = predator.prey_eat_chance.get(prey_species, 0)
                            kills = binomial_draw(len(prey_list), p)
                            victims = random.sample(prey_list, min(kills, len(prey_list)))
                            for v in victims:
                                v.energy = 0
                                deaths.add(v)
                                self.food_graph.record_event(
                                    predator.species, prey_species
                                )

        # -------- ENERGY & REPRODUCTION --------
        alive_animals = []
        for a in self.animals:
            if a in deaths:
                continue
            alive, offspring = a.update_energy()
            if alive:
                alive_animals.append(a)
                if offspring:
                    alive_animals.append(offspring)

        self.animals = alive_animals

        # -------- KRILL UPDATE --------
        for patch in self.krill_patches:
            patch.update(self.animals, self.krill_patches)
            self.grid[patch.y][patch.x].krill = patch.population

        self.write_entities_csv()
        self.day += 1

    # ===============================
    # CSV OUTPUT
    # ===============================
    def write_entities_csv(self):
        day_dir = f"csv/day_{self.day:03d}"
        os.makedirs(day_dir, exist_ok=True)
        path = os.path.join(day_dir, "entities.csv")

        with open(path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["day", "x", "y", "species", "group_ids", "solo_ids"])

            for y in range(CELL_HEIGHT):
                for x in range(CELL_WIDTH):
                    cell = self.grid[y][x]

                    by_species = defaultdict(list)
                    for a in cell.animals:
                        by_species[a.species].append(a)

                    for species, animals in by_species.items():
                        group_ids = [str(a.id) for a in animals if a.group_id is not None]
                        solo_ids = [str(a.id) for a in animals if a.group_id is None]

                        writer.writerow([
                            self.day, x, y, species,
                            ";".join(group_ids),
                            ";".join(solo_ids)
                        ])

                    if cell.krill > 0 and not is_banned(x, y):
                        writer.writerow([self.day, x, y, "Krill", "", cell.krill])

    # ===============================
    # RUN
    # ===============================
    def run(self):
        while self.day < DAYS:
            self.step()

# ===============================
# ENTRY
# ===============================
if __name__ == "__main__":
    from startingpoint import STARTING_STATE

    sim = CellSimulation(STARTING_STATE)
    sim.run()
    sim.food_graph.export_csv("food_web.csv")
    print("Simulation complete.")
