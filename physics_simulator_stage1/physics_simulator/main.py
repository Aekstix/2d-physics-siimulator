import math
import pygame

from physics_object import PhysicsObject
from projectile import launch_projectile

# -------------------- Configuration --------------------
WIDTH, HEIGHT = 1000, 650
GROUND_Y = 540
FPS = 60
SCALE = 8  # pixels per meter

BLACK = (15, 18, 27)
WHITE = (235, 240, 250)
BLUE = (65, 165, 255)
GREEN = (65, 200, 125)
GRAY = (90, 100, 120)
YELLOW = (255, 205, 75)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2D Physics Simulator — Projectile Motion")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 18)
small_font = pygame.font.SysFont("consolas", 14)

# -------------------- Simulation state --------------------
gravity = 9.81
friction_coefficient = 0.44  # coefficient of kinetic friction on the ground
launch_speed = 25.0
launch_angle = 50.0
time_scale = 1.0

projectile = PhysicsObject(
    x=0.0,
    y=0.0,
    mass=1.0,
    radius=0.9
)

origin_x = 100
origin_y = GROUND_Y
running = True
paused = False
launched = False
landed = False
elapsed = 0.0
trail = []


def world_to_screen(x, y):
    """Convert meters (y positive upward) to screen pixels (y positive downward)."""
    return int(origin_x + x * SCALE), int(origin_y - y * SCALE)


def reset_simulation():
    global projectile, elapsed, trail, launched, landed, paused
    projectile = PhysicsObject(0.0, 0.0, 1.0, 0.9)
    elapsed = 0.0
    trail = []
    launched = False
    landed = False
    paused = False


def draw_text(surface, text, x, y, color=WHITE, font_obj=font):
    surface.blit(font_obj.render(text, True, color), (x, y))


def draw_scene():
    screen.fill(BLACK)

    # Grid
    for x in range(0, WIDTH, 50):
        pygame.draw.line(screen, (29, 35, 48), (x, 0), (x, HEIGHT), 1)
    for y in range(0, HEIGHT, 50):
        pygame.draw.line(screen, (29, 35, 48), (0, y), (WIDTH, y), 1)

    # Ground and launch origin
    pygame.draw.line(screen, GREEN, (0, GROUND_Y), (WIDTH, GROUND_Y), 3)
    pygame.draw.circle(screen, WHITE, (origin_x, origin_y), 4)

    # Predicted ideal trajectory (only as a guide)
    vx0 = launch_speed * math.cos(math.radians(launch_angle))
    vy0 = launch_speed * math.sin(math.radians(launch_angle))
    if vy0 > 0:
        flight_time = 2 * vy0 / gravity
        points = []
        for i in range(61):
            t = flight_time * i / 60
            x = vx0 * t
            y = vy0 * t - 0.5 * gravity * t * t
            points.append(world_to_screen(x, y))
        if len(points) > 1:
            pygame.draw.lines(screen, (65, 85, 115), False, points, 2)

    # Actual trail
    if len(trail) > 1:
        pygame.draw.lines(screen, YELLOW, False, trail, 2)

    # Projectile
    sx, sy = world_to_screen(projectile.x, projectile.y)
    pygame.draw.circle(screen, BLUE, (sx, sy), max(5, int(projectile.radius * SCALE)))

    # Velocity vector
    if launched:
        end = (int(sx + projectile.vx * 3), int(sy - projectile.vy * 3))
        pygame.draw.line(screen, YELLOW, (sx, sy), end, 3)
        pygame.draw.circle(screen, YELLOW, end, 4)

    # HUD
    draw_text(screen, "PROJECTILE MOTION", 25, 20)
    draw_text(screen, f"Speed: {launch_speed:.1f} m/s   Angle: {launch_angle:.1f} deg   Gravity: {gravity:.2f} m/s^2", 25, 52)
    draw_text(screen, f"Ground friction coefficient: {friction_coefficient:.2f}", 25, 210)
    draw_text(screen, f"Time: {elapsed:.2f} s", 25, 88)
    draw_text(screen, f"Position: x={projectile.x:.2f} m, y={projectile.y:.2f} m", 25, 116)
    draw_text(screen, f"Velocity: vx={projectile.vx:.2f} m/s, vy={projectile.vy:.2f} m/s", 25, 144)

    status = "PAUSED" if paused else ("SLIDING" if landed else ("IN FLIGHT" if launched else "READY"))
    draw_text(screen, f"Status: {status}", 25, 182, GREEN if not paused else YELLOW)

    # Instructions
    draw_text(screen, "SPACE: launch / pause    R: reset    UP/DOWN: angle    LEFT/RIGHT: speed", 25, HEIGHT - 70, WHITE, small_font)
    draw_text(screen, "G / H: decrease/increase gravity    N / M: decrease/increase friction    ESC: quit", 25, HEIGHT - 45, WHITE, small_font)
    pygame.display.flip()


# -------------------- Main loop --------------------
while running:
    frame_dt = clock.tick(FPS) / 1000.0
    frame_dt = min(frame_dt, 0.05)  # avoid a huge jump after window dragging
    sim_dt = frame_dt * time_scale

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_r:
                reset_simulation()
            elif event.key == pygame.K_SPACE:
                if not launched:
                    launch_projectile(projectile, launch_speed, launch_angle)
                    launched = True
                    paused = False
                else:
                    paused = not paused
            elif event.key == pygame.K_UP:
                launch_angle = min(85.0, launch_angle + 2.0)
            elif event.key == pygame.K_DOWN:
                launch_angle = max(5.0, launch_angle - 2.0)
            elif event.key == pygame.K_RIGHT:
                launch_speed = min(60.0, launch_speed + 1.0)
            elif event.key == pygame.K_LEFT:
                launch_speed = max(1.0, launch_speed - 1.0)
            elif event.key == pygame.K_h:
                gravity = min(25.0, gravity + 0.5)
            elif event.key == pygame.K_g:
                gravity = max(0.0, gravity - 0.5)
            elif event.key == pygame.K_n:
                friction_coefficient = max(0.0, friction_coefficient - 0.05)
            elif event.key == pygame.K_m:
                friction_coefficient = min(2.0, friction_coefficient + 0.05)

    if launched and not paused:
        if not landed:
            # While airborne, gravity changes vertical velocity.
            projectile.apply_gravity(gravity)
            projectile.update(sim_dt)

            # Detect landing. Keep horizontal velocity so the projectile
            # continues sliding along the ground (no friction in this model).
            if projectile.y <= 0:
                projectile.y = 0
                projectile.vy = 0
                landed = True
        else:
            # Once landed, kinetic friction slows the projectile horizontally.
            # Its acceleration has magnitude mu * g and opposes its motion.
            friction_acceleration = friction_coefficient * gravity
            if projectile.vx > 0:
                projectile.vx = max(0.0, projectile.vx - friction_acceleration * sim_dt)
            elif projectile.vx < 0:
                projectile.vx = min(0.0, projectile.vx + friction_acceleration * sim_dt)

            projectile.x += projectile.vx * sim_dt

        elapsed += sim_dt

        point = world_to_screen(projectile.x, projectile.y)
        trail.append(point)

        # Stop updating if it has moved beyond the visible area.
        if projectile.x > (WIDTH - origin_x) / SCALE:
            paused = True

    draw_scene()

pygame.quit()
