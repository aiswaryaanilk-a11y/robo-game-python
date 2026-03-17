"""
Physics - simple 2D physics with gravity and collision.

KEY DESIGN:
- All velocities are in pixels/second (vx, vy).
- The CALLER multiplies velocity by dt before passing to resolve_platform_collision:
      entity.vx_step = entity.vx * dt
  OR  pass dt here and we handle it internally.
- We handle it internally: vx/vy are px/s; dt is passed to resolve.
- Float sub-pixel accumulators (fx, fy) prevent int-truncation stuttering.
"""
import pygame

GRAVITY = 900          # px / s^2  — weighty but not floaty
MAX_FALL_SPEED = 650   # px / s    — terminal velocity cap


def apply_gravity(entity, dt):
    """Accelerate entity downward. Call once per frame BEFORE resolve."""
    entity.vy += GRAVITY * dt
    if entity.vy > MAX_FALL_SPEED:
        entity.vy = MAX_FALL_SPEED


def resolve_platform_collision(entity, platforms, dt=1.0):
    """
    Integrate vx/vy (px/s) over dt and resolve AABB collisions.

    Entities must expose:
        rect        – pygame.Rect  (integer, used for collision)
        vx, vy      – velocity in px/s  (float)
        on_ground   – bool, written here every frame

    Sub-pixel float accumulators (entity.fx / entity.fy) are created
    automatically on first call and kept in sync with entity.rect.
    """
    entity.on_ground = False

    # Initialise float accumulators on first call
    if not hasattr(entity, 'fx'):
        entity.fx = float(entity.rect.x)
        entity.fy = float(entity.rect.y)

    # ── X axis ──────────────────────────────────────────────────────
    entity.fx += entity.vx * dt
    new_x = int(entity.fx)
    dx = new_x - entity.rect.x
    entity.rect.x = new_x

    for plat in platforms:
        if entity.rect.colliderect(plat):
            if dx > 0:
                entity.rect.right = plat.left
            elif dx < 0:
                entity.rect.left = plat.right
            entity.vx = 0
            entity.fx = float(entity.rect.x)

    # ── Y axis ──────────────────────────────────────────────────────
    entity.fy += entity.vy * dt
    new_y = int(entity.fy)
    dy = new_y - entity.rect.y
    entity.rect.y = new_y

    for plat in platforms:
        if entity.rect.colliderect(plat):
            if dy > 0:                  # falling → land on top
                entity.rect.bottom = plat.top
                entity.on_ground = True
            elif dy < 0:               # rising → bump head
                entity.rect.top = plat.bottom
            entity.vy = 0
            entity.fy = float(entity.rect.y)

    return entity.on_ground


def check_collision_group(entity, group):
    """Return list of objects whose rect overlaps entity.rect."""
    hits = []
    for obj in group:
        r = obj.rect if hasattr(obj, 'rect') else obj
        if entity.rect.colliderect(r):
            hits.append(obj)
    return hits


def point_in_rect(px, py, rect):
    return rect.left <= px <= rect.right and rect.top <= py <= rect.bottom
