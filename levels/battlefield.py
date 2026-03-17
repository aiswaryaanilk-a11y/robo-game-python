"""
Level 4: The Battlefield
- War-torn wasteland, the original battleground
- Boss fight: BOVINUS-9000 (multi-phase)
- Boss puzzle phase
- Final cutscene: cow abduction and human survivors
"""
import pygame
import random
import math
from levels.base_level import BaseLevel, ColoredRect
from game.enemy import Enemy
from game.boss import Boss


class BattlefieldLevel(BaseLevel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.world_width = 3200
        self.world_height = 650

        self.boss = None
        self.boss_arena_entered = False
        self.boss_arena_rect = pygame.Rect(2000, 0, 1200, 650)
        self.boss_phase_dialogues = set()
        self.in_boss_puzzle = False
        self.boss_defeated_triggered = False

        self.explosion_timer = 0
        self.bg_fires = []
        self.smoke_particles = []
        self.smoke_timer = 0

        self.arena_gate = pygame.Rect(2000, 430, 40, 100)
        self.gate_open = False

        self.pre_boss_dialogue = False
        self.mid_enemies_dialogue = False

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

        self.platforms = []

        # Broken war-torn ground
        ground_segs = [
            (0, 500, 500, 30), (530, 510, 350, 30),
            (910, 495, 400, 30), (1340, 505, 350, 30),
            (1720, 490, 300, 30),
            # Boss arena floor
            (2050, 505, 1150, 30),
        ]
        for x, y, w, h in ground_segs:
            self.platforms.append(ColoredRect(x, y, w, h, (55, 45, 40)))

        # War debris platforms
        war_debris = [
            (150, 440, 120, 20, (70, 60, 55)),
            (380, 410, 100, 20, (65, 55, 50)),
            (600, 445, 120, 22, (75, 65, 60)),
            (820, 400, 90, 18, (65, 55, 50)),
            (1050, 430, 110, 20, (70, 60, 55)),
            (1280, 380, 100, 18, (65, 55, 50)),
            (1480, 420, 120, 20, (70, 60, 55)),
            (1700, 370, 100, 18, (65, 55, 50)),
            # Boss arena platforms
            (2200, 420, 140, 20, (60, 50, 45)),
            (2450, 380, 120, 20, (65, 55, 50)),
            (2700, 420, 130, 20, (60, 50, 45)),
            (2900, 380, 110, 20, (65, 55, 50)),
        ]
        for x, y, w, h, c in war_debris:
            self.platforms.append(ColoredRect(x, y, w, h, c))

        self.platforms.append(ColoredRect(-20, 0, 20, 700, (50, 40, 35)))
        self.platforms.append(ColoredRect(self.world_width, 0, 20, 700, (50, 40, 35)))
        self.platforms.append(ColoredRect(0, 590, self.world_width, 20, (50, 40, 35)))

        # Gauntlet enemies before boss
        self.enemies = [
            Enemy(450, 470, "patrol", 200),
            Enemy(700, 470, "charger", 150),
            Enemy(950, 470, "shooter", 0),
            Enemy(1150, 470, "tank", 0),
            Enemy(1400, 470, "charger", 150),
            Enemy(1650, 470, "shooter", 0),
        ]

        # Boss (spawns in arena)
        self.boss = Boss(2600, 380)

        # Generate background fires
        random.seed(99)
        self.bg_fires = []
        for _ in range(20):
            self.bg_fires.append({
                'x': random.randint(0, self.world_width),
                'y': random.randint(380, 520),
                'size': random.randint(8, 25),
                'phase': random.uniform(0, math.pi * 2)
            })

        self.collectibles = [
            {'x': 320, 'y': 465, 'w': 22, 'h': 22, 'type': 'health', 'value': 40},
            {'x': 800, 'y': 465, 'w': 22, 'h': 22, 'type': 'health', 'value': 40},
            {'x': 1350, 'y': 465, 'w': 22, 'h': 22, 'type': 'health', 'value': 40},
            {'x': 2100, 'y': 465, 'w': 22, 'h': 22, 'type': 'health', 'value': 50},
            {'x': 2600, 'y': 450, 'w': 22, 'h': 22, 'type': 'health', 'value': 50},
        ]

        self.interactables = []
        self.companion.say("This is it. The final battleground. Stay close and fight hard.")

    def update(self, dt, keys, events):
        result = super().update(dt, keys, events)
        if result:
            return result

        # Smoke particles
        self.smoke_timer += dt
        if self.smoke_timer > 0.1:
            self.smoke_timer = 0
            for fire in self.bg_fires[:3]:
                cam_check = abs(fire['x'] - self.camera.x) < self.width + 100
                if cam_check:
                    self.particles.append({
                        'x': float(fire['x']),
                        'y': float(fire['y']),
                        'vx': random.uniform(-15, 15),
                        'vy': random.uniform(-40, -15),
                        'life': 1.0, 'size': random.randint(5, 12),
                        'color': (80, 70, 65), 'decay': 0.6
                    })

        # Mid enemies dialogue
        if not self.mid_enemies_dialogue and self.player.rect.x > 900:
            self.mid_enemies_dialogue = True
            self.dialogue.show_dialogue(
                ["ARIA: These units are part of the original invasion force.",
                 "ARIA: I... was supposed to be among them.",
                 "ARIA: But I met a child who was kind to a broken machine.",
                 "ARIA: You gave me a reason to choose differently.",
                 "Player: I didn't do anything special.",
                 "ARIA: You smiled at me. No one had ever done that.",
                 "ARIA: That was enough."],
                speaker="ARIA"
            )

        # Pre-boss dialogue
        if not self.pre_boss_dialogue and self.player.rect.x > 1900:
            self.pre_boss_dialogue = True
            self.dialogue.show_dialogue(
                ["ARIA: BOVINUS-9000 is just ahead.",
                 "ARIA: It is the largest robot ever constructed.",
                 "ARIA: I am detecting... an anomalous life form on top of it.",
                 "ARIA: Biological. Four-legged. Mass: approximately 500 kg.",
                 "ARIA: ...A cow?",
                 "ARIA: No. That cannot be right.",
                 "ARIA: It must be a sensor error.",
                 "Player: Let's just go smash the big robot.",
                 "ARIA: ...Agreed."],
                speaker="ARIA"
            )

        # Boss arena gate - opens when pre-path cleared
        pre_boss_enemies_alive = [e for e in self.enemies if e.alive and e.rect.x < 2000]
        if not self.gate_open and len(pre_boss_enemies_alive) == 0:
            self.gate_open = True
            self.companion.say("Path clear! The arena gate is open. BOVINUS-9000 awaits!")

        # Boss arena entered
        if not self.boss_arena_entered and self.player.rect.x > 2050:
            self.boss_arena_entered = True
            self.dialogue.show_dialogue(
                ["The ground shakes.",
                 "A silhouette towers above the ruins.",
                 "BOVINUS-9000: INTRUDER DETECTED. COMBAT MODE ACTIVE.",
                 "ARIA: Now! Fight!"],
                speaker="NARRATOR"
            )

        # Update boss
        if self.boss_arena_entered and self.boss.alive:
            boss_result = self.boss.update(dt, self.player, self.platforms)

            # Boss phase transitions
            if boss_result == "PHASE2" and "phase2" not in self.boss_phase_dialogues:
                self.boss_phase_dialogues.add("phase2")
                self.cutscene.play("boss_phase2")

            elif boss_result == "PHASE3" and "phase3" not in self.boss_phase_dialogues:
                self.boss_phase_dialogues.add("phase3")
                self.cutscene.play("boss_phase3")

            elif boss_result == "PUZZLE_PHASE" and not self.in_boss_puzzle:
                self.in_boss_puzzle = True
                self.boss_phase_dialogues.add("puzzle")
                self.cutscene.play("boss_puzzle", on_complete=self._start_boss_puzzle)

            # Player attacks boss
            if self.player.is_attacking and self.boss.phase != "puzzle":
                attack_rect = self.player.get_attack_rect()
                if attack_rect.colliderect(self.boss.rect):
                    from game.player import ATTACK_DAMAGE
                    self.boss.take_damage(ATTACK_DAMAGE)

        elif self.boss_arena_entered and not self.boss.alive:
            if not self.boss_defeated_triggered:
                self.boss_defeated_triggered = True
                return "COMPLETE"

        return None

    def _start_boss_puzzle(self):
        def on_solve():
            self.in_boss_puzzle = False
            self.boss.phase = 3  # Continue to phase 3
            self.boss.health = 80
            self.companion.say("The firewall is down! The boss is vulnerable again!")

        self.puzzle_engine.start_puzzle("math", on_solve=on_solve)

    def draw(self, camera):
        # Dark war sky
        for y in range(self.height):
            ratio = y / self.height
            r = int(20 + ratio * 30)
            g = int(10 + ratio * 20)
            b = int(10 + ratio * 15)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (self.width, y))

        t = pygame.time.get_ticks() * 0.001
        cam_ox = int(camera.x * 0.3)

        # Far burning city silhouette
        for i in range(15):
            bx = i * 180 - cam_ox % 180
            bh = 80 + (i * 37) % 120
            by = 430 - bh
            pygame.draw.rect(self.screen, (30, 20, 15), (bx, by, 150, bh))
            # Fire glow on top of buildings
            fire_alpha = int(abs(math.sin(t * 2 + i)) * 80 + 40)
            s = pygame.Surface((160, 30), pygame.SRCALPHA)
            pygame.draw.rect(s, (200, 80, 0, fire_alpha), (0, 0, 160, 30))
            self.screen.blit(s, (bx - 5, by - 15))

        # Background fires
        for fire in self.bg_fires:
            fx, fy = camera.apply_pos(fire['x'], fire['y'])
            if -50 < fx < self.width + 50:
                self._draw_fire(fx, fy, fire['size'], t + fire['phase'])

        # Arena indicator
        if self.boss_arena_entered:
            arena_left, _ = camera.apply_pos(2050, 0)
            if 0 < arena_left < self.width:
                af = pygame.font.SysFont("courier", 12)
                a_s = af.render("◄ BOSS ARENA ►", True, (200, 50, 50))
                self.screen.blit(a_s, (arena_left, 50))

        self.draw_common(camera)

        # Gate
        if not self.gate_open:
            gate_pos = camera.apply(self.arena_gate)
            pygame.draw.rect(self.screen, (80, 30, 30), gate_pos)
            pygame.draw.rect(self.screen, (180, 60, 60), gate_pos, 3)
            gf = pygame.font.SysFont("courier", 11, bold=True)
            gs = gf.render("DEFEAT\nENEMIES", True, (220, 100, 100))
            self.screen.blit(gs, (gate_pos.x + 2, gate_pos.y + 10))

        # Draw boss
        if self.boss_arena_entered:
            self.boss.draw(self.screen, camera)

            # Boss health bar at top
            if self.boss.alive:
                self._draw_boss_hud()

    def _draw_fire(self, x, y, size, t):
        for layer in range(3):
            layer_size = size - layer * (size // 4)
            colors = [(255, 100, 0), (255, 180, 0), (255, 240, 100)]
            color = colors[layer]
            wobble_x = int(math.sin(t * 4 + layer) * 3)
            wobble_y = int(math.sin(t * 3) * 2)
            s = pygame.Surface((layer_size * 2, layer_size * 3), pygame.SRCALPHA)
            alpha = 180 - layer * 50
            pts = [(layer_size, 0), (0, layer_size * 2), (layer_size * 2, layer_size * 2)]
            pygame.draw.polygon(s, (*color, alpha), pts)
            self.screen.blit(s, (x - layer_size + wobble_x, y - layer_size * 2 + wobble_y))

    def _draw_boss_hud(self):
        bw = 400
        bx = self.width // 2 - bw // 2
        by = 45

        pygame.draw.rect(self.screen, (30, 0, 0), (bx, by, bw, 20))
        ratio = max(0, self.boss.health / self.boss.max_health)
        bcolor = (255, 50, 50) if ratio < 0.3 else (255, 150, 0) if ratio < 0.6 else (200, 0, 0)
        pygame.draw.rect(self.screen, bcolor, (bx, by, int(bw * ratio), 20))
        pygame.draw.rect(self.screen, (200, 0, 0), (bx, by, bw, 20), 2)

        bf = pygame.font.SysFont("courier", 13, bold=True)
        bs = bf.render(f"BOVINUS-9000 — PHASE {self.boss.phase}", True, (255, 100, 100))
        self.screen.blit(bs, (self.width // 2 - bs.get_width() // 2, by - 16))
