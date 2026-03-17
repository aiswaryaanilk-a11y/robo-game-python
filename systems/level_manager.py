"""
Level Manager - orchestrates level loading, progression, and game loop
"""
import pygame
from engine.renderer import Camera
from systems.puzzle_engine import PuzzleEngine
from levels.slum import SlumLevel
from levels.desert import DesertLevel
from levels.beach import BeachLevel
from levels.battlefield import BattlefieldLevel

LEVELS = [SlumLevel, DesertLevel, BeachLevel, BattlefieldLevel]
LEVEL_NAMES = ["The Slum", "The Desert", "The Beach", "The Battlefield"]


class LevelManager:
    def __init__(self, screen, width, height, player, companion,
                 dialogue_system, cutscene_manager, story_engine):
        self.screen = screen
        self.width = width
        self.height = height
        self.player = player
        self.companion = companion
        self.dialogue = dialogue_system
        self.cutscene = cutscene_manager
        self.story = story_engine

        self.current_level_idx = -1
        self.current_level = None

        self.camera = Camera(width, height, 3000, 700)

        self.puzzle_engine = PuzzleEngine(screen, width, height)

        # HUD
        self.font_hud = pygame.font.SysFont("courier", 15, bold=True)
        self.font_level = pygame.font.SysFont("courier", 22, bold=True)

        # State
        self.state = "idle"  # idle, intro_cutscene, playing, puzzle, outro_cutscene, transitioning
        self.transition_timer = 0

        # Companion observation cooldown
        self.observation_timer = 0

    def start_level(self, level_idx):
        self.current_level_idx = level_idx
        LevelClass = LEVELS[level_idx]
        self.current_level = LevelClass(
            self.screen, self.width, self.height,
            self.player, self.companion,
            self.dialogue, self.cutscene,
            self.story, self.puzzle_engine, self.camera
        )
        self.current_level.setup()
        self.state = "intro_cutscene"

        scene_names = ["intro_slum", "intro_desert", "intro_beach", "intro_battlefield"]
        self.cutscene.play(scene_names[level_idx], on_complete=self._on_intro_done)

    def _on_intro_done(self):
        self.state = "playing"

    def update(self, dt, keys, events):
        if self.state == "intro_cutscene":
            self.cutscene.update(dt, events)
            return None

        if self.state == "outro_cutscene":
            self.cutscene.update(dt, events)
            if not self.cutscene.is_busy():
                self._next_level()
            return None

        if self.state == "transitioning":
            self.transition_timer -= dt
            if self.transition_timer <= 0:
                self.state = "playing"
            return None

        if self.dialogue.is_busy():
            self.dialogue.update(dt, events)
            return None

        if self.puzzle_engine.active:
            self.puzzle_engine.update(dt, events)
            if not self.puzzle_engine.active and self.puzzle_engine.solved:
                self.story.solve_puzzle(f"level{self.current_level_idx}_puzzle")
                self.cutscene.play("puzzle_solve", on_complete=None)
            return None

        if self.state == "playing" and self.current_level:
            # Update player
            if self.player.alive:
                self.player.update(dt, keys, self.current_level.platforms)
            else:
                return "GAMEOVER"

            # Update companion
            self.companion.update(dt, self.player, self.current_level.platforms)

            # Update level
            result = self.current_level.update(dt, keys, events)

            if result == "COMPLETE":
                self.state = "outro_cutscene"
                if self.current_level_idx == 3:
                    self.cutscene.play("boss_defeated", on_complete=self._on_win)
                else:
                    self.dialogue.show_dialogue(
                        [self.story.get_outro(self.current_level_idx)],
                        speaker="NARRATOR",
                        on_complete=self._next_level
                    )

            if result == "GAMEOVER":
                return "GAMEOVER"

            # Camera follow
            self.camera.follow(self.player.rect.centerx, self.player.rect.centery)
            self.camera.update()

            # Companion observations
            self.observation_timer += dt
            if self.observation_timer > 20:
                self.observation_timer = 0
                from systems.ai_system import CompanionAI
                ai = CompanionAI()
                nearby = len([e for e in getattr(self.current_level, 'enemies', [])
                               if abs(e.rect.centerx - self.player.rect.centerx) < 300])
                obs = ai.generate_observation(
                    self.player.health / self.player.max_health,
                    nearby,
                    self.puzzle_engine.active
                )
                if obs:
                    self.companion.say(obs)

        return None

    def _start_outro_scene(self):
        self.state = "outro_cutscene"
        self._next_level()

    def _next_level(self):
        next_idx = self.current_level_idx + 1
        if next_idx >= len(LEVELS):
            return
        self.start_level(next_idx)

    def _on_win(self):
        self.state = "win"

    def draw(self):
        if self.current_level:
            self.current_level.draw(self.camera)

        # Draw player and companion over level
        if self.state in ("playing", "puzzle", "outro_cutscene", "intro_cutscene"):
            self.player.draw(self.screen, self.camera)
            self.companion.draw(self.screen, self.camera)

        # HUD
        self._draw_hud()

        # Systems overlay
        if self.puzzle_engine.active:
            self.puzzle_engine.draw()

        if self.cutscene.is_busy():
            self.cutscene.draw()
        elif self.dialogue.is_busy():
            self.dialogue.draw()

        # Check win
        if self.state == "win":
            return "WIN"

    def _draw_hud(self):
        # Health bar
        pygame.draw.rect(self.screen, (30, 0, 0), (15, 15, 160, 18))
        ratio = max(0, self.player.health / self.player.max_health)
        hc = (80, 255, 80) if ratio > 0.5 else (255, 200, 0) if ratio > 0.25 else (255, 60, 60)
        pygame.draw.rect(self.screen, hc, (15, 15, int(160 * ratio), 18))
        pygame.draw.rect(self.screen, (150, 150, 150), (15, 15, 160, 18), 1)

        hp_text = self.font_hud.render(f"HP: {self.player.health}/{self.player.max_health}",
                                        True, (220, 220, 220))
        self.screen.blit(hp_text, (180, 16))

        # Level name
        if self.current_level_idx >= 0:
            lname = LEVEL_NAMES[self.current_level_idx]
            ln_surf = self.font_level.render(lname, True, (180, 200, 255))
            self.screen.blit(ln_surf, (self.width // 2 - ln_surf.get_width() // 2, 10))

        # Controls hint (small, bottom left)
        hints = ["←→: Move  SPACE: Jump  Z: Attack  E: Interact"]
        hf = pygame.font.SysFont("courier", 12)
        hs = hf.render(hints[0], True, (60, 70, 90))
        self.screen.blit(hs, (10, self.height - 20))
