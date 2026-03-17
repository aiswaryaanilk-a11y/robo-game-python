"""
Boss - BOVINUS-9000: The Cow-Controlled Robot
Multi-phase fight with puzzle phase and final twist
"""
import pygame
import math
import random

from engine.physics import apply_gravity, resolve_platform_collision


class Boss:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 80, 100)
        self.vx = 0
        self.vy = 0
        self.on_ground = False
        self.health = 300
        self.max_health = 300
        self.alive = True
        self.phase = 1  # 1, 2, 3, "puzzle", "defeated"

        # Phase thresholds
        self.phase2_hp = 200
        self.phase3_hp = 100
        self.puzzle_hp = 50

        # Movement
        self.move_timer = 0
        self.target_x = x
        self.speed = 120
        self.facing = -1

        # Attacks
        self.attack_timer = 0
        self.slam_timer = 0
        self.laser_timer = 0
        self.projectiles = []
        self.shockwaves = []

        # Phase 2: eye lasers
        self.laser_active = False
        self.laser_angle = 0
        self.laser_dur = 0

        # Phase 3: rage
        self.enraged = False
        self.summon_timer = 0

        # Visual
        self.shake_offset = 0
        self.hurt_timer = 0
        self.anim_timer = 0
        self.cow_visible = False  # revealed in phase 3
        self.defeated_anim = 0

        # Defeat sequence
        self.explosion_particles = []
        self.defeat_timer = 0

    def update(self, dt, player, platforms):
        if not self.alive:
            self._update_defeat(dt)
            return None

        if self.hurt_timer > 0:
            self.hurt_timer -= dt
        self.anim_timer += dt

        # Phase transitions
        if self.health <= self.puzzle_hp and self.phase != "puzzle" and self.phase != "defeated":
            self.phase = "puzzle"
            return "PUZZLE_PHASE"

        if self.health <= self.phase3_hp and self.phase == 2:
            self.phase = 3
            self.enraged = True
            self.cow_visible = True
            self.speed = 200
            return "PHASE3"

        if self.health <= self.phase2_hp and self.phase == 1:
            self.phase = 2
            self.speed = 160
            return "PHASE2"

        # Movement toward player
        dx = player.rect.centerx - self.rect.centerx
        self.facing = 1 if dx > 0 else -1

        self.move_timer += dt
        if self.move_timer > 2.0:
            self.move_timer = 0
            self.target_x = player.rect.x + random.randint(-100, 100)

        if abs(dx) > 120:
            self.vx = self.facing * self.speed
        else:
            self.vx = 0

        # Phase attacks
        self.attack_timer += dt
        if self.phase == 1:
            self._phase1_attack(dt, player)
        elif self.phase == 2:
            self._phase2_attack(dt, player)
        elif self.phase == 3:
            self._phase3_attack(dt, player)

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
                player.take_damage(20)
                self.projectiles.remove(proj)

        # Update shockwaves
        for sw in self.shockwaves[:]:
            sw['radius'] += 200 * dt
            sw['life'] -= dt
            if sw['life'] <= 0:
                self.shockwaves.remove(sw)
            elif (abs(player.rect.centerx - sw['x']) < sw['radius'] and
                  abs(player.rect.centery - sw['y']) < 60):
                player.take_damage(15)

        # Visual shake
        self.shake_offset = math.sin(self.anim_timer * 8) * 2 if self.hurt_timer > 0 else 0
        return None

    def _phase1_attack(self, dt, player):
        if self.attack_timer > 2.0:
            self.attack_timer = 0
            # Ground slam
            if self.on_ground:
                self.vy = -350
                self.shockwaves.append({'x': self.rect.centerx, 'y': self.rect.bottom,
                                        'radius': 10, 'life': 0.8})

    def _phase2_attack(self, dt, player):
        if self.attack_timer > 1.5:
            self.attack_timer = 0
            # Shoot 3-way
            angles = [math.pi * 1.5 - 0.4, math.pi * 1.5, math.pi * 1.5 + 0.4]
            for a in angles:
                self.projectiles.append({
                    'x': float(self.rect.centerx),
                    'y': float(self.rect.top),
                    'vx': math.cos(a) * 300,
                    'vy': math.sin(a) * 300,
                    'life': 1.5
                })

        self.laser_timer += dt
        if self.laser_timer > 3.0:
            self.laser_timer = 0
            self.laser_active = True
            self.laser_dur = 1.5
            self.laser_angle = math.atan2(player.rect.centery - self.rect.centery,
                                          player.rect.centerx - self.rect.centerx)

        if self.laser_active:
            self.laser_dur -= dt
            if self.laser_dur <= 0:
                self.laser_active = False

    def _phase3_attack(self, dt, player):
        # Rapid projectiles
        self.slam_timer += dt
        if self.slam_timer > 0.8:
            self.slam_timer = 0
            angle = math.atan2(player.rect.centery - self.rect.centery,
                               player.rect.centerx - self.rect.centerx)
            for spread in [-0.2, 0, 0.2]:
                a = angle + spread
                self.projectiles.append({
                    'x': float(self.rect.centerx),
                    'y': float(self.rect.centery),
                    'vx': math.cos(a) * 350,
                    'vy': math.sin(a) * 350,
                    'life': 1.2
                })

        # Jump slam
        if self.attack_timer > 1.8:
            self.attack_timer = 0
            if self.on_ground:
                self.vy = -500
                self.shockwaves.append({'x': self.rect.centerx, 'y': self.rect.bottom,
                                        'radius': 20, 'life': 1.0})

    def _update_defeat(self, dt):
        self.defeat_timer += dt
        if self.defeat_timer < 3.0:
            self.explosion_particles.append({
                'x': self.rect.centerx + random.randint(-40, 40),
                'y': self.rect.centery + random.randint(-40, 40),
                'vx': random.uniform(-60, 60),
                'vy': random.uniform(-100, 20),
                'life': 1.0,
                'size': random.randint(4, 12),
                'color': random.choice([(255,150,0),(255,80,0),(200,200,50)])
            })

        for p in self.explosion_particles[:]:
            p['x'] += p['vx'] * dt
            p['y'] += p['vy'] * dt
            p['life'] -= dt * 1.5
            if p['life'] <= 0:
                self.explosion_particles.remove(p)

    def take_damage(self, amount):
        if self.phase == "puzzle":
            return
        self.health = max(0, self.health - amount)
        self.hurt_timer = 0.2
        if self.health <= 0:
            self.alive = False
            self.phase = "defeated"

    def draw(self, screen, camera):
        ox = int(self.shake_offset)
        draw_rect = pygame.Rect(self.rect.x + ox, self.rect.y, self.rect.width, self.rect.height)
        pos = camera.apply(draw_rect)
        cx, cy = pos.centerx, pos.centery

        # Draw defeat particles
        for p in self.explosion_particles:
            alpha = int(p['life'] * 255)
            s = pygame.Surface((p['size']*2, p['size']*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*p['color'], alpha), (p['size'], p['size']), p['size'])
            ex, ey = camera.apply_pos(int(p['x']), int(p['y']))
            screen.blit(s, (ex - p['size'], ey - p['size']))

        if not self.alive:
            return

        # Colors by phase
        colors = {1: (100, 100, 120), 2: (140, 60, 60), 3: (180, 40, 40)}
        bc = colors.get(self.phase, (100, 100, 120))
        if self.hurt_timer > 0:
            bc = (255, 255, 255)

        # Body - large imposing robot
        pygame.draw.rect(screen, bc, pos, border_radius=5)

        # Armor plates
        pygame.draw.rect(screen, (bc[0]//2, bc[1]//2, bc[2]//2),
                         (pos.x + 8, pos.y + 10, pos.width - 16, 25), border_radius=3)
        pygame.draw.rect(screen, (bc[0]//2, bc[1]//2, bc[2]//2),
                         (pos.x + 8, pos.y + 50, pos.width - 16, 25), border_radius=3)

        # Head
        pygame.draw.rect(screen, (bc[0]+20, bc[1]+20, bc[2]+20),
                         (pos.x + 15, pos.y - 25, pos.width - 30, 28), border_radius=4)

        # Eyes
        t = pygame.time.get_ticks() * 0.005
        if self.phase == 3:
            eye_color = (255, int(abs(math.sin(t)) * 255), 0)
        elif self.phase == 2:
            eye_color = (255, 100, 0)
        else:
            eye_color = (255, 50, 50)

        pygame.draw.circle(screen, eye_color, (cx - 10, pos.y - 12), 7)
        pygame.draw.circle(screen, eye_color, (cx + 10, pos.y - 12), 7)
        pygame.draw.circle(screen, (255, 255, 255), (cx - 10, pos.y - 12), 3)
        pygame.draw.circle(screen, (255, 255, 255), (cx + 10, pos.y - 12), 3)

        # Phase 2 laser
        if self.laser_active:
            lx = cx
            ly = pos.y - 12
            lend_x = lx + int(math.cos(self.laser_angle) * 400)
            lend_y = ly + int(math.sin(self.laser_angle) * 400)
            pygame.draw.line(screen, (255, 50, 50), (lx, ly), (lend_x, lend_y), 3)
            pygame.draw.line(screen, (255, 200, 200), (lx, ly), (lend_x, lend_y), 1)

        # Cow hat in phase 3 - the SECRET CONTROLLER
        if self.cow_visible:
            # Cow sits on top of robot head
            cow_x = cx - 20
            cow_y = pos.y - 50
            # Cow body (rectangle)
            pygame.draw.rect(screen, (220, 220, 220), (cow_x, cow_y, 40, 22), border_radius=3)
            # Black spots
            pygame.draw.circle(screen, (40, 40, 40), (cow_x + 10, cow_y + 8), 6)
            pygame.draw.circle(screen, (40, 40, 40), (cow_x + 28, cow_y + 12), 5)
            # Horns
            pygame.draw.polygon(screen, (200, 180, 120),
                                [(cow_x + 5, cow_y), (cow_x, cow_y - 12), (cow_x + 10, cow_y - 8)])
            pygame.draw.polygon(screen, (200, 180, 120),
                                [(cow_x + 35, cow_y), (cow_x + 40, cow_y - 12), (cow_x + 30, cow_y - 8)])
            # Cow eyes
            pygame.draw.circle(screen, (0, 0, 0), (cow_x + 14, cow_y + 7), 3)
            pygame.draw.circle(screen, (0, 0, 0), (cow_x + 26, cow_y + 7), 3)
            # Control cable going into robot head
            pygame.draw.line(screen, (80, 80, 80),
                             (cow_x + 20, cow_y + 22), (cx, pos.y - 25), 3)

            # Label
            font = pygame.font.SysFont("courier", 10, bold=True)
            label = font.render("MOO-9000 CONTROLLER", True, (255, 200, 0))
            screen.blit(label, (cx - label.get_width()//2, cow_y - 20))

        # Health bar
        bw = 120
        bx = cx - bw // 2
        by_bar = pos.y - 45 if not self.cow_visible else pos.y - 65
        pygame.draw.rect(screen, (40, 0, 0), (bx, by_bar, bw, 10))
        ratio = self.health / self.max_health
        bar_color = (255, 50, 50) if ratio < 0.3 else (255, 150, 0) if ratio < 0.6 else (200, 0, 0)
        pygame.draw.rect(screen, bar_color, (bx, by_bar, int(bw * ratio), 10))
        pygame.draw.rect(screen, (200, 0, 0), (bx, by_bar, bw, 10), 1)

        phase_font = pygame.font.SysFont("courier", 11, bold=True)
        ph_text = f"BOVINUS-9000  [PHASE {self.phase}]"
        ph_surf = phase_font.render(ph_text, True, (255, 100, 100))
        screen.blit(ph_surf, (bx, by_bar - 14))

        # Projectiles
        for proj in self.projectiles:
            px, py = camera.apply_pos(int(proj['x']), int(proj['y']))
            pygame.draw.circle(screen, (255, 100, 0), (px, py), 7)
            pygame.draw.circle(screen, (255, 255, 100), (px, py), 4)

        # Shockwaves
        for sw in self.shockwaves:
            sx, sy = camera.apply_pos(int(sw['x']), int(sw['y']))
            alpha = int(sw['life'] * 200)
            r = int(sw['radius'])
            if r > 0:
                s = pygame.Surface((r*2+4, r*2+4), pygame.SRCALPHA)
                pygame.draw.circle(s, (255, 200, 0, alpha), (r+2, r+2), r, 3)
                screen.blit(s, (sx - r - 2, sy - r - 2))
