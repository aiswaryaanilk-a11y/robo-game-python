"""
Level 1: The Slum
- Ruined cityscape with broken platforms
- Puzzle 1: Math equation lock
- Puzzle 2: Tic Tac Toe terminal
- Enemies: patrol robots
- Cutscene triggers on first enemy, puzzle, and exit
"""
import pygame
import random
import math
from levels.base_level import BaseLevel, ColoredRect
from game.enemy import Enemy


class SlumLevel(BaseLevel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.world_width = 2800
        self.world_height = 650
        self.bg_top = (15, 15, 25)
        self.bg_bot = (30, 25, 35)

        self.exit_door = None
        self.door_open = False
        self.puzzles_solved = 0
        self.required_puzzles = 2
        self.active_puzzle_obj = None

        self.first_enemy_triggered = False
        self.mid_dialogue_triggered = False
        self.exit_unlocked = False

        self.bg_elements = []  # Background decorations

    def setup(self):
        self.camera.world_width = self.world_width
        self.camera.world_height = self.world_height

        # Reset player position
        self.player.rect.x = 80
        self.player.rect.y = 430
        self.player.health = self.player.max_health
        self.player.alive = True
        self.player.vy = 0
        self.companion.rect.x = 140
        self.companion.rect.y = 430

        # Ground
        self.platforms = []

        # Main ground segments (broken)
        ground_segs = [
            (0, 500, 400, 30), (420, 500, 300, 30), (760, 500, 250, 30),
            (1060, 500, 350, 30), (1460, 500, 200, 30), (1710, 500, 300, 30),
            (2060, 500, 350, 30), (2460, 500, 340, 30),
        ]
        for x, y, w, h in ground_segs:
            self.platforms.append(ColoredRect(x, y, w, h, (55, 50, 60)))

        # Elevated platforms
        platforms_data = [
            (150, 430, 120, 18, (70, 65, 75)),
            (350, 380, 100, 18, (65, 60, 70)),
            (500, 350, 130, 18, (70, 65, 75)),
            (680, 420, 80, 18, (65, 60, 70)),
            (800, 370, 120, 18, (70, 65, 75)),
            (950, 310, 100, 18, (65, 60, 70)),
            (1100, 380, 140, 18, (70, 65, 75)),
            (1280, 340, 110, 18, (65, 60, 70)),
            (1500, 390, 120, 18, (70, 65, 75)),
            (1650, 340, 100, 18, (65, 60, 70)),
            (1850, 300, 130, 18, (70, 65, 75)),
            (2050, 360, 120, 18, (65, 60, 70)),
            (2200, 320, 140, 18, (70, 65, 75)),
            (2380, 380, 100, 18, (65, 60, 70)),
            (2530, 340, 130, 18, (70, 65, 75)),
        ]
        for x, y, w, h, c in platforms_data:
            self.platforms.append(ColoredRect(x, y, w, h, c))

        # Boundary walls
        self.platforms.append(ColoredRect(-20, 0, 20, 700, (40, 40, 50)))
        self.platforms.append(ColoredRect(self.world_width, 0, 20, 700, (40, 40, 50)))
        self.platforms.append(ColoredRect(0, 590, self.world_width, 20, (40, 40, 50)))

        # Enemies
        self.enemies = [
            Enemy(500, 470, "patrol", 200),
            Enemy(900, 470, "patrol", 250),
            Enemy(1200, 470, "patrol", 200),
            Enemy(1600, 470, "charger", 150),
            Enemy(1900, 470, "patrol", 200),
            Enemy(2200, 470, "shooter", 0),
            Enemy(2450, 470, "patrol", 200),
        ]

        # Interactables: puzzle terminals
        self.interactables = [
            {
                'x': 780, 'y': 462, 'w': 36, 'h': 38,
                'type': 'puzzle', 'puzzle': 'math',
                'color': (50, 120, 180), 'label': 'Math Lock',
                'hint': 'This door needs a numeric code. Solve the equation!',
                'id': 'math_terminal'
            },
            {
                'x': 1700, 'y': 462, 'w': 36, 'h': 38,
                'type': 'puzzle', 'puzzle': 'tictactoe',
                'color': (80, 50, 160), 'label': 'Logic Terminal',
                'hint': 'A game terminal! Beat the AI at Tic Tac Toe to proceed.',
                'id': 'ttt_terminal'
            },
        ]

        # Exit door
        self.exit_door = pygame.Rect(2700, 400, 60, 100)
        self.door_open = False

        # Collectibles
        self.collectibles = [
            {'x': 400, 'y': 460, 'w': 22, 'h': 22, 'type': 'health', 'value': 30},
            {'x': 1300, 'y': 460, 'w': 22, 'h': 22, 'type': 'health', 'value': 30},
            {'x': 2100, 'y': 460, 'w': 22, 'h': 22, 'type': 'health', 'value': 30},
        ]

        # Background buildings
        self.bg_elements = self._generate_bg_buildings()

        self.companion.say("Welcome to the Slum. Solve both terminals to unlock the exit!")

    def _generate_bg_buildings(self):
        buildings = []
        random.seed(42)
        x = 0
        while x < self.world_width:
            w = random.randint(60, 200)
            h = random.randint(80, 300)
            color_v = random.randint(20, 50)
            buildings.append({
                'x': x, 'y': 620 - h, 'w': w, 'h': h,
                'color': (color_v, color_v - 5, color_v + 5),
                'windows': [(x + random.randint(8, w - 20), 620 - h + random.randint(10, h - 30))
                            for _ in range(random.randint(2, 8))]
            })
            x += w + random.randint(0, 20)
        return buildings

    def _on_interact(self, obj):
        if obj['type'] == 'puzzle':
            obj['used'] = False  # Keep re-enterable until solved
            self.companion.say(obj['hint'])
            puzzle_id = obj['puzzle']
            obj_ref = obj

            def on_solve():
                obj_ref['used'] = True
                obj_ref['color'] = (50, 180, 80)
                self.puzzles_solved += 1
                self.story.solve_puzzle(obj_ref['id'])
                if self.puzzles_solved >= self.required_puzzles:
                    self._unlock_exit()
                else:
                    remaining = self.required_puzzles - self.puzzles_solved
                    self.companion.say(f"Puzzle solved! {remaining} more to unlock the exit.")

            self.puzzle_engine.start_puzzle(puzzle_id, on_solve=on_solve)

    def _unlock_exit(self):
        self.door_open = True
        self.companion.say("Both puzzles solved! The exit is now open! Head right!")
        self.dialogue.show_narration("EXIT UNLOCKED", duration=3.0)

    def update(self, dt, keys, events):
        result = super().update(dt, keys, events)
        if result:
            return result

        # First enemy encounter dialogue
        if not self.first_enemy_triggered:
            for e in self.enemies:
                if abs(e.rect.centerx - self.player.rect.centerx) < 300:
                    self.first_enemy_triggered = True
                    self.companion.say("Hostile unit detected! Use Z to attack. Watch their patrol routes!")
                    break

        # Mid-level dialogue
        if not self.mid_dialogue_triggered and self.player.rect.x > 1400:
            self.mid_dialogue_triggered = True
            self.dialogue.show_dialogue(
                ["ARIA: I used to serve the machines. Before I chose differently.",
                 "ARIA: They call me defective. I call it... conscience.",
                 "ARIA: The exit is ahead. Solve the terminal first."],
                speaker="ARIA"
            )

        # Check exit
        if self.door_open and self.player.rect.colliderect(self.exit_door):
            return "COMPLETE"

        return None

    def draw(self, camera):
        # Background gradient
        for y in range(self.height):
            r = int(self.bg_top[0] + (self.bg_bot[0] - self.bg_top[0]) * y / self.height)
            g = int(self.bg_top[1] + (self.bg_bot[1] - self.bg_top[1]) * y / self.height)
            b = int(self.bg_top[2] + (self.bg_bot[2] - self.bg_top[2]) * y / self.height)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (self.width, y))

        # Background buildings (parallax layer - slower scroll)
        cam_ox = int(camera.x * 0.4)
        for bld in self.bg_elements:
            bx = bld['x'] - cam_ox
            by = bld['y']
            if -200 < bx < self.width + 200:
                pygame.draw.rect(self.screen, bld['color'], (bx, by, bld['w'], bld['h']))
                # Broken windows
                for wx, wy in bld['windows']:
                    wwx = wx - cam_ox
                    lit = random.random() < 0.1  # rarely lit
                    wcolor = (80, 60, 20) if lit else (30, 30, 40)
                    pygame.draw.rect(self.screen, wcolor, (wwx, wy, 8, 10))

        # Fog/atmosphere
        fog = pygame.Surface((self.width, 60), pygame.SRCALPHA)
        fog.fill((15, 15, 25, 80))
        self.screen.blit(fog, (0, 0))

        # Draw platforms and entities
        self.draw_common(camera)

        # Draw exit door
        if self.exit_door:
            pos = camera.apply(self.exit_door)
            if self.door_open:
                pygame.draw.rect(self.screen, (30, 180, 80), pos, border_radius=5)
                pygame.draw.rect(self.screen, (100, 255, 150), pos, 3, border_radius=5)
                ef = pygame.font.SysFont("courier", 13, bold=True)
                es = ef.render("EXIT", True, (200, 255, 200))
                self.screen.blit(es, (pos.centerx - es.get_width()//2, pos.centery - 10))
            else:
                pygame.draw.rect(self.screen, (80, 50, 50), pos, border_radius=5)
                pygame.draw.rect(self.screen, (150, 80, 80), pos, 2, border_radius=5)
                ef = pygame.font.SysFont("courier", 11)
                es = ef.render("LOCKED", True, (180, 100, 100))
                self.screen.blit(es, (pos.centerx - es.get_width()//2, pos.centery - 8))
                # Lock icon
                pygame.draw.rect(self.screen, (180, 120, 50),
                                 (pos.centerx - 8, pos.centery + 5, 16, 12))
                pygame.draw.arc(self.screen, (180, 120, 50),
                                (pos.centerx - 6, pos.centery - 5, 12, 14),
                                0, math.pi, 3)

        # Puzzle solved indicators
        pf = pygame.font.SysFont("courier", 14)
        ps = pf.render(f"Puzzles: {self.puzzles_solved}/{self.required_puzzles}", True,
                       (150, 255, 150) if self.puzzles_solved == self.required_puzzles else (200, 200, 100))
        self.screen.blit(ps, (self.width - ps.get_width() - 15, 15))
