"""
Renderer - handles drawing utilities and camera
"""
import pygame
import math


class Camera:
    def __init__(self, width, height, world_width, world_height):
        self.x = 0
        self.y = 0
        self.width = width
        self.height = height
        self.world_width = world_width
        self.world_height = world_height
        self.target_x = 0
        self.target_y = 0
        self.shake = 0
        self.shake_intensity = 0

    def follow(self, target_x, target_y):
        self.target_x = target_x - self.width // 2
        self.target_y = target_y - self.height // 2
        # Smooth follow
        self.x += (self.target_x - self.x) * 0.1
        self.y += (self.target_y - self.y) * 0.1
        # Clamp
        self.x = max(0, min(self.x, self.world_width - self.width))
        self.y = max(0, min(self.y, self.world_height - self.height))

    def apply(self, rect):
        sx = self.shake_intensity * math.sin(self.shake * 0.5) if self.shake > 0 else 0
        sy = self.shake_intensity * math.cos(self.shake * 0.7) if self.shake > 0 else 0
        return pygame.Rect(rect.x - int(self.x) + int(sx),
                           rect.y - int(self.y) + int(sy),
                           rect.width, rect.height)

    def apply_pos(self, x, y):
        sx = self.shake_intensity * math.sin(self.shake * 0.5) if self.shake > 0 else 0
        sy = self.shake_intensity * math.cos(self.shake * 0.7) if self.shake > 0 else 0
        return (x - int(self.x) + int(sx), y - int(self.y) + int(sy))

    def do_shake(self, intensity=8, duration=20):
        self.shake = duration
        self.shake_intensity = intensity

    def update(self):
        if self.shake > 0:
            self.shake -= 1
            if self.shake == 0:
                self.shake_intensity = 0


class Renderer:
    def __init__(self, screen, width, height):
        self.screen = screen
        self.width = width
        self.height = height

    def draw_rect(self, color, rect, border=0):
        pygame.draw.rect(self.screen, color, rect, border)

    def draw_text(self, text, x, y, size=20, color=(255, 255, 255), font_name="courier", bold=False):
        font = pygame.font.SysFont(font_name, size, bold=bold)
        surf = font.render(text, True, color)
        self.screen.blit(surf, (x, y))
        return surf.get_width()

    def draw_text_centered(self, text, y, size=20, color=(255, 255, 255)):
        font = pygame.font.SysFont("courier", size, bold=True)
        surf = font.render(text, True, color)
        self.screen.blit(surf, (self.width // 2 - surf.get_width() // 2, y))

    def draw_health_bar(self, x, y, current, maximum, width=100, height=12):
        pygame.draw.rect(self.screen, (60, 0, 0), (x, y, width, height))
        ratio = max(0, current / maximum)
        color = (50, 255, 50) if ratio > 0.5 else (255, 200, 0) if ratio > 0.25 else (255, 50, 50)
        pygame.draw.rect(self.screen, color, (x, y, int(width * ratio), height))
        pygame.draw.rect(self.screen, (200, 200, 200), (x, y, width, height), 1)

    def draw_background_gradient(self, top_color, bottom_color):
        for y in range(self.height):
            ratio = y / self.height
            r = int(top_color[0] + (bottom_color[0] - top_color[0]) * ratio)
            g = int(top_color[1] + (bottom_color[1] - top_color[1]) * ratio)
            b = int(top_color[2] + (bottom_color[2] - top_color[2]) * ratio)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (self.width, y))

    def draw_particle_effect(self, particles):
        for p in particles:
            alpha_surf = pygame.Surface((p['size']*2, p['size']*2), pygame.SRCALPHA)
            alpha = int(p.get('life', 1.0) * 255)
            color = (*p['color'][:3], alpha)
            pygame.draw.circle(alpha_surf, color, (p['size'], p['size']), p['size'])
            self.screen.blit(alpha_surf, (int(p['x'] - p['size']), int(p['y'] - p['size'])))
