"""
Player - the child survivor
"""
import pygame
import math
from engine.physics import apply_gravity, resolve_platform_collision

# ── Tunable constants (all in px/s or px/s²) ─────────────────────────────
MOVE_SPEED      = 160   # px/s  — comfortable walking speed
ACCEL           = 900   # px/s² — how fast we reach top speed
DECEL           = 800   # px/s² — how fast we stop when no key held
AIR_ACCEL       = 600   # px/s² — weaker control mid-air
JUMP_SPEED      = 420   # px/s upward  (positive; we negate when applying)
ATTACK_RANGE    = 60    # px
ATTACK_DAMAGE   = 25


class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 28, 44)
        self.vx = 0
        self.vy = 0
        self.on_ground = False
        self.facing = 1  # 1=right, -1=left
        self.health = 100
        self.max_health = 100
        self.alive = True

        # Animation
        self.anim_timer = 0
        self.anim_frame = 0
        self.state = "idle"  # idle, run, jump, attack, hurt

        # Combat
        self.attack_timer = 0
        self.attack_cooldown = 0.4
        self.is_attacking = False
        self.hurt_timer = 0
        self.invincible_timer = 0

        # Edge-detection flags (prevent auto-repeat triggering jump/attack)
        self._jump_held   = False
        self._attack_held = False

        # Interaction
        self.interacting = False
        self.interact_just_pressed = False

        # Particles
        self.particles = []

    def update(self, dt, keys, platforms):
        if not self.alive:
            return

        self.interact_just_pressed = False

        # ── countdown timers ─────────────────────────────────────────────
        if self.attack_timer > 0:
            self.attack_timer -= dt
            if self.attack_timer < 0:
                self.attack_timer = 0
        if self.hurt_timer > 0:
            self.hurt_timer -= dt
            self.state = "hurt"
        if self.invincible_timer > 0:
            self.invincible_timer -= dt

        # ── horizontal input → acceleration model ────────────────────────
        move_left  = keys[pygame.K_LEFT]  or keys[pygame.K_a]
        move_right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
        accel = ACCEL if self.on_ground else AIR_ACCEL

        if move_left and not move_right:
            self.vx -= accel * dt
            if self.vx < -MOVE_SPEED:
                self.vx = -MOVE_SPEED
            self.facing = -1
            if self.on_ground and self.hurt_timer <= 0:
                self.state = "run"

        elif move_right and not move_left:
            self.vx += accel * dt
            if self.vx > MOVE_SPEED:
                self.vx = MOVE_SPEED
            self.facing = 1
            if self.on_ground and self.hurt_timer <= 0:
                self.state = "run"

        else:
            # Decelerate to zero
            if self.vx > 0:
                self.vx -= DECEL * dt
                if self.vx < 0:
                    self.vx = 0
            elif self.vx < 0:
                self.vx += DECEL * dt
                if self.vx > 0:
                    self.vx = 0
            if self.on_ground and self.hurt_timer <= 0:
                self.state = "idle"

        # ── jump (edge-triggered, not held) ──────────────────────────────
        jump_key = keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]
        if jump_key and self.on_ground and not self._jump_held:
            self.vy = -JUMP_SPEED
            self.on_ground = False
            self.state = "jump"
            self._spawn_jump_particles()
        self._jump_held = bool(jump_key)    # track held state for edge detection

        if not self.on_ground and self.hurt_timer <= 0:
            self.state = "jump"

        # ── attack (edge-triggered) ───────────────────────────────────────
        attack_key = keys[pygame.K_z] or keys[pygame.K_j]
        if attack_key and not self._attack_held and self.attack_timer <= 0:
            self.attack_timer = self.attack_cooldown
            self.is_attacking = True
            self.state = "attack"
            self._spawn_attack_particles()
        self._attack_held = bool(attack_key)

        if self.attack_timer <= 0:
            self.is_attacking = False

        # ── physics ───────────────────────────────────────────────────────
        apply_gravity(self, dt)
        resolve_platform_collision(self, platforms, dt)

        # ── particles ─────────────────────────────────────────────────────
        for p in self.particles[:]:
            p['x'] += p['vx'] * dt
            p['y'] += p['vy'] * dt
            p['life'] -= dt * 2
            if p['life'] <= 0:
                self.particles.remove(p)

        # ── animation frame ───────────────────────────────────────────────
        self.anim_timer += dt
        if self.anim_timer > 0.12:
            self.anim_timer = 0
            self.anim_frame = (self.anim_frame + 1) % 4

        # ── death check ───────────────────────────────────────────────────
        if self.health <= 0:
            self.alive = False

    def take_damage(self, amount):
        if self.invincible_timer > 0:
            return
        self.health = max(0, self.health - amount)
        self.hurt_timer = 0.3
        self.invincible_timer = 1.0
        # Velocity-based knockback (physics integrates this with dt)
        self.vy = -260
        self.vx = -self.facing * 180
        # Keep float accumulators in sync so the impulse registers immediately
        if hasattr(self, 'fx'):
            self.fx = float(self.rect.x)
        if hasattr(self, 'fy'):
            self.fy = float(self.rect.y)

    def get_attack_rect(self):
        if self.facing == 1:
            return pygame.Rect(self.rect.right, self.rect.top + 10, ATTACK_RANGE, self.rect.height - 20)
        else:
            return pygame.Rect(self.rect.left - ATTACK_RANGE, self.rect.top + 10, ATTACK_RANGE, self.rect.height - 20)

    def _spawn_jump_particles(self):
        import random
        for _ in range(6):
            self.particles.append({
                'x': self.rect.centerx + random.randint(-10, 10),
                'y': self.rect.bottom,
                'vx': random.uniform(-40, 40),
                'vy': random.uniform(20, 80),
                'life': 1.0,
                'size': random.randint(2, 5),
                'color': (180, 180, 180)
            })

    def _spawn_attack_particles(self):
        import random
        for _ in range(8):
            self.particles.append({
                'x': self.rect.centerx + self.facing * 20,
                'y': self.rect.centery,
                'vx': self.facing * random.uniform(100, 200),
                'vy': random.uniform(-60, 60),
                'life': 0.5,
                'size': random.randint(3, 7),
                'color': (255, 220, 50)
            })

    def draw(self, screen, camera):
        if not self.alive:
            return

        # Blink when invincible
        if self.invincible_timer > 0 and int(self.invincible_timer * 10) % 2 == 0:
            return

        pos = camera.apply(self.rect)
        cx, cy = pos.centerx, pos.centery

        # Body colors
        body_color = (180, 120, 80)   # skin tone
        shirt_color = (60, 100, 160)  # blue shirt
        pants_color = (80, 60, 40)    # dark pants
        hair_color = (60, 40, 20)     # dark hair

        if self.state == "hurt":
            body_color = (255, 100, 100)
            shirt_color = (200, 80, 80)

        # Legs animation
        leg_offset = int(math.sin(self.anim_frame * 1.5) * 5) if self.state == "run" else 0

        # Draw pants/legs
        pygame.draw.rect(screen, pants_color, (pos.x + 4, pos.y + 26, 9, 18))
        pygame.draw.rect(screen, pants_color, (pos.x + 15, pos.y + 26, 9, 18))
        if self.state == "run":
            pygame.draw.rect(screen, pants_color, (pos.x + 4, pos.y + 26, 9, 18 + leg_offset))
            pygame.draw.rect(screen, pants_color, (pos.x + 15, pos.y + 26, 9, 18 - leg_offset))

        # Draw shirt/body
        pygame.draw.rect(screen, shirt_color, (pos.x + 3, pos.y + 14, 22, 16))

        # Draw head
        pygame.draw.rect(screen, body_color, (pos.x + 6, pos.y + 2, 16, 14))
        pygame.draw.rect(screen, hair_color, (pos.x + 6, pos.y + 2, 16, 5))

        # Eyes
        eye_x = pos.x + (14 if self.facing == 1 else 8)
        pygame.draw.rect(screen, (30, 30, 30), (eye_x, pos.y + 8, 3, 3))

        # Attack effect
        if self.is_attacking and self.attack_timer > 0.1:
            ax = pos.right if self.facing == 1 else pos.left - 30
            pygame.draw.rect(screen, (255, 220, 50), (ax, pos.y + 12, 30, 8))
            pygame.draw.rect(screen, (255, 150, 0), (ax, pos.y + 12, 30, 8), 2)

        # Draw particles
        for p in self.particles:
            alpha = int(p['life'] * 255)
            s = pygame.Surface((p['size']*2, p['size']*2), pygame.SRCALPHA)
            c = (*p['color'], alpha)
            pygame.draw.circle(s, c, (p['size'], p['size']), p['size'])
            scx, scy = camera.apply_pos(int(p['x']), int(p['y']))
            screen.blit(s, (scx - p['size'], scy - p['size']))
