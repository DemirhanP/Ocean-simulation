import math
import pygame
import os

# ===============================
# Path setup
# ===============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(BASE_DIR, "images")

# ============================================================
# Sprite definitions
# ============================================================
SPRITES = {
    "anchovy": ["anchovy.png"],
    "herring": ["herring.png"],
    "barracuda": ["barracuda.png"],
    "squid": ["squid.png"],
    "sunfish": ["sunfish.png"],
    "thresher_shark": ["thresher.png"],

    "dolphin": ["dolphin1.png", "dolphin2.png"],
    "great_white": ["greatwhite1.png", "greatwhite2.png", "greatwhite3.png"],
    "orca": ["orca1.png", "orca2.png", "orca3.png", "orca4.png"],
    "whale_shark": [
        "whaleshark1.png",
        "whaleshark2.png",
        "whaleshark3.png",
        "whaleshark4.png",
        "whaleshark5.png",
    ],

    "sandbar_shark": ["shark1.png", "shark2.png"],
    "bull_shark": ["shark1.png", "shark2.png"],
    "blue_whale": [
        "blue_whale1.png",
        "blue_whale2.png",
        "blue_whale3.png",
        "blue_whale4.png",
    ],
}

_sprite_cache = {}

def get_sprite(key, index):
    if key not in SPRITES:
        return None

    if key not in _sprite_cache:
        imgs = []
        for p in SPRITES[key]:
            try:
                imgs.append(
                    pygame.image.load(os.path.join(IMAGES_DIR, p)).convert_alpha()
                )
            except Exception:
                pass
        _sprite_cache[key] = imgs

    imgs = _sprite_cache[key]
    if not imgs:
        return None

    return imgs[min(index, len(imgs) - 1)]

# ============================================================
# Body presets (TABLE-DRIVEN, NO STRING LOGIC)
# ============================================================
BODY_PRESETS = {
    "whale_shark": {"segments":[12,15,18,17,16],"spacing":10,"follow_speed":0.6,"turn_speed":0.05},
    "blue_whale": {"segments":[18,20,22,20],"spacing":22,"follow_speed":0.3,"turn_speed":0.05},
    "orca": {"segments":[12,14,16,14],"spacing":15,"follow_speed":0.45,"turn_speed":0.4},
    "great_white": {"segments":[12,14,16],"spacing":5,"follow_speed":0.5,"turn_speed":0.45},
    "bull_shark": {"segments":[10,12],"spacing":12,"follow_speed":0.5,"turn_speed":0.45},
    "sandbar_shark": {"segments":[10,12],"spacing":12,"follow_speed":0.5,"turn_speed":0.45},
    "dolphin": {"segments":[8,10],"spacing":12,"follow_speed":0.5,"turn_speed":0.45},
}

SPECIES_KEY_MAP = {
    "Sandbar Shark": "sandbar_shark",
    "Bull Shark": "bull_shark",
    "Great White": "great_white",
    "Orca": "orca",
    "Blue Whale": "blue_whale",
    "Whale Shark": "whale_shark",
    "Dolphin": "dolphin",
}

# ============================================================
# Body Animation (PURE VISUAL, CAMERA-AGNOSTIC)
# ============================================================
class BodyAnimation:
    def __init__(self, species, color):
        self.species = species
        self.key = SPECIES_KEY_MAP.get(
            species, species.lower().replace(" ", "_")
        )

        if self.key not in BODY_PRESETS:
            raise KeyError(f"No BODY_PRESET for species '{species}'")

        p = BODY_PRESETS[self.key]
        self.segment_sizes = p["segments"]
        self.spacing = p["spacing"]
        self.follow_speed = p["follow_speed"]
        self.turn_speed = p["turn_speed"]
        self.color = color

        self.segments = []
        self.angles = []

        self.prev_head = None
        self.head_angle = 0

    def init_from_head(self, x, y):
        self.segments = [
            (x - i * self.spacing, y)
            for i in range(len(self.segment_sizes))
        ]
        self.angles = [0] * len(self.segment_sizes)

    def update(self, hx, hy):
        if not self.segments:
            self.init_from_head(hx, hy)

        if self.prev_head:
            dx = hx - self.prev_head[0]
            dy = hy - self.prev_head[1]
            if dx != 0 or dy != 0:
                self.head_angle = math.degrees(math.atan2(dy, dx))
        self.prev_head = (hx, hy)

        new = [(hx, hy)]
        for i in range(1, len(self.segments)):
            px, py = new[i - 1]
            cx, cy = self.segments[i]
            dx, dy = px - cx, py - cy
            d = math.hypot(dx, dy)
            if d > 0:
                tx = px - dx / d * self.spacing
                ty = py - dy / d * self.spacing
                cx += (tx - cx) * self.follow_speed
                cy += (ty - cy) * self.follow_speed
            new.append((cx, cy))
        self.segments = new

        self.angles[0] = self.head_angle

        for i in range(1, len(self.segments)):
            px, py = self.segments[i - 1]
            cx, cy = self.segments[i]
            t = math.degrees(math.atan2(py - cy, px - cx))
            diff = (t - self.angles[i] + 180) % 360 - 180
            self.angles[i] += math.sin(
                math.radians(diff)
            ) * self.turn_speed * 180

    def draw(self, surf, vx, vy, zoom):
        """
        Draws body segments.
        - vx, vy: camera top-left in world space
        - zoom: accepted for compatibility (expected to be 1.0)
        """
        for i, (x, y) in enumerate(self.segments):
            sprite = get_sprite(self.key, i)
            sx = (x - vx) * zoom
            sy = (y - vy) * zoom

            if sprite:
                img = pygame.transform.rotate(
                    pygame.transform.smoothscale(
                        sprite,
                        (int(40 * zoom), int(40 * zoom)),
                    ),
                    -self.angles[i],
                )
                surf.blit(img, img.get_rect(center=(sx, sy)))
            else:
                pygame.draw.circle(
                    surf,
                    self.color,
                    (int(sx), int(sy)),
                    int(self.segment_sizes[i] * zoom),
                )

    @classmethod
    def from_species(cls, species, color):
        key = SPECIES_KEY_MAP.get(
            species, species.lower().replace(" ", "_")
        )
        if key not in BODY_PRESETS:
            return None
        return cls(species, color)
