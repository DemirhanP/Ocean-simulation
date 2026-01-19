import random
import math

# ==================================================
# Species definitions
# ==================================================
ANIMALS = {
    "anchovy": {
        "prey": ["Krill"],
        "predators": ["Herring", "Tuna", "Salmon"],
        "speed": 2,
        "radius": 3,
        "max_group_size": 200,
        "prey_eat_chance": {"Krill": 1},
        "prey_eat_energy": {"Krill": 4},
        "prey_priority": {"Krill": 1.0},
        "season": None,
        "breeding_energy": 8
    },
    "Herring": {
        "prey": ["anchovy", "Krill"],
        "predators": ["Salmon", "Tuna"],
        "speed": 2,
        "radius": 4,
        "max_group_size": 100,
        "prey_eat_chance": {"anchovy": 0.6, "Krill": 0.4},
        "prey_eat_energy": {"anchovy": 6, "Krill": 2},
        "prey_priority": {"anchovy": 0.8, "Krill": 0.2},
        "season": None,
        "breeding_energy": 12
    },
    "Tuna": {
        "prey": ["Herring", "anchovy", "Krill"],
        "predators": ["squid", "Dolphin", "thresher shark", "Bull Shark", "Barracuda", "Swordfish"],
        "speed": 2,
        "radius": 4,
        "max_group_size": 50,
        "prey_eat_chance": {"Herring": 0.6, "Krill": 0.3, "anchovy": 0.5},
        "prey_eat_energy": {"Herring": 10, "Krill": 3, "anchovy": 6},
        "prey_priority": {"Herring": 0.8, "anchovy": 0.4, "Krill": 0.2},
        "season": None,
        "breeding_energy": 40
    },
    "Salmon": {
        "prey": ["Herring", "anchovy"],
        "predators": ["Bull Shark", "Barracuda", "thresher shark", "Dolphin", "Swordfish"],
        "speed": 3,
        "radius": 4,
        "max_group_size": 50,
        "prey_eat_chance": {"Herring": 0.7, "anchovy": 0.6},
        "prey_eat_energy": {"Herring": 9, "anchovy": 5},
        "prey_priority": {"Herring": 0.9, "anchovy": 0.1},
        "season": "Summer",
        "breeding_energy": 35
    },
    "Barracuda": {
        "prey": ["Salmon", "Tuna"],
        "predators": ["Dolphin", "Bull Shark", "Sandbar Shark"],
        "speed": 4,
        "radius": 5,
        "max_group_size": 1,
        "prey_eat_chance": {"Salmon": 0.7, "Tuna": 0.6},
        "prey_eat_energy": {"Salmon": 18, "Tuna": 16},
        "prey_priority": {"Salmon": 0.8, "Tuna": 0.6},
        "season": None,
        "breeding_energy": 80
    },
    "thresher shark": {
        "prey": ["Salmon", "Tuna"],
        "predators": ["Dolphin", "Bull Shark", "Sandbar Shark"],
        "speed": 4,
        "radius": 5,
        "max_group_size": 1,
        "prey_eat_chance": {"Salmon": 0.7, "Tuna": 0.6},
        "prey_eat_energy": {"Salmon": 18, "Tuna": 16},
        "prey_priority": {"Salmon": 0.8, "Tuna": 0.6},
        "season": None,
        "breeding_energy": 90
    },
    "Sandbar Shark": {
        "prey": ["Bull Shark", "thresher shark", "Swordfish", "Barracuda"],
        "predators": ["Great White", "Orca", "Dolphin"],
        "speed": 5,
        "radius": 15,
        "max_group_size": 6,
        "prey_eat_chance": {"Bull Shark": 0.4, "thresher shark": 0.6, "Swordfish": 0.7, "Barracuda": 0.7},
        "prey_eat_energy": {"Bull Shark": 30, "thresher shark": 20, "Swordfish": 25, "Barracuda": 20},
        "prey_priority": {"Bull Shark": 0.8, "thresher shark": 0.4, "Swordfish": 0.6, "Barracuda": 0.3},
        "season": None,
        "breeding_energy": 140
    },
    "Dolphin": {
        "prey": ["Tuna", "Salmon", "Bull Shark", "Sandbar Shark"],
        "predators": ["Orca", "Great White"],
        "speed": 6,
        "radius": 15,
        "max_group_size": 15,
        "prey_eat_chance": {"Tuna": 0.8, "Salmon": 0.8, "Bull Shark": 0.5, "Sandbar Shark": 0.4},
        "prey_eat_energy": {"Tuna": 10, "Salmon": 10, "Bull Shark": 40, "Sandbar Shark": 40},
        "prey_priority": {"Tuna": 0.4, "Salmon": 0.4, "Bull Shark": 0.7, "Sandbar Shark": 0.5},
        "season": None,
        "breeding_energy": 160
    },
    "Bull Shark": {
        "prey": ["Salmon", "Tuna", "Swordfish", "thresher shark", "Sun Fish", "Barracuda"],
        "predators": [],
        "speed": 6,
        "radius": 15,
        "max_group_size": 2,
        "prey_eat_chance": {"Salmon": 0.8, "Tuna": 0.8, "Swordfish": 0.4, "Sun Fish": 0.9, "thresher shark": 0.5, "Barracuda": 0.5},
        "prey_eat_energy": {"Salmon": 12, "Tuna": 12, "Swordfish": 30, "Sun Fish": 5, "thresher shark": 20, "Barracuda": 20},
        "prey_priority": {"Salmon": 0.3, "Tuna": 0.3, "Swordfish": 0.7, "Sun Fish": 0.1, "thresher shark": 0.7, "Barracuda": 0.5},
        "season": None,
        "breeding_energy": 180
    },
    "Great White": {
        "prey": ["Sandbar Shark", "Bull Shark", "Swordfish", "Dolphin", "squid"],
        "predators": ["Orca"],
        "speed": 8,
        "radius": 20,
        "max_group_size": 1,
        "prey_eat_chance": {"Sandbar Shark": 0.6, "Dolphin": 0.3, "Bull Shark": 0.7, "Swordfish": 0.8, "squid": 0.9},
        "prey_eat_energy": {"Sandbar Shark": 30, "Dolphin": 40, "Bull Shark": 35, "Swordfish": 30, "squid": 10},
        "prey_priority": {"Sandbar Shark": 0.6, "Dolphin": 0.5, "Bull Shark": 0.9, "Swordfish": 0.5, "squid": 0.2},
        "season": None,
        "breeding_energy": 300
    },
    "Orca": {
        "prey": ["Great White", "Dolphin", "squid", "Sandbar Shark", "Bull Shark"],
        "predators": [],
        "speed": 6,
        "radius": 15,
        "max_group_size": 10,
        "prey_eat_chance": {"Great White": 0.3, "Dolphin": 0.4, "squid": 0.9, "Sandbar Shark": 0.7, "Bull Shark": 0.7},
        "prey_eat_energy": {"Great White": 60, "Dolphin": 40, "squid": 10, "Sandbar Shark": 30, "Bull Shark": 30},
        "prey_priority": {"Great White": 0.3, "Dolphin": 0.4, "squid": 0.6, "Sandbar Shark": 0.8, "Bull Shark": 0.8},
        "season": None,
        "breeding_energy": 350
    },
    "Blue Whale": {
        "prey": ["Krill"],
        "predators": [],
        "speed": 3,
        "radius": 10,
        "max_group_size": 1,
        "prey_eat_chance": {"Krill": 1},
        "prey_eat_energy": {"Krill": 4},
        "prey_priority": {"Krill": 1},
        "season": None,
        "breeding_energy": 500
    },
    "squid": {
        "prey": ["Tuna"],
        "predators": [],
        "speed": 3,
        "radius": 4,
        "max_group_size": 20,
        "prey_eat_chance": {"Tuna": 0.8},
        "prey_eat_energy": {"Tuna": 12},
        "prey_priority": {"Tuna": 1},
        "season": None,
        "breeding_energy": 100
    },
    "Whale Shark": {
        "prey": ["Krill"],
        "predators": [],
        "speed": 3,
        "radius": 10,
        "max_group_size": 1,
        "prey_eat_chance": {"Krill": 1},
        "prey_eat_energy": {"Krill": 3},
        "prey_priority": {"Krill": 1},
        "season": None,
        "breeding_energy": 400
    },
    "Sun Fish": {
        "prey": ["Krill"],
        "predators": [],
        "speed": 3,
        "radius": 10,
        "max_group_size": 1,
        "prey_eat_chance": {"Krill": 1},
        "prey_eat_energy": {"Krill": 2},
        "prey_priority": {"Krill": 1},
        "season": None,
        "breeding_energy": 120
    }
}


