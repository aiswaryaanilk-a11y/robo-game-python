"""
Level 3: The Beach
- Coastal ruins with ship wreckage
- Puzzle 1: Power Connections (restore radio tower)
- Puzzle 2: Connect Four (AI opponent)
- Enemies: shooter and charger robots
"""
import pygame
import random
import math
from levels.base_level import BaseLevel, ColoredRect
from game.enemy import Enemy


class BeachLevel(BaseLevel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.world_width = 3000
        self.world_height = 650
        self.puzzles_solved = 0
        self.required_puzzles = 2
        self.exit_door = None
        self.door_open = False

        self.wave_timer = 0
        self.waves = []
        self.radio_active = False
        self.dialogue_triggered = set()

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

        # Ground - beach/shore
        self.platforms = []
        ground_segs = [
            (0, 500, 600, 30), (630, 510, 350, 30),
            (1010, 495, 400, 30), (1440, 505, 350, 30),
            (1820, 490, 400, 30), (2250, 505, 400, 30),
            (2680, 490, 320, 30),
        ]
        for x, y, w, h in ground_segs:
            self.platforms.append(ColoredRect(x, y, w, h, (180, 160, 120)))

        # Ship wreckage / elevated platforms
        ships_and_rocks = [
            (150, 440, 120, 20, (80, 70, 60)),
            (350, 410, 100, 20, (75, 65, 55)),
            (560, 450, 130, 22, (90, 80, 70)),
            (750, 400, 90, 18, (80, 70, 60)),
            (950, 430, 110, 20, (85, 75, 65)),
            (1150, 380, 100, 18, (80, 70, 60)),
            (1350, 420, 120, 20, (90, 80, 70)),
            (1550, 370, 90, 18, (80, 70, 60)),
            (1750, 410, 130, 20, (85, 75, 65)),
            (1980, 380, 100, 18, (80, 70, 60)),
            (2180, 430, 120, 22, (90, 80, 70)),
            (2380, 390, 100, 18, (80, 70, 60)),
            (2580, 420, 130, 20, (85, 75, 65)),
            (2760, 380, 110, 18, (80, 70, 60)),
        ]
        for x, y, w, h, c in ships_and_rocks:
            self.platforms.append(ColoredRect(x, y, w, h, c))

        self.platforms.append(ColoredRect(-20, 0, 20, 700, (100, 90, 70)))
        self.platforms.append(ColoredRect(self.world_width, 0, 20, 700, (100, 90, 70)))
        self.platforms.append(ColoredRect(0, 590, self.world_width, 20, (100, 90, 70)))

        self.enemies = [
            Enemy(500, 470, "shooter", 0),
            Enemy(800, 470, "charger", 150),
            Enemy(1200, 470, "shooter", 0),
            Enemy(1500, 470, "patrol", 200),
            Enemy(1800, 470, "charger", 150),
            Enemy(2100, 470, "shooter", 0),
            Enemy(2400, 470, "patrol", 200),
            Enemy(2650, 470, "tank", 0),
        ]

        self.interactables = [
            {
                'x': 970, 'y': 457, 'w': 40, 'h': 38,
                'type': 'puzzle', 'puzzle': 'power',
                'color': (60, 80, 180), 'label': 'Power Grid',
                'hint': 'Restore the power grid to activate the radio tower!',
                'id': 'power_terminal'
            },
            {
                'x': 2100, 'y': 465, 'w': 36, 'h': 38,
                'type': 'puzzle', 'puzzle': 'connect4',
                'color': (80, 60, 180), 'label': 'Logic Game',
                'hint': 'The navigation computer plays Connect Four. Beat it!',
                'id': 'c4_terminal'
            },
        ]

        self.exit_door = pygame.Rect(2880, 410, 60, 90)
        self.door_open = False

        self.collectibles = [
            {'x': 300, 'y': 465, 'w': 22, 'h': 22, 'type': 'health', 'value': 30},
            {'x': 1300, 'y': 465, 'w': 22, 'h': 22, 'type': 'health', 'value': 30},
            {'x': 2200, 'y': 465, 'w': 22, 'h': 22, 'type': 'health', 'value': 30},
        ]

        # Generate initial waves
        for i in range(5):
            self.waves.append({'x': random.randint(0, 400), 'alpha': random.randint(0, 200)})

        self.companion.say("The beach. I can hear the ocean. The radio tower is somewhere ahead.")

    def _on_interact(self, obj):
        if obj['type'] == 'puzzle':
            obj['used'] = False
            self.companion.say(obj['hint'])
            puzzle_id = obj['puzzle']
            obj_ref = obj

            def on_solve():
                obj_ref['used'] = True
                obj_ref['color'] = (50, 180, 80)
                self.puzzles_solved += 1
                self.story.solve_puzzle(obj_ref['id'])
                if puzzle_id == 'power':
                    self.radio_active = True
                    self.dialogue.show_dialogue(
                        ["ARIA: Power restored! I'm picking up a signal!",
                         "ARIA: Someone is broadcasting from inland.",
                         "ARIA: They're alive... there are survivors!",
                         "Player: We have to reach them!"],
                        speaker="ARIA"
                    )
                if self.puzzles_solved >= self.required_puzzles:
                    self._unlock_exit()
                else:
                    self.companion.say("Good work! One more challenge ahead.")

            self.puzzle_engine.start_puzzle(puzzle_id, on_solve=on_solve)

    def _unlock_exit(self):
        self.door_open = True
        self.companion.say("Path to the Battlefield is open. The final challenge awaits!")
        self.dialogue.show_narration("SIGNAL ACQUIRED - Moving to Battlefield", duration=3.0)

    def update(self, dt, keys, events):
        result = super().update(dt, keys, events)
        if result:
            return result

        # Wave animation
        self.wave_timer += dt
        if self.wave_timer > 0.8:
            self.wave_timer = 0
            cam_x = int(self.camera.x)
            for w in self.waves:
                w['x'] -= 15
                if w['x'] < cam_x - 100:
                    w['x'] = cam_x + self.width + random.randint(0, 200)
                    w['alpha'] = random.randint(80, 200)

        # Story triggers
        if 'shore' not in self.dialogue_triggered and self.player.rect.x > 600:
            self.dialogue_triggered.add('shore')
            self.dialogue.show_dialogue(
                ["The sound of waves. You haven't heard it in so long.",
                 "ARIA: The ocean is unchanged. I find that... reassuring.",
                 "ARIA: The radio tower should be visible from the high ground.",
                 "ARIA: We need to restore power to it first."],
                speaker="NARRATOR"
            )

        if 'halfway' not in self.dialogue_triggered and self.player.rect.x > 1600:
            self.dialogue_triggered.add('halfway')
            self.companion.say("The signal grows stronger. Someone is definitely alive out there!")

        if self.door_open and self.player.rect.colliderect(self.exit_door):
            return "COMPLETE"

        return None

    def draw(self, camera):
        # Ocean background
        for y in range(self.height):
            ratio = y / self.height
            if ratio < 0.4:
                r = int(20 + ratio * 60)
                g = int(60 + ratio * 80)
                b = int(120 + ratio * 80)
            else:
                r = int(180 - (ratio - 0.4) * 150)
                g = int(160 - (ratio - 0.4) * 120)
                b = int(100 - (ratio - 0.4) * 80)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (self.width, y))

        cam_ox = int(camera.x * 0.2)

        # Ocean waves in background
        t = pygame.time.get_ticks() * 0.001
        for i in range(8):
            wave_y = 300 + i * 15
            wave_alpha = 60 + i * 10
            pts = []
            for wx in range(0, self.width + 50, 20):
                wy = wave_y + int(math.sin((wx + cam_ox * 0.5 + t * 50 + i * 30) * 0.05) * 8)
                pts.append((wx, wy))
            if len(pts) > 1:
                wave_surf = pygame.Surface((self.width, 4), pygame.SRCALPHA)
                pygame.draw.lines(wave_surf, (100, 200, 255, wave_alpha), False,
                                  [(p[0], 2) for p in pts], 2)
                self.screen.blit(wave_surf, (0, wave_y))

        # Shipwrecks in background
        for i in range(4):
            ship_x = i * 700 - cam_ox % 700
            ship_y = 380
            self._draw_shipwreck(ship_x, ship_y)

        self.draw_common(camera)

        # Radio tower (if power restored)
        if self.radio_active:
            cam_pos = camera.apply_pos(2500, 380)
            self._draw_radio_tower(cam_pos[0], cam_pos[1])

        # Exit door
        if self.exit_door:
            pos = camera.apply(self.exit_door)
            if self.door_open:
                pygame.draw.rect(self.screen, (30, 180, 80), pos, border_radius=5)
                pygame.draw.rect(self.screen, (100, 255, 150), pos, 3, border_radius=5)
                ef = pygame.font.SysFont("courier", 13, bold=True)
                self.screen.blit(ef.render("EXIT", True, (200, 255, 200)),
                                  (pos.centerx - 15, pos.centery - 8))
            else:
                pygame.draw.rect(self.screen, (70, 60, 90), pos, border_radius=5)
                pygame.draw.rect(self.screen, (120, 100, 140), pos, 2, border_radius=5)
                ef = pygame.font.SysFont("courier", 11)
                self.screen.blit(ef.render("LOCKED", True, (160, 140, 180)),
                                  (pos.centerx - 22, pos.centery - 8))

        pf = pygame.font.SysFont("courier", 14)
        ps = pf.render(f"Systems: {self.puzzles_solved}/{self.required_puzzles}", True,
                       (80, 200, 255) if self.puzzles_solved < self.required_puzzles else (150, 255, 150))
        self.screen.blit(ps, (self.width - ps.get_width() - 15, 15))

        if self.radio_active:
            rf = pygame.font.SysFont("courier", 13, bold=True)
            pulse = int(abs(math.sin(pygame.time.get_ticks() * 0.003)) * 255)
            rs = rf.render("📡 SIGNAL ACTIVE", True, (0, pulse, 0))
            self.screen.blit(rs, (self.width - rs.get_width() - 15, 35))

    def _draw_shipwreck(self, x, y):
        # Hull
        pts = [(x, y + 40), (x + 20, y), (x + 140, y), (x + 160, y + 40)]
        pygame.draw.polygon(self.screen, (50, 45, 40), pts)
        # Mast
        pygame.draw.line(self.screen, (60, 55, 45), (x + 80, y), (x + 80, y - 80), 3)
        pygame.draw.line(self.screen, (60, 55, 45), (x + 50, y - 50), (x + 110, y - 50), 2)

    def _draw_radio_tower(self, x, y):
        t = pygame.time.get_ticks() * 0.005
        # Tower structure
        pygame.draw.line(self.screen, (150, 150, 200), (x, y), (x, y - 100), 4)
        pygame.draw.line(self.screen, (150, 150, 200), (x - 20, y), (x, y - 60), 2)
        pygame.draw.line(self.screen, (150, 150, 200), (x + 20, y), (x, y - 60), 2)
        # Blinking light
        blink = int(abs(math.sin(t)) * 255)
        pygame.draw.circle(self.screen, (blink, 0, 0), (x, y - 100), 5)
        # Signal rings
        for r_size in range(1, 4):
            ring_alpha = int(max(0, 200 - r_size * 60 + math.sin(t - r_size * 0.5) * 50))
            ring_r = 15 + r_size * 15 + int(math.sin(t) * 5)
            s = pygame.Surface((ring_r * 2 + 4, ring_r * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(s, (0, 200, 100, ring_alpha), (ring_r + 2, ring_r + 2), ring_r, 2)
            self.screen.blit(s, (x - ring_r - 2, y - 100 - ring_r - 2))
