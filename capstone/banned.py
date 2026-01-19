import pygame
import csv
import os
import settings

# ===============================
# Pygame init
# ===============================
pygame.init()
screen = pygame.display.set_mode(
    (settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT)
)
pygame.display.set_caption("Banned Cells Editor")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 20)

# ===============================
# Load background (WORLD SPACE)
# ===============================
BG_PATH = os.path.join("images", "background.png")
bg_img = pygame.image.load(BG_PATH).convert_alpha()
bg_img = pygame.transform.smoothscale(
    bg_img,
    (settings.WORLD_WIDTH, settings.WORLD_HEIGHT),
)

# ===============================
# Grid setup (AUTHORITATIVE)
# ===============================
CELL = settings.BASE_CELL_SIZE
GRID_W = settings.GRID_W
GRID_H = settings.GRID_H

# ===============================
# State
# ===============================
banned_cells = set()   # (x, y)

dragging = False
drag_start = None
drag_end = None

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

def save_csv():
    path = os.path.join(os.getcwd(), "banned_cells.csv")
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["x", "y"])
        for x, y in sorted(banned_cells):
            writer.writerow([x, y])
    print(f"[OK] Saved {len(banned_cells)} banned cells to {path}")

# ===============================
# Main loop
# ===============================
running = True
while running:
    clock.tick(settings.FPS)

    # ===============================
    # Events
    # ===============================
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_RETURN:
                save_csv()
                running = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            dragging = True
            drag_start = event.pos
            drag_end = event.pos

        elif event.type == pygame.MOUSEMOTION and dragging:
            drag_end = event.pos

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            dragging = False
            drag_end = event.pos

            # Convert selection rectangle → world → cells
            sx0, sy0 = drag_start
            sx1, sy1 = drag_end
            sx_min, sx_max = sorted([sx0, sx1])
            sy_min, sy_max = sorted([sy0, sy1])

            wx0, wy0 = screen_to_world(sx_min, sy_min)
            wx1, wy1 = screen_to_world(sx_max, sy_max)

            c0 = world_to_cell(wx0, wy0)
            c1 = world_to_cell(wx1, wy1)

            if c0 and c1:
                x0, y0 = c0
                x1, y1 = c1

                xs = range(min(x0, x1), max(x0, x1) + 1)
                ys = range(min(y0, y1), max(y0, y1) + 1)
                selected = [(x, y) for x in xs for y in ys]

                # Decide mode automatically
                banned_count = sum(1 for c in selected if c in banned_cells)
                ban_mode = banned_count < len(selected) / 2

                for c in selected:
                    if ban_mode:
                        banned_cells.add(c)
                    else:
                        banned_cells.discard(c)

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
                pygame.draw.rect(screen, (200, 60, 60), rect)

            pygame.draw.rect(screen, (40, 40, 40), rect, 1)

    # Selection rectangle (visual feedback)
    if dragging and drag_start and drag_end:
        x0, y0 = drag_start
        x1, y1 = drag_end
        rect = pygame.Rect(
            min(x0, x1),
            min(y0, y1),
            abs(x1 - x0),
            abs(y1 - y0),
        )
        overlay = pygame.Surface(rect.size, pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 60))
        screen.blit(overlay, rect.topleft)
        pygame.draw.rect(screen, (255, 255, 255), rect, 1)

    # UI text
    screen.blit(
        font.render(
            f"Banned cells: {len(banned_cells)}",
            True,
            (255, 255, 255),
        ),
        (10, 10),
    )
    screen.blit(
        font.render(
            "Drag to select | ENTER = save | ESC = quit",
            True,
            (230, 230, 230),
        ),
        (10, 35),
    )

    pygame.display.flip()

pygame.quit()