# ==================================================
# Animal INSTANCE
# ==================================================
class Animal:
    _NEXT_ID = 0

    def __init__(self, species, x, y):
        if species not in ANIMALS:
            species = species.title()
        if species not in ANIMALS:
            raise ValueError(f"Unknown species '{species}'")

        self.id = Animal._NEXT_ID
        Animal._NEXT_ID += 1

        cfg = ANIMALS[species]

        self.species = species
        self.x = x
        self.y = y

        # 🔒 FAILSAFE: remember spawn location
        self.spawn_x = x
        self.spawn_y = y

        self.prey = cfg["prey"]
        self.predators = cfg["predators"]

        self.speed = cfg["speed"]
        self.radius = cfg["radius"]
        self.max_group_size = cfg["max_group_size"]

        self.prey_eat_chance = cfg["prey_eat_chance"]
        self.prey_eat_energy = cfg["prey_eat_energy"]
        self.prey_priority = cfg.get("prey_priority", {})

        self.season = cfg["season"]
        self.breeding_energy = cfg.get("breeding_energy", 20)

        self.energy = 10
        self.starvation_time = 10
        self.death_timer_max = 10
        self.death_timer = self.death_timer_max

        # 🔑 GROUPING (NO INTERNAL GROUP LIST)
        self.group_id = None
        self.alive = True

    # ==================================================
    # Movement (CALLED ONLY FOR GROUP LEADERS OR SOLO)
    # ==================================================
    def move(self, prey_grid=None):
        if prey_grid:
            target = self._find_weighted_prey(prey_grid)
            if target and random.random() < 0.6:
                self._move_towards(target)
                return
        self._levy_flight()

    def _move_towards(self, target):
        dx = target[0] - self.x
        dy = target[1] - self.y
        dist = math.hypot(dx, dy)
        if dist == 0:
            return
        step = min(self.speed, dist)
        self.x += int(round(step * dx / dist))
        self.y += int(round(step * dy / dist))

    def _levy_flight(self, alpha=1.5):
        raw = abs(random.paretovariate(alpha))
        step = min(int(raw), self.speed)
        ang = random.uniform(0, 2 * math.pi)
        self.x += int(round(step * math.cos(ang)))
        self.y += int(round(step * math.sin(ang)))

    # ========================= prey targeting =========================
    def _find_weighted_prey(self, grid):
        candidates = []
        weights = []

        for dy in range(-self.radius, self.radius + 1):
            for dx in range(-self.radius, self.radius + 1):
                nx, ny = self.x + dx, self.y + dy
                if 0 <= ny < len(grid) and 0 <= nx < len(grid[0]):
                    count = grid[ny][nx]
                    if count > 0:
                        candidates.append((nx, ny))
                        weights.append(count)

        if not candidates:
            return None

        return random.choices(candidates, weights=weights)[0]
    # ================================================================

    # ==================================================
    # Energy, death, reproduction
    # ==================================================
    def update_energy(self):
        if not self.alive:
            return False, None

        offspring = None

        if self.energy > 0:
            self.starvation_time = max(0, self.starvation_time - 1)
            self.death_timer = self.death_timer_max
        else:
            self.death_timer -= 1
            if self.death_timer <= 0:
                self.alive = False
                return False, None

        if self.energy >= 2 * self.breeding_energy:
            self.energy //= 2
            offspring = Animal(self.species, self.x, self.y)

        return True, offspring
