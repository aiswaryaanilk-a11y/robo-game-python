"""
Base Level - shared functionality for all levels
"""
import pygame
import math
import random


class BaseLevel:
    def __init__(self, screen, width, height, player, companion,
                 dialogue, cutscene, story, puzzle_engine, camera):
        self.screen = screen
        self.width = width
        self.height = height
        self.player = player
        self.companion = companion
        self.dialogue = dialogue
        self.cutscene = cutscene
        self.story = story
        self.puzzle_engine = puzzle_engine
        self.camera = camera

        self.platforms = []
        self.enemies = []
        self.interactables = []
        self.collectibles = []
        self.decorations = []
        self.particles = []
        self.world_width = 3000
        self.world_height = 700

        self.completed = False
        self.scroll_x = 0

        # Fonts
        self.font = pygame.font.SysFont("courier", 15)

    def setup(self):
        """Override to build level content."""
        pass

    def update(self, dt, keys, events):
        """Override to update level logic. Return 'COMPLETE' when done."""
        # Handle interact key
        interact_pressed = False
        for event in events:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_e, pygame.K_x):
                interact_pressed = True

        # Update enemies
        for enemy in self.enemies[:]:
            enemy.update(dt, self.player, self.platforms)
            # Enemy attacks player
            if enemy.alive and self.player.alive:
                if enemy.rect.colliderect(self.player.rect):
                    if enemy.enemy_type not in ("shooter",):
                        pass  # handled inside enemy AI

            # Player attack hits enemy
            if self.player.is_attacking and enemy.alive:
                attack_rect = self.player.get_attack_rect()
                if attack_rect.colliderect(enemy.rect):
                    from game.player import ATTACK_DAMAGE
                    enemy.take_damage(ATTACK_DAMAGE)

        self.enemies = [e for e in self.enemies if e.alive]

        # Update particles
        for p in self.particles[:]:
            p['x'] += p['vx'] * dt
            p['y'] += p['vy'] * dt
            p['life'] -= dt * p.get('decay', 1.5)
            if p['life'] <= 0:
                self.particles.remove(p)

        # Check interactables
        if interact_pressed:
            for obj in self.interactables:
                if not obj.get('used', False):
                    if self.player.rect.colliderect(
                            pygame.Rect(obj['x'] - 10, obj['y'] - 10,
                                        obj['w'] + 20, obj['h'] + 20)):
                        self._on_interact(obj)

        # Check collectibles
        for col in self.collectibles[:]:
            if self.player.rect.colliderect(
                    pygame.Rect(col['x'], col['y'], col['w'], col['h'])):
                self._on_collect(col)
                self.collectibles.remove(col)

        return None

    def _on_interact(self, obj):
        """Handle interaction with an object."""
        pass

    def _on_collect(self, col):
        """Handle collecting an item."""
        if col['type'] == 'health':
            self.player.health = min(self.player.max_health,
                                     self.player.health + col.get('value', 25))
            self.companion.say("Health pack collected! You're tougher than you look.")
            self._spawn_collect_particles(col['x'] + col['w']//2, col['y'], (80, 255, 80))

    def _spawn_collect_particles(self, x, y, color):
        for _ in range(12):
            self.particles.append({
                'x': float(x), 'y': float(y),
                'vx': random.uniform(-60, 60),
                'vy': random.uniform(-100, -20),
                'life': 1.0, 'size': random.randint(3, 7),
                'color': color, 'decay': 2.0
            })

    def draw(self, camera):
        """Override to draw level. Call super().draw_common(camera) for shared items."""
        self.draw_common(camera)

    def draw_common(self, camera):
        """Draw shared elements: platforms, enemies, interactables, particles."""
        # Platforms
        for plat in self.platforms:
            pos = camera.apply(plat)
            pygame.draw.rect(self.screen, plat.color if hasattr(plat, 'color') else (80, 80, 80), pos)
            pygame.draw.rect(self.screen, (120, 120, 120), pos, 1)

        # Interactables
        for obj in self.interactables:
            if not obj.get('used', False):
                r = pygame.Rect(obj['x'], obj['y'], obj['w'], obj['h'])
                pos = camera.apply(r)
                pygame.draw.rect(self.screen, obj.get('color', (200, 180, 50)), pos, border_radius=4)
                pygame.draw.rect(self.screen, (255, 240, 100), pos, 2, border_radius=4)
                # Interact prompt
                dist = abs(self.player.rect.centerx - (obj['x'] + obj['w']//2))
                if dist < 120:
                    ef = pygame.font.SysFont("courier", 12)
                    es = ef.render("E - " + obj.get('label', 'Interact'), True, (255, 240, 100))
                    self.screen.blit(es, (pos.x, pos.y - 18))

        # Collectibles
        for col in self.collectibles:
            r = pygame.Rect(col['x'], col['y'], col['w'], col['h'])
            pos = camera.apply(r)
            t = pygame.time.get_ticks() * 0.003
            bob = int(math.sin(t + col['x'] * 0.01) * 4)
            pos.y += bob
            if col['type'] == 'health':
                pygame.draw.rect(self.screen, (60, 200, 80), pos, border_radius=4)
                pygame.draw.rect(self.screen, (150, 255, 150), pos, 1, border_radius=4)
                cross = pygame.font.SysFont("courier", 14, bold=True)
                c = cross.render("+", True, (255, 255, 255))
                self.screen.blit(c, (pos.centerx - c.get_width()//2, pos.centery - c.get_height()//2))

        # Enemies
        for enemy in self.enemies:
            enemy.draw(self.screen, camera)

        # Particles
        for p in self.particles:
            alpha = int(p['life'] * 255)
            s = pygame.Surface((p['size']*2, p['size']*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*p['color'][:3], alpha), (p['size'], p['size']), p['size'])
            px, py = camera.apply_pos(int(p['x']), int(p['y']))
            self.screen.blit(s, (px - p['size'], py - p['size']))


class ColoredRect(pygame.Rect):
    """A rect that carries its own color."""
    def __new__(cls, x, y, w, h, color=(80, 80, 80)):
        inst = super().__new__(cls, x, y, w, h)
        return inst

    def __init__(self, x, y, w, h, color=(80, 80, 80)):
        super().__init__(x, y, w, h)
        self.color = color
