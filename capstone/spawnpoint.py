import pygame
import csv
import os
import settings

from animal import ANIMALS

# ===============================
# Pygame init
# ===============================
pygame.init()
screen = pygame.display.set_mode(
    (settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT)
)
pygame.display.set_caption("Starting State Editor")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 20)

# ===============================
# Print valid species (TERMINAL)
# ===============================
print("\n===============================")
print("VALID SPECIES NAMES")
print("===============================")
for s in sorted(ANIMALS.keys()):
    print(f"- {s}")
print("\nType species names EXACTLY as shown above.")
print("===============================\n")

# ===============================
# Load background
# ===============================
BG_PATH = os.path.join("images", "background.png")
bg_img = pygame.image.load(BG_PATH).convert_alpha()
bg_img = pygame.transform.smoothscale(
    bg_img,
    (settings.WORLD_WIDTH, settings.WORLD_HEIGHT),
)

# ===============================
# Load banned cells
# ===============================
BANNED_CSV = os.path.join(os.getcwd(), "banned_cells.csv")
banned_cells = set()

if os.path.exists(BANNED_CSV):
    with open(BANNED_CSV, newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            banned_cells.add((int(r["x"]), int(r["y"])))

print(f"[editor] Loaded {len(banned_cells)} banned cells")

# ===============================
# Grid
# ===============================
CELL = settings.BASE_CELL_SIZE
GRID_W = settings.GRID_W
GRID_H = settings.GRID_H

# ===============================
# Starting state being built
# ===============================
starting_state = {}

# ===============================
# Helpers
# ===============================
def screen_to_world(sx, sy):
    half_w = (settings.WINDOW_WIDTH - settings.SIDE_PANEL_WIDTH) // 2
    half_h = settings.WINDOW_HEIGHT // 2
    wx = sx - half_w + settings.camera_x
    wy = sy - half_h + settings.camera_y
    return wx, wy

def world_to_cell(wx, wy):
    x = int(wx // CELL)
    y = int(wy // CELL)
    if 0 <= x < GRID_W and 0 <= y < GRID_H:
        return x, y
    return None

def save_starting_state():
    path = os.path.join(os.getcwd(), "starting_state_generated.py")
    with open(path, "w") as f:
        f.write("STARTING_STATE = {\n\n")
        for species, entries in starting_state.items():
            f.write(f'    "{species}": [\n')
            for (x, y), count in entries:
                f.write(f"        (({x}, {y}), {count}),\n")
            f.write("    ],\n\n")
        f.write("}\n")
    print(f"\n[OK] Saved starting state to {path}")

# ===============================
# Main loop
# ===============================
running = True
while running:
    clock.tick(settings.FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

            elif event.key == pygame.K_RETURN:
                save_starting_state()
                running = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            wx, wy = screen_to_world(mx, my)
            cell = world_to_cell(wx, wy)

            if not cell:
                continue

            x, y = cell

            if (x, y) in banned_cells:
                print(f"[!] Cell ({x}, {y}) is banned — cannot place animals.")
                continue

            print(f"\nSelected cell: ({x}, {y})")

            species = input("Enter species name (exact): ").strip()
            if not species:
                print("Cancelled.")
                continue

            if species not in ANIMALS:
                print("[ERROR] Unknown species name.")
                print("Valid options are:")
                for s in sorted(ANIMALS.keys()):
                    print(f"  - {s}")
                continue

            try:
                count = int(input("Enter count: "))
            except ValueError:
                print("Invalid count.")
                continue

            if count <= 0:
                print("Count must be > 0.")
                continue

            starting_state.setdefault(species, []).append(((x, y), count))
            print(f"[+] Added {count} {species} at ({x}, {y})")

    # ===============================
    # Camera movement
    # ===============================
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        settings.move_camera(-settings.CAMERA_SPEED, 0)
    if keys[pygame.K_RIGHT]:
        settings.move_camera(settings.CAMERA_SPEED, 0)
    if keys[pygame.K_UP]:
        settings.move_camera(0, -settings.CAMERA_SPEED)
    if keys[pygame.K_DOWN]:
        settings.move_camera(0, settings.CAMERA_SPEED)

    # ===============================
    # Draw
    # ===============================
    half_w = (settings.WINDOW_WIDTH - settings.SIDE_PANEL_WIDTH) // 2
    half_h = settings.WINDOW_HEIGHT // 2

    screen.fill((15, 80, 140))

    # Background
    screen.blit(
        bg_img,
        (
            -settings.camera_x + half_w,
            -settings.camera_y + half_h,
        ),
    )

    # Grid + banned cells
    for x in range(GRID_W):
        for y in range(GRID_H):
            wx = x * CELL - settings.camera_x + half_w
            wy = y * CELL - settings.camera_y + half_h
            rect = pygame.Rect(wx, wy, CELL, CELL)

            if (x, y) in banned_cells:
                pygame.draw.rect(screen, (180, 50, 50), rect)

            pygame.draw.rect(screen, (40, 40, 40), rect, 1)

    # UI
    screen.blit(
        font.render(
            "Click cell to place animals | ENTER = save | ESC = quit",
            True,
            (230, 230, 230),
        ),
        (10, 10),
    )

    pygame.display.flip()

pygame.quit()
