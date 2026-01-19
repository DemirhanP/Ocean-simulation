import pygame
import math
import random
from animation import BodyAnimation, BODY_PRESETS

pygame.init()
WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Animal Animation Sandbox")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 22)

# ============================================================
# Zoom
# ============================================================
zoom = 1.0
MIN_ZOOM = 0.3
MAX_ZOOM = 3.0
ZOOM_SPEED = 0.1

# ============================================================
# Species list — only those that exist in BODY_PRESETS
# ============================================================
ALL_SPECIES = [
    "Blue Whale", "Whale Shark", "Orca", "Great White",
    "Bull Shark", "Sandbar Shark", "Dolphin",
    "Barracuda", "Sun Fish", "Squid", "Anchovy", "Herring"
]

SPECIES = []
for s in ALL_SPECIES:
    if BodyAnimation.from_species(s, (0,0,0)) is not None:
        SPECIES.append(s)

COLORS = {
    "Blue Whale": (200,200,255),
    "Whale Shark": (150,200,200),
    "Orca": (255,255,255),
    "Great White": (200,200,200),
    "Bull Shark": (180,180,180),
    "Sandbar Shark": (170,170,170),
    "Dolphin": (120,200,255),
}

# ============================================================
# Spawned animals
# ============================================================
animals = []
selected_species = None

# ============================================================
# Sandbox animal (TRUE circular steering)
# ============================================================
class SandboxAnimal:
    def __init__(self, species, x, y):
        self.species = species
        self.x = x
        self.y = y
        self.tx = x
        self.ty = y

        self.speed = 4
        self.heading = random.uniform(0, math.tau)

        # Turning inertia
        self.turn_rate = 0.12
        if "Whale" in species:
            self.turn_rate = 0.04
        if "Shark" in species:
            self.turn_rate = 0.07
        if "Anchovy" in species or "Herring" in species:
            self.turn_rate = 0.2

        self.body = BodyAnimation.from_species(
            species,
            COLORS.get(species,(200,200,200))
        )
        self.body.init_from_head(x,y)

    def set_target(self,x,y):
        self.tx = x
        self.ty = y

    def update(self):
        dx = self.tx - self.x
        dy = self.ty - self.y
        dist = math.hypot(dx, dy)

        if dist > 1:
            # Desired direction
            desired = math.atan2(dy, dx)

            # Smallest signed angle difference
            diff = (desired - self.heading + math.pi) % (2 * math.pi) - math.pi

            # Turn toward target
            self.heading += max(-self.turn_rate, min(self.turn_rate, diff))

            # Forward speed depends on alignment
            alignment = max(0.0, math.cos(diff))
            move_speed = self.speed * alignment

            self.x += math.cos(self.heading) * move_speed
            self.y += math.sin(self.heading) * move_speed
        else:
            self.x = self.tx
            self.y = self.ty

        self.body.update(self.x, self.y)

    def draw(self):
        self.body.draw(screen,0,0,zoom)

# ============================================================
# UI
# ============================================================
PANEL_W = 220
CLEAR_BTN = pygame.Rect(10, HEIGHT-50, 200, 40)

def draw_ui():
    pygame.draw.rect(screen,(30,30,30),(0,0,PANEL_W,HEIGHT))
    y = 20
    for s in SPECIES:
        r = pygame.Rect(10,y,200,28)
        pygame.draw.rect(screen,(80,120,80) if s==selected_species else (80,80,80),r)
        screen.blit(font.render(s,True,(255,255,255)),(r.x+5,r.y+5))
        y += 32

    pygame.draw.rect(screen,(150,50,50),CLEAR_BTN)
    screen.blit(font.render("CLEAR (X)",True,(255,255,255)),(CLEAR_BTN.x+50,CLEAR_BTN.y+10))

# ============================================================
# Main loop
# ============================================================
running = True
while running:
    clock.tick(60)
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running=False

        elif e.type == pygame.MOUSEWHEEL:
            zoom = max(MIN_ZOOM, min(MAX_ZOOM, zoom + e.y * ZOOM_SPEED))

        elif e.type == pygame.MOUSEBUTTONDOWN:
            mx,my = e.pos

            if e.button == 1:
                if CLEAR_BTN.collidepoint(mx,my):
                    animals.clear()
                elif mx < PANEL_W:
                    y=20
                    for s in SPECIES:
                        r=pygame.Rect(10,y,200,28)
                        if r.collidepoint(mx,my):
                            selected_species=s
                        y+=32
                else:
                    if selected_species:
                        animals.append(SandboxAnimal(selected_species,mx,my))

            elif e.button == 3:
                for a in animals:
                    a.set_target(mx,my)

    for a in animals:
        a.update()

    screen.fill((10,60,140))
    for a in animals:
        a.draw()
    draw_ui()
    pygame.display.flip()

pygame.quit()
