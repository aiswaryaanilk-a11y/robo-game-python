"""
STEEL HEARTS: Last Child Standing
A post-apocalyptic puzzle adventure game
"""

import pygame
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from engine.renderer import Renderer
from engine.input_handler import InputHandler
from systems.level_manager import LevelManager
from systems.story_engine import StoryEngine
from systems.cutscene_manager import CutsceneManager
from systems.dialogue_system import DialogueSystem
from game.player import Player
from game.robot_companion import RobotCompanion

# Constants
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 600
FPS = 60
TITLE = "STEEL HEARTS: Last Child Standing"


class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "INTRO"  # INTRO, PLAYING, CUTSCENE, PUZZLE, GAMEOVER, WIN

        # Core systems
        self.renderer = Renderer(self.screen, SCREEN_WIDTH, SCREEN_HEIGHT)
        self.input_handler = InputHandler()
        self.dialogue_system = DialogueSystem(self.screen, SCREEN_WIDTH, SCREEN_HEIGHT)
        self.story_engine = StoryEngine()
        self.cutscene_manager = CutsceneManager(self.screen, SCREEN_WIDTH, SCREEN_HEIGHT,
                                                self.dialogue_system)

        # Game objects
        self.player = Player(100, 400)
        self.companion = RobotCompanion(160, 400)

        # Level manager
        self.level_manager = LevelManager(
            self.screen, SCREEN_WIDTH, SCREEN_HEIGHT,
            self.player, self.companion,
            self.dialogue_system, self.cutscene_manager,
            self.story_engine
        )

        # Show intro
        self.intro_timer = 0
        self.intro_lines = [
            "Year 2087.",
            "The machines rose. Humanity fell.",
            "Cities became graveyards of rust and bone.",
            "But in the rubble... one child survived.",
            "And one robot chose a different path.",
            "",
            "This is their story.",
        ]
        self.intro_index = 0
        self.intro_alpha = 0
        self.intro_fade_in = True
        self.intro_delay = 0

    def handle_intro(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                self.intro_index += 1
                self.intro_alpha = 0
                self.intro_fade_in = True
                if self.intro_index >= len(self.intro_lines):
                    self.state = "PLAYING"
                    self.level_manager.start_level(0)

        # Auto advance
        self.intro_delay += 1
        if self.intro_delay > 180:
            self.intro_delay = 0
            self.intro_alpha = 0
            self.intro_fade_in = True
            self.intro_index += 1
            if self.intro_index >= len(self.intro_lines):
                self.state = "PLAYING"
                self.level_manager.start_level(0)

        # Fade
        if self.intro_fade_in:
            self.intro_alpha = min(255, self.intro_alpha + 3)
            if self.intro_alpha >= 255:
                self.intro_fade_in = False
        else:
            if self.intro_delay > 120:
                self.intro_alpha = max(0, self.intro_alpha - 3)

        self.screen.fill((0, 0, 0))
        if self.intro_index < len(self.intro_lines):
            font = pygame.font.SysFont("courier", 28, bold=True)
            line = self.intro_lines[self.intro_index]
            surf = font.render(line, True, (200, 150, 100))
            surf.set_alpha(self.intro_alpha)
            x = SCREEN_WIDTH // 2 - surf.get_width() // 2
            y = SCREEN_HEIGHT // 2 - surf.get_height() // 2
            self.screen.blit(surf, (x, y))

        hint_font = pygame.font.SysFont("courier", 14)
        hint = hint_font.render("Press any key to continue", True, (80, 80, 80))
        self.screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, SCREEN_HEIGHT - 40))

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            events = pygame.event.get()

            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    if self.state == "PLAYING":
                        self.running = False

            if self.state == "INTRO":
                self.handle_intro(events)
            elif self.state == "PLAYING":
                keys = self.input_handler.get_keys()
                result = self.level_manager.update(dt, keys, events)
                if result == "WIN":
                    self.state = "WIN"
                elif result == "GAMEOVER":
                    self.state = "GAMEOVER"
                self.level_manager.draw()
            elif self.state == "WIN":
                self.draw_win_screen(events)
            elif self.state == "GAMEOVER":
                self.draw_gameover_screen(events)

            pygame.display.flip()

        pygame.quit()
        sys.exit()

    def draw_win_screen(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                self.state = "INTRO"
                self.__init__()
                return

        self.screen.fill((0, 5, 20))
        lines = [
            ("STEEL HEARTS", 60, (150, 200, 255)),
            ("You found the survivors.", 36, (200, 200, 200)),
            ("Humanity endures.", 32, (150, 255, 150)),
            ("", 20, (255,255,255)),
            ("But the cow... watches from orbit.", 24, (255, 200, 100)),
            ("", 20, (255,255,255)),
            ("THE END", 48, (255, 100, 100)),
            ("Press any key to restart", 18, (100, 100, 100)),
        ]
        y = 80
        for text, size, color in lines:
            font = pygame.font.SysFont("courier", size, bold=True)
            surf = font.render(text, True, color)
            self.screen.blit(surf, (SCREEN_WIDTH//2 - surf.get_width()//2, y))
            y += size + 20

    def draw_gameover_screen(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                self.state = "INTRO"
                self.__init__()
                return

        self.screen.fill((10, 0, 0))
        lines = [
            ("SYSTEM FAILURE", 60, (255, 50, 50)),
            ("The child did not survive.", 32, (200, 100, 100)),
            ("", 20, (255,255,255)),
            ("Press any key to try again", 24, (150, 150, 150)),
        ]
        y = 150
        for text, size, color in lines:
            font = pygame.font.SysFont("courier", size, bold=True)
            surf = font.render(text, True, color)
            self.screen.blit(surf, (SCREEN_WIDTH//2 - surf.get_width()//2, y))
            y += size + 30


if __name__ == "__main__":
    game = Game()
    game.run()
