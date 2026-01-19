import csv
import os
import random
import pygame
import math

from animation import BodyAnimation

# ===============================
# Paths
# ===============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_DIR = os.path.join(BASE_DIR, "csv")
IMG_DIR = os.path.join(BASE_DIR, "images")
BACKGROUND_IMAGE = os.path.join(IMG_DIR, "background.png")

# ===============================
# GRID
# ===============================
GRID_W = 120
GRID_H = 140

pygame.init()
_bg = pygame.image.load(BACKGROUND_IMAGE)
BG_W, BG_H = _bg.get_size()

BASE_CELL_SIZE = min(BG_W // GRID_W, BG_H // GRID_H)
WORLD_WIDTH = GRID_W * BASE_CELL_SIZE
WORLD_HEIGHT = GRID_H * BASE_CELL_SIZE

# ===============================
# Window
# ===============================
SIDE_PANEL_WIDTH = 300
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800
FPS = 60

VIEWPORT_WIDTH = WINDOW_WIDTH - SIDE_PANEL_WIDTH
VIEWPORT_HEIGHT = WINDOW_HEIGHT

# ===============================
# Simulation
# ===============================
TRANSITION_DURATION = 2.0

current_day = 0
playing = False
transitioning = False
transition_timer = 0.0

# ===============================
# Camera
# ===============================
camera_x = (WORLD_WIDTH - VIEWPORT_WIDTH) // 2
camera_y = (WORLD_HEIGHT - VIEWPORT_HEIGHT) // 2
CAMERA_SPEED = 20

def move_camera(dx, dy):
    global camera_x, camera_y
    camera_x += dx
    camera_y += dy
    clamp_camera()

def clamp_camera():
    global camera_x, camera_y
    camera_x = max(0, min(WORLD_WIDTH - VIEWPORT_WIDTH, camera_x))
    camera_y = max(0, min(WORLD_HEIGHT - VIEWPORT_HEIGHT, camera_y))

# ===============================
# CSV
# ===============================
_csv_cache = {}

def discover_days():
    if not os.path.exists(CSV_DIR):
        return []
    return sorted(
        int(d.split("_")[1])
        for d in os.listdir(CSV_DIR)
        if d.startswith("day_")
    )

_available_days = discover_days()
max_day = max(_available_days) if _available_days else 0

def load_day(day):
    if day in _csv_cache:
        return _csv_cache[day]

    path = os.path.join(CSV_DIR, f"day_{day:03d}", "entities.csv")
    if not os.path.exists(path):
        _csv_cache[day] = []
        return []

    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))

    _csv_cache[day] = rows
    return rows

# ===============================
# Colors
# ===============================
random.seed(42)
SPECIES_COLORS = {}

def color_for_species(species):
    if species not in SPECIES_COLORS:
        SPECIES_COLORS[species] = tuple(random.randint(80, 255) for _ in range(3))
    return SPECIES_COLORS[species]

# ===============================
# Visual Animal
# ===============================
class VisualAnimal:
    def __init__(self, species, gx, gy):
        self.species = species
        self.px = gx * BASE_CELL_SIZE + BASE_CELL_SIZE // 2
        self.py = gy * BASE_CELL_SIZE + BASE_CELL_SIZE // 2

        self.sx = self.px
        self.sy = self.py
        self.tx = self.px
        self.ty = self.py
        self.t = 1.0

        self.body = BodyAnimation.from_species(
            species, color_for_species(species)
        )
        if self.body:
            self.body.init_from_head(self.px, self.py)

    def set_target_pixel(self, px, py):
        self.tx = px
        self.ty = py

    def start_transition(self):
        self.sx = self.px
        self.sy = self.py
        self.t = 0.0

    def update(self, dt):
        if self.t >= 1.0:
            return True

        self.t += dt / TRANSITION_DURATION
        u = min(self.t, 1.0)
        s = u * u * (3 - 2 * u)

        self.px = self.sx + (self.tx - self.sx) * s
        self.py = self.sy + (self.ty - self.sy) * s

        if self.body:
            self.body.update(self.px, self.py)

        return u >= 1.0

    def draw(self, surface):
        if self.body:
            self.body.draw(surface, camera_x, camera_y, 1.0)

# ===============================
# Animals
# ===============================
animals = []

def spawn_animals_for_day(day):
    animals.clear()
    rows = load_day(day)

    for r in rows:
        if r["species"] == "Krill":
            continue

        gx = int(r["x"])
        gy = int(r["y"])

        count = 0
        if r.get("group_ids"):
            count += len([i for i in r["group_ids"].split(";") if i])
        if r.get("solo_ids"):
            count += len([i for i in r["solo_ids"].split(";") if i])

        for _ in range(count):
            animals.append(VisualAnimal(r["species"], gx, gy))

def assign_targets(day):
    rows = load_day(day)
    if not rows:
        return

    # Build targets per species (pixel space)
    targets = {}
    for r in rows:
        if r["species"] == "Krill":
            continue

        px = int(r["x"]) * BASE_CELL_SIZE + BASE_CELL_SIZE // 2
        py = int(r["y"]) * BASE_CELL_SIZE + BASE_CELL_SIZE // 2

        count = 0
        if r.get("group_ids"):
            count += len([i for i in r["group_ids"].split(";") if i])
        if r.get("solo_ids"):
            count += len([i for i in r["solo_ids"].split(";") if i])

        for _ in range(count):
            targets.setdefault(r["species"], []).append((px, py))

    # Group current animals
    by_species = {}
    for a in animals:
        by_species.setdefault(a.species, []).append(a)

    # Greedy nearest matching
    for species, target_list in targets.items():
        sources = by_species.get(species, []).copy()
        used = set()

        for tx, ty in target_list:
            best = None
            best_d = float("inf")

            for a in sources:
                if a in used:
                    continue
                dx = a.px - tx
                dy = a.py - ty
                d = dx * dx + dy * dy
                if d < best_d:
                    best = a
                    best_d = d

            if best:
                best.set_target_pixel(tx, ty)
                best.start_transition()
                used.add(best)

def population_counts():
    counts = {}
    for a in animals:
        counts[a.species] = counts.get(a.species, 0) + 1
    return counts
