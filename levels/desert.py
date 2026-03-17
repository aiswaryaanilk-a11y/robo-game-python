"""
Level 2: The Desert
- Sandy wasteland with metal debris
- Puzzle 1: Pattern Recognition
- Puzzle 2: Missing Object Detection
- Enemies: charger and patrol robots
"""
import pygame
import random
import math
from levels.base_level import BaseLevel, ColoredRect
from game.enemy import Enemy


class DesertLevel(BaseLevel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.world_width = 3000
        self.world_height = 650
        self.puzzles_solved = 0
        self.required_puzzles = 2
        self.exit_door = None
        self.door_open = False

        self.sand_particles = []
        self.sand_timer = 0
        self.heat_shimmer = 0

        self.oasis_dialogue = False
        self.storm_warning = False

    def setup(self):
        self.camera.world_width = self.world_width
        self.camera.world_height = self.world_height

        self.player.rect.x = 80
        self.player.rect.y = 440
        self.player.health = self.player.max_health
        self.player.alive = True
        self.player.vy = 0
        self.companion.rect.x = 140
        self.companion.rect.y = 440

        # Ground - sandy with dunes
        self.platforms = []
        ground_segs = [
            (0, 500, 500, 30), (520, 510, 300, 30), (850, 490, 400, 30),
            (1280, 505, 350, 30), (1660, 495, 400, 30),
            (2090, 505, 350, 30), (2470, 490, 530, 30),
        ]
        for x, y, w, h in ground_segs:
            self.platforms.append(ColoredRect(x, y, w, h, (160, 130, 70)))

        # Metal debris / elevated platforms
        debris = [
            (200, 430, 100, 20, (100, 90, 70)),
            (400, 400, 80, 18, (90, 80, 65)),
            (600, 440, 120, 22, (110, 95, 70)),
            (800, 390, 90, 18, (95, 85, 65)),
            (1000, 430, 130, 20, (105, 90, 70)),
            (1150, 380, 100, 18, (90, 80, 65)),
            (1350, 410, 110, 20, (100, 90, 70)),
            (1550, 370, 90, 18, (95, 85, 65)),
            (1750, 420, 120, 20, (105, 90, 70)),
            (1950, 380, 100, 18, (90, 80, 65)),
            (2150, 410, 130, 20, (100, 90, 70)),
            (2350, 380, 100, 18, (95, 85, 65)),
            (2550, 430, 110, 22, (105, 90, 70)),
            (2700, 390, 120, 18, (90, 80, 65)),
        ]
        for x, y, w, h, c in debris:
            self.platforms.append(ColoredRect(x, y, w, h, c))

        self.platforms.append(ColoredRect(-20, 0, 20, 700, (120, 100, 60)))
        self.platforms.append(ColoredRect(self.world_width, 0, 20, 700, (120, 100, 60)))
        self.platforms.append(ColoredRect(0, 590, self.world_width, 20, (120, 100, 60)))

        # Enemies
        self.enemies = [
            Enemy(450, 470, "patrol", 200),
            Enemy(750, 470, "charger", 150),
            Enemy(1100, 470, "patrol", 200),
            Enemy(1400, 470, "charger", 150),
            Enemy(1700, 470, "patrol", 200),
            Enemy(2000, 470, "charger", 150),
            Enemy(2300, 470, "patrol", 200),
            Enemy(2600, 470, "tank", 0),
        ]

        # Puzzle terminals (ancient data terminals in desert)
        self.interactables = [
            {
                'x': 850, 'y': 462, 'w': 36, 'h': 38,
                'type': 'puzzle', 'puzzle': 'pattern',
                'color': (160, 120, 30), 'label': 'Pattern Cipher',
                'hint': 'This ancient terminal uses pattern logic. What comes next?',
                'id': 'pattern_terminal'
            },
            {
                'x': 1950, 'y': 462, 'w': 36, 'h': 38,
                'type': 'puzzle', 'puzzle': 'missing',
                'color': (140, 100, 30), 'label': 'Component Scanner',
                'hint': 'The scanner shows what parts are installed. One is missing!',
                'id': 'missing_terminal'
            },
        ]

        self.exit_door = pygame.Rect(2870, 410, 60, 90)
        self.door_open = False

        self.collectibles = [
            {'x': 350, 'y': 465, 'w': 22, 'h': 22, 'type': 'health', 'value': 30},
            {'x': 1200, 'y': 465, 'w': 22, 'h': 22, 'type': 'health', 'value': 30},
            {'x': 2200, 'y': 465, 'w': 22, 'h': 22, 'type': 'health', 'value': 30},
        ]

        self.companion.say("The desert. Stay alert. Patrol routes are longer out here.")

    def _on_interact(self, obj):
        if obj['type'] == 'puzzle':
            obj['used'] = False
            self.companion.say(obj['hint'])
            puzzle_id = obj['puzzle']
            obj_ref = obj

            def on_solve():
                obj_ref['used'] = True
                obj_ref['color'] = (80, 160, 80)
                self.puzzles_solved += 1
                self.story.solve_puzzle(obj_ref['id'])
                if self.puzzles_solved >= self.required_puzzles:
                    self._unlock_exit()
                else:
                    remaining = self.required_puzzles - self.puzzles_solved
                    self.companion.say(f"One down! {remaining} more needed to proceed.")

            self.puzzle_engine.start_puzzle(puzzle_id, on_solve=on_solve)

    def _unlock_exit(self):
        self.door_open = True
        self.companion.say("The path forward is clear! Head to the exit - I can see the coast!")
        self.dialogue.show_narration("EXIT UNLOCKED - The Beach Awaits", duration=3.0)

    def update(self, dt, keys, events):
        result = super().update(dt, keys, events)
        if result:
            return result

        # Sand wind particles
        self.sand_timer += dt
        if self.sand_timer > 0.05:
            self.sand_timer = 0
            cam_x = int(self.camera.x)
            self.particles.append({
                'x': float(cam_x + self.width + 20),
                'y': float(random.randint(300, 500)),
                'vx': random.uniform(-180, -60),
                'vy': random.uniform(-10, 10),
                'life': 1.0, 'size': random.randint(1, 3),
                'color': (200, 180, 120), 'decay': 0.8
            })

        # Storm warning
        if not self.storm_warning and self.player.rect.x > 1500:
            self.storm_warning = True
            self.companion.say("I detect a sandstorm approaching. We must reach the second terminal quickly!")

        # Oasis dialogue
        if not self.oasis_dialogue and self.player.rect.x > 1000:
            self.oasis_dialogue = True
            self.dialogue.show_dialogue(
                ["ARIA: I have memories of this desert before the war.",
                 "ARIA: There were children who played here. Families.",
                 "ARIA: I stored those memories. I don't know why.",
                 "ARIA: Perhaps that is why I am... different."],
                speaker="ARIA"
            )

        # Check exit
        if self.door_open and self.player.rect.colliderect(self.exit_door):
            return "COMPLETE"

        return None

    def draw(self, camera):
        # Sky gradient - hot desert
        for y in range(self.height):
            ratio = y / self.height
            r = int(60 + ratio * 120)
            g = int(50 + ratio * 80)
            b = int(20 + ratio * 40)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (self.width, y))

        # Sun
        sun_x = int(self.width * 0.75)
        sun_y = 80
        pygame.draw.circle(self.screen, (255, 220, 100), (sun_x, sun_y), 40)
        pygame.draw.circle(self.screen, (255, 240, 150), (sun_x, sun_y), 30)
        # Rays
        for a in range(0, 360, 30):
            ra = math.radians(a)
            t = pygame.time.get_ticks() * 0.001
            ray_len = 50 + math.sin(t + a) * 10
            x1 = sun_x + int(math.cos(ra) * 44)
            y1 = sun_y + int(math.sin(ra) * 44)
            x2 = sun_x + int(math.cos(ra) * ray_len + 44)
            y2 = sun_y + int(math.sin(ra) * ray_len + 44)
            pygame.draw.line(self.screen, (255, 200, 80, 100), (x1, y1), (x2, y2), 2)

        # Far dunes (parallax)
        cam_ox = int(camera.x * 0.3)
        for i in range(10):
            dx = i * 350 - cam_ox % 350
            dy = 420
            dw = 400
            dh = 120
            pts = [(dx, self.height),
                   (dx, dy + 30),
                   (dx + dw//3, dy),
                   (dx + dw*2//3, dy + 20),
                   (dx + dw, dy + 10),
                   (dx + dw, self.height)]
            pygame.draw.polygon(self.screen, (140, 110, 60), pts)

        # Heat shimmer effect at ground level
        self.heat_shimmer += 0.05
        shimmer_y = 380
        for sx in range(0, self.width, 40):
            shy = shimmer_y + int(math.sin(self.heat_shimmer + sx * 0.1) * 3)
            pygame.draw.line(self.screen, (180, 160, 80, 30), (sx, shy), (sx + 38, shy), 1)

        self.draw_common(camera)

        # Draw exit
        if self.exit_door:
            pos = camera.apply(self.exit_door)
            if self.door_open:
                pygame.draw.rect(self.screen, (30, 180, 80), pos, border_radius=5)
                pygame.draw.rect(self.screen, (100, 255, 150), pos, 3, border_radius=5)
                ef = pygame.font.SysFont("courier", 13, bold=True)
                self.screen.blit(ef.render("EXIT", True, (200, 255, 200)),
                                  (pos.centerx - 15, pos.centery - 8))
            else:
                pygame.draw.rect(self.screen, (100, 70, 30), pos, border_radius=5)
                pygame.draw.rect(self.screen, (160, 120, 60), pos, 2, border_radius=5)
                ef = pygame.font.SysFont("courier", 11)
                self.screen.blit(ef.render("LOCKED", True, (180, 140, 80)),
                                  (pos.centerx - 22, pos.centery - 8))

        pf = pygame.font.SysFont("courier", 14)
        ps = pf.render(f"Terminals: {self.puzzles_solved}/{self.required_puzzles}", True,
                       (255, 220, 100) if self.puzzles_solved < self.required_puzzles else (150, 255, 150))
        self.screen.blit(ps, (self.width - ps.get_width() - 15, 15))
