import pygame
import settings
import os

pygame.init()
screen = pygame.display.set_mode(
    (settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT)
)
pygame.display.set_caption("Marine Ecosystem Simulation")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 22)

BG_PATH = os.path.join("images", "background.png")
bg_img = pygame.image.load(BG_PATH).convert_alpha()
bg_img = pygame.transform.smoothscale(
    bg_img,
    (settings.WORLD_WIDTH, settings.WORLD_HEIGHT),
)

settings.spawn_animals_for_day(settings.current_day)

running = True
while running:
    dt = clock.tick(settings.FPS) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

            elif event.key == pygame.K_SPACE:
                settings.playing = not settings.playing

            elif event.key == pygame.K_RETURN:
                settings.playing = False
                settings.transitioning = False
                settings.current_day = min(
                    settings.current_day + 1, settings.max_day
                )
                settings.spawn_animals_for_day(settings.current_day)

            elif event.key == pygame.K_0:
                settings.playing = False
                settings.transitioning = False
                settings.current_day = 0
                settings.spawn_animals_for_day(settings.current_day)

    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        settings.move_camera(-settings.CAMERA_SPEED, 0)
    if keys[pygame.K_RIGHT]:
        settings.move_camera(settings.CAMERA_SPEED, 0)
    if keys[pygame.K_UP]:
        settings.move_camera(0, -settings.CAMERA_SPEED)
    if keys[pygame.K_DOWN]:
        settings.move_camera(0, settings.CAMERA_SPEED)

    if (
        settings.playing
        and not settings.transitioning
        and settings.current_day < settings.max_day
    ):
        settings.assign_targets(settings.current_day + 1)
        settings.transitioning = True
        settings.transition_timer = 0.0

    if settings.transitioning:
        settings.transition_timer += dt
        arrived = True

        for a in settings.animals:
            if not a.update(dt):
                arrived = False

        if arrived or settings.transition_timer >= settings.TRANSITION_DURATION:
            settings.current_day += 1
            settings.transitioning = False
            settings.transition_timer = 0.0

    screen.fill((10, 60, 140))
    screen.blit(bg_img, (-settings.camera_x, -settings.camera_y))

    cell = settings.BASE_CELL_SIZE
    for x in range(settings.GRID_W):
        for y in range(settings.GRID_H):
            wx = x * cell - settings.camera_x
            wy = y * cell - settings.camera_y
            pygame.draw.rect(
                screen, (40, 40, 40), (wx, wy, cell, cell), 1
            )

    for a in settings.animals:
        a.draw(screen)

    sidebar_x = settings.WINDOW_WIDTH - settings.SIDE_PANEL_WIDTH
    pygame.draw.rect(
        screen, (30, 30, 30),
        (sidebar_x, 0, settings.SIDE_PANEL_WIDTH, settings.WINDOW_HEIGHT),
    )

    screen.blit(
        font.render(f"Day: {settings.current_day}", True, (255, 255, 255)),
        (sidebar_x + 10, 10),
    )

    y = 50
    for s, c in settings.population_counts().items():
        screen.blit(
            font.render(f"{s}: {c}", True, (255, 255, 255)),
            (sidebar_x + 10, y),
        )
        y += 22

    if not settings.playing:
        screen.blit(
            font.render("PAUSED", True, (255, 180, 180)),
            (sidebar_x + 10, settings.WINDOW_HEIGHT - 30),
        )

    pygame.display.flip()

pygame.quit()
