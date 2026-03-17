"""
Robot Companion - ARIA (Adaptive Reasoning Intelligence Assistant)
Follows the player, gives hints, triggers dialogue
"""
import pygame
import math
import random


class RobotCompanion:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 28, 36)
        self.vx = 0
        self.vy = 0
        self.on_ground = False
        self.facing = 1
        self.health = 150
        self.max_health = 150
        self.alive = True

        # AI state
        self.state = "follow"  # follow, idle, hint, alert
        self.follow_distance = 80
        self.target_x = x
        self.hover_offset = 0
        self.hover_timer = 0

        # Dialogue / hints
        self.hint_queue = []
        self.current_hint = None
        self.hint_timer = 0
        self.hint_duration = 4.0
        self.hint_bubble_alpha = 0

        # Animation
        self.anim_timer = 0
        self.eye_glow = 0
        self.eye_glow_dir = 1
        self.antenna_angle = 0
        self.particle_timer = 0
        self.particles = []

        # Personality lines
        self.idle_lines = [
            "I'm detecting life signs ahead.",
            "Stay close, human.",
            "My sensors are... curious about you.",
            "The wasteland holds many secrets.",
            "I calculate a 73% chance of survival. Improving.",
        ]
        self.last_idle_time = 0

    def update(self, dt, player, platforms):
        if not self.alive:
            return

        self.hover_timer += dt
        self.hover_offset = math.sin(self.hover_timer * 2.5) * 4

        self.antenna_angle = math.sin(self.hover_timer * 3) * 15

        # Eye glow pulse
        self.eye_glow += self.eye_glow_dir * dt * 120
        if self.eye_glow > 255:
            self.eye_glow = 255
            self.eye_glow_dir = -1
        if self.eye_glow < 80:
            self.eye_glow = 80
            self.eye_glow_dir = 1

        # Follow player
        dx = player.rect.centerx - self.rect.centerx
        if abs(dx) > self.follow_distance:
            self.facing = 1 if dx > 0 else -1
            self.vx = self.facing * 180
        else:
            self.vx = 0

        # Float-accurate horizontal movement
        if not hasattr(self, 'fx'):
            self.fx = float(self.rect.x)
        self.fx += self.vx * dt
        self.rect.x = int(self.fx)
        # Clamp companion near player height
        target_y = player.rect.top - 10
        self.rect.y += (target_y - self.rect.y) * 0.08

        # Apply hover
        draw_y = self.rect.y + int(self.hover_offset)

        # Hint timer
        if self.hint_timer > 0:
            self.hint_timer -= dt
            self.hint_bubble_alpha = min(255, self.hint_bubble_alpha + 10)
            if self.hint_timer <= 0:
                self.current_hint = None
                self.hint_bubble_alpha = 0
                if self.hint_queue:
                    self.say(self.hint_queue.pop(0))
        else:
            self.hint_bubble_alpha = max(0, self.hint_bubble_alpha - 5)

        # Idle chatter
        self.last_idle_time += dt
        if self.last_idle_time > 30 and not self.current_hint:
            self.last_idle_time = 0
            if random.random() < 0.3:
                self.say(random.choice(self.idle_lines))

        # Particles
        self.particle_timer += dt
        if self.particle_timer > 0.15:
            self.particle_timer = 0
            self.particles.append({
                'x': float(self.rect.centerx),
                'y': float(self.rect.bottom - 5 + self.hover_offset),
                'vx': random.uniform(-15, 15),
                'vy': random.uniform(10, 40),
                'life': 1.0,
                'size': random.randint(1, 3),
                'color': (100, 200, 255)
            })

        for p in self.particles[:]:
            p['x'] += p['vx'] * dt
            p['y'] += p['vy'] * dt
            p['life'] -= dt * 2.5
            if p['life'] <= 0:
                self.particles.remove(p)

    def say(self, text, duration=4.0):
        self.current_hint = text
        self.hint_timer = duration
        self.hint_duration = duration
        self.hint_bubble_alpha = 0

    def queue_hint(self, text):
        if text not in self.hint_queue and text != self.current_hint:
            self.hint_queue.append(text)
        if not self.current_hint:
            self.say(self.hint_queue.pop(0))

    def draw(self, screen, camera):
        if not self.alive:
            return

        hover_rect = pygame.Rect(self.rect.x, self.rect.y + int(self.hover_offset),
                                 self.rect.width, self.rect.height)
        pos = camera.apply(hover_rect)
        cx, cy = pos.centerx, pos.centery

        # Draw particles first
        for p in self.particles:
            alpha = int(p['life'] * 200)
            s = pygame.Surface((p['size']*2+2, p['size']*2+2), pygame.SRCALPHA)
            pygame.draw.circle(s, (100, 200, 255, alpha), (p['size']+1, p['size']+1), p['size'])
            px, py = camera.apply_pos(int(p['x']), int(p['y']))
            screen.blit(s, (px - p['size'], py - p['size']))

        # Body
        body_color = (60, 80, 100)
        pygame.draw.rect(screen, body_color, (pos.x + 3, pos.y + 12, 22, 20), border_radius=4)
        # Chest panel
        pygame.draw.rect(screen, (80, 140, 180), (pos.x + 7, pos.y + 16, 14, 10), border_radius=2)
        # Chest light
        chest_glow = int(self.eye_glow * 0.6)
        pygame.draw.circle(screen, (0, chest_glow, chest_glow), (cx, pos.y + 21), 4)

        # Head
        pygame.draw.rect(screen, (70, 95, 115), (pos.x + 4, pos.y, 20, 14), border_radius=3)

        # Eyes
        eye_color = (0, int(self.eye_glow), int(self.eye_glow * 0.8))
        pygame.draw.circle(screen, eye_color, (cx - 5, pos.y + 7), 4)
        pygame.draw.circle(screen, eye_color, (cx + 5, pos.y + 7), 4)
        pygame.draw.circle(screen, (200, 255, 255), (cx - 5, pos.y + 7), 2)
        pygame.draw.circle(screen, (200, 255, 255), (cx + 5, pos.y + 7), 2)

        # Antenna
        ant_rad = math.radians(self.antenna_angle)
        ant_end_x = cx + int(math.sin(ant_rad) * 10)
        ant_end_y = pos.y - 8 - int(math.cos(ant_rad) * 4)
        pygame.draw.line(screen, (120, 160, 180), (cx, pos.y), (ant_end_x, ant_end_y), 2)
        pygame.draw.circle(screen, (0, 255, 200), (ant_end_x, ant_end_y), 3)

        # Arms
        pygame.draw.rect(screen, body_color, (pos.x - 2, pos.y + 14, 6, 14), border_radius=2)
        pygame.draw.rect(screen, body_color, (pos.right - 4, pos.y + 14, 6, 14), border_radius=2)

        # Hint bubble
        if self.current_hint and self.hint_bubble_alpha > 10:
            self._draw_hint_bubble(screen, pos, camera)

    def _draw_hint_bubble(self, screen, pos, camera):
        font = pygame.font.SysFont("courier", 12)
        lines = self._wrap_text(self.current_hint, font, 200)
        padding = 8
        bw = 200
        bh = len(lines) * 16 + padding * 2
        bx = pos.centerx - bw // 2
        by = pos.top - bh - 14

        bubble = pygame.Surface((bw, bh), pygame.SRCALPHA)
        pygame.draw.rect(bubble, (0, 30, 50, 200), (0, 0, bw, bh), border_radius=8)
        pygame.draw.rect(bubble, (0, 200, 200, 180), (0, 0, bw, bh), 1, border_radius=8)
        bubble.set_alpha(self.hint_bubble_alpha)

        for i, line in enumerate(lines):
            text_surf = font.render(line, True, (150, 255, 255))
            bubble.blit(text_surf, (padding, padding + i * 16))

        screen.blit(bubble, (bx, by))

        # Tail
        pygame.draw.polygon(screen, (0, 100, 120),
                            [(pos.centerx - 5, by + bh),
                             (pos.centerx + 5, by + bh),
                             (pos.centerx, by + bh + 10)])

    def _wrap_text(self, text, font, max_width):
        words = text.split()
        lines = []
        current = ""
        for word in words:
            test = current + (" " if current else "") + word
            if font.size(test)[0] <= max_width - 16:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines if lines else [text]
