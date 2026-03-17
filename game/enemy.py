"""
Enemy - robot enemies with simple rule-based AI
"""
import pygame
import random
import math

from engine.physics import apply_gravity, resolve_platform_collision


class Enemy:
    TYPES = {
        "patrol": {"color": (180, 50, 50), "health": 40, "speed": 80, "damage": 10, "size": (28, 38)},
        "charger": {"color": (200, 100, 20), "health": 60, "speed": 160, "damage": 20, "size": (32, 42)},
        "shooter": {"color": (100, 50, 180), "health": 30, "speed": 40, "damage": 15, "size": (26, 36)},
        "tank": {"color": (80, 80, 80), "health": 100, "speed": 50, "damage": 25, "size": (40, 50)},
    }

    def __init__(self, x, y, enemy_type="patrol", patrol_range=200):
        data = self.TYPES.get(enemy_type, self.TYPES["patrol"])
        w, h = data["size"]
        self.rect = pygame.Rect(x, y, w, h)
        self.vx = 0
        self.vy = 0
        self.on_ground = False
        self.enemy_type = enemy_type
        self.color = data["color"]
        self.health = data["health"]
        self.max_health = data["health"]
        self.speed = data["speed"]
        self.damage = data["damage"]
        self.alive = True

        # AI state
        self.state = "patrol"  # patrol, chase, attack, stun
        self.patrol_start = x
        self.patrol_range = patrol_range
        self.patrol_dir = 1
        self.facing = 1
        self.detect_range = 250
        self.attack_range = 50
        self.attack_timer = 0
        self.attack_cooldown = 1.2
        self.stun_timer = 0
        self.hurt_timer = 0

        # Shooter specific
        self.shoot_timer = 0
        self.shoot_cooldown = 2.5
        self.projectiles = []

        # Charge specific
        self.charge_timer = 0
        self.is_charging = False

        # Animation
        self.anim_timer = 0
        self.anim_frame = 0
        self.eye_glow = 255

    def update(self, dt, player, platforms):
        if not self.alive:
            return

        if self.hurt_timer > 0:
            self.hurt_timer -= dt
        if self.stun_timer > 0:
            self.stun_timer -= dt
            self.vx = 0
            apply_gravity(self, dt)
            resolve_platform_collision(self, platforms, dt)
            return
        if self.attack_timer > 0:
            self.attack_timer -= dt
        if self.shoot_timer > 0:
            self.shoot_timer -= dt

        dist_x = player.rect.centerx - self.rect.centerx
        dist_y = player.rect.centery - self.rect.centery
        dist = math.sqrt(dist_x**2 + dist_y**2)

        # Rule-based AI
        if self.enemy_type == "patrol":
            self._patrol_ai(dt, dist, dist_x, player)
        elif self.enemy_type == "charger":
            self._charger_ai(dt, dist, dist_x, player)
        elif self.enemy_type == "shooter":
            self._shooter_ai(dt, dist, dist_x, player)
        elif self.enemy_type == "tank":
            self._tank_ai(dt, dist, dist_x, player)

        apply_gravity(self, dt)
        resolve_platform_collision(self, platforms, dt)

        # Update projectiles
        for proj in self.projectiles[:]:
            proj['x'] += proj['vx'] * dt
            proj['y'] += proj['vy'] * dt
            proj['life'] -= dt
            if proj['life'] <= 0:
                self.projectiles.remove(proj)
            elif player.rect.collidepoint(proj['x'], proj['y']):
                player.take_damage(self.damage)
                self.projectiles.remove(proj)

        # Animation
        self.anim_timer += dt
        if self.anim_timer > 0.15:
            self.anim_timer = 0
            self.anim_frame = (self.anim_frame + 1) % 4

    def _patrol_ai(self, dt, dist, dist_x, player):
        if dist < self.detect_range:
            self.state = "chase"
        if self.state == "chase":
            self.facing = 1 if dist_x > 0 else -1
            if dist > self.attack_range:
                self.vx = self.facing * self.speed
            else:
                self.vx = 0
                if self.attack_timer <= 0:
                    player.take_damage(self.damage)
                    self.attack_timer = self.attack_cooldown
        else:
            # Patrol
            self.vx = self.patrol_dir * self.speed * 0.5
            self.facing = self.patrol_dir
            if abs(self.rect.x - self.patrol_start) > self.patrol_range:
                self.patrol_dir *= -1

    def _charger_ai(self, dt, dist, dist_x, player):
        if dist < self.detect_range:
            self.state = "chase"
        if self.state == "chase":
            self.facing = 1 if dist_x > 0 else -1
            if not self.is_charging:
                if dist < 200 and self.charge_timer <= 0:
                    self.is_charging = True
                    self.charge_timer = 0.6
                    self.vx = self.facing * self.speed * 2.5
                else:
                    self.vx = self.facing * self.speed * 0.8
                    if dist <= self.attack_range and self.attack_timer <= 0:
                        player.take_damage(self.damage)
                        self.attack_timer = self.attack_cooldown
            else:
                self.charge_timer -= dt
                if self.charge_timer <= 0:
                    self.is_charging = False
                    self.vx = 0
                if self.rect.colliderect(player.rect):
                    player.take_damage(self.damage * 1.5)
                    self.is_charging = False
        else:
            self.vx = self.patrol_dir * self.speed * 0.3
            if abs(self.rect.x - self.patrol_start) > self.patrol_range:
                self.patrol_dir *= -1

    def _shooter_ai(self, dt, dist, dist_x, player):
        if dist < self.detect_range:
            self.state = "shoot"
        if self.state == "shoot":
            self.facing = 1 if dist_x > 0 else -1
            # Keep distance
            if dist < 150:
                self.vx = -self.facing * self.speed
            elif dist > 300:
                self.vx = self.facing * self.speed * 0.5
            else:
                self.vx = 0
            # Shoot
            if self.shoot_timer <= 0:
                self.shoot_timer = self.shoot_cooldown
                angle = math.atan2(player.rect.centery - self.rect.centery,
                                   player.rect.centerx - self.rect.centerx)
                speed = 280
                self.projectiles.append({
                    'x': float(self.rect.centerx),
                    'y': float(self.rect.centery),
                    'vx': math.cos(angle) * speed,
                    'vy': math.sin(angle) * speed,
                    'life': 2.0
                })
        else:
            self.vx = 0

    def _tank_ai(self, dt, dist, dist_x, player):
        if dist < self.detect_range * 1.5:
            self.state = "chase"
        if self.state == "chase":
            self.facing = 1 if dist_x > 0 else -1
            if dist > self.attack_range * 1.5:
                self.vx = self.facing * self.speed
            else:
                self.vx = 0
                if self.attack_timer <= 0:
                    player.take_damage(self.damage)
                    self.attack_timer = self.attack_cooldown * 1.5
        else:
            self.vx = 0

    def take_damage(self, amount):
        self.health -= amount
        self.hurt_timer = 0.2
        self.stun_timer = 0.15
        if self.health <= 0:
            self.alive = False
            return True
        return False

    def draw(self, screen, camera):
        if not self.alive:
            return
        pos = camera.apply(self.rect)

        # Flash when hurt
        ec = self.color
        if self.hurt_timer > 0:
            ec = (255, 255, 255)

        # Body
        pygame.draw.rect(screen, ec, pos, border_radius=3)

        # Eye
        glow = int(abs(math.sin(pygame.time.get_ticks() * 0.003)) * 180 + 75)
        eye_color = (255, glow, 0) if self.enemy_type != "shooter" else (200, 0, 255)
        ex = pos.centerx + (6 if self.facing == 1 else -6)
        ey = pos.y + pos.height // 3
        pygame.draw.circle(screen, eye_color, (ex, ey), 5)
        pygame.draw.circle(screen, (255, 255, 0), (ex, ey), 2)

        # Darker panel
        pygame.draw.rect(screen, (ec[0]//2, ec[1]//2, ec[2]//2),
                         (pos.x + 4, pos.y + pos.height//2, pos.width - 8, pos.height//3), border_radius=2)

        # Charge glow for charger
        if self.enemy_type == "charger" and self.is_charging:
            glow_surf = pygame.Surface((pos.width + 20, pos.height + 20), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (255, 150, 0, 80),
                             (0, 0, pos.width+20, pos.height+20), border_radius=5)
            screen.blit(glow_surf, (pos.x - 10, pos.y - 10))

        # Health bar
        self._draw_health_bar(screen, pos)

        # Projectiles
        for proj in self.projectiles:
            px, py = camera.apply_pos(int(proj['x']), int(proj['y']))
            pygame.draw.circle(screen, (200, 50, 255), (px, py), 5)
            pygame.draw.circle(screen, (255, 150, 255), (px, py), 3)

    def _draw_health_bar(self, screen, pos):
        bw = pos.width
        bh = 4
        bx = pos.x
        by = pos.y - 8
        pygame.draw.rect(screen, (60, 0, 0), (bx, by, bw, bh))
        ratio = self.health / self.max_health
        pygame.draw.rect(screen, (255, 80, 80), (bx, by, int(bw * ratio), bh))
