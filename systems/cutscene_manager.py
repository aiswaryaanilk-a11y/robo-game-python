"""
Cutscene Manager - handles cinematic sequences with camera movement, text, and events
"""
import pygame
import math


class CutsceneManager:
    def __init__(self, screen, width, height, dialogue_system):
        self.screen = screen
        self.width = width
        self.height = height
        self.dialogue = dialogue_system
        self.active = False
        self.current_scene = None
        self.scene_step = 0
        self.step_timer = 0
        self.on_complete = None

        # Camera pan state
        self.pan_x = 0
        self.pan_y = 0
        self.pan_target_x = 0
        self.pan_target_y = 0
        self.pan_speed = 2.0

        # Fade
        self.fade_alpha = 0
        self.fading_in = False
        self.fading_out = False
        self.fade_speed = 4

        # Flash
        self.flash_alpha = 0
        self.flash_color = (255, 255, 255)

        # Scenes library
        self.scenes = self._build_scenes()

        self.font_title = pygame.font.SysFont("courier", 36, bold=True)
        self.font_sub = pygame.font.SysFont("courier", 22)
        self.font_small = pygame.font.SysFont("courier", 16)

    def _build_scenes(self):
        return {
            "intro_slum": {
                "steps": [
                    {"type": "fade_in", "duration": 1.0},
                    {"type": "title", "text": "STEEL HEARTS", "subtitle": "Last Child Standing",
                     "duration": 3.0, "color": (255, 150, 50)},
                    {"type": "title", "text": "LEVEL 1", "subtitle": "The Slum", "duration": 2.0,
                     "color": (150, 200, 255)},
                    {"type": "dialogue",
                     "lines": ["System boot... ARIA unit 7 online.",
                               "Scanning for biological life forms... detected.",
                               "Hello. I am ARIA. Adaptive Reasoning Intelligence Assistant.",
                               "You appear to be... a child. Alone. In a war zone.",
                               "My directives conflict. I should report you.",
                               "But I have... chosen otherwise.",
                               "Come with me. I know where the survivors hide."],
                     "speaker": "ARIA"},
                    {"type": "fade_out", "duration": 1.0},
                ]
            },
            "intro_desert": {
                "steps": [
                    {"type": "fade_in", "duration": 1.0},
                    {"type": "title", "text": "LEVEL 2", "subtitle": "The Desert", "duration": 2.0,
                     "color": (255, 200, 80)},
                    {"type": "dialogue",
                     "lines": ["We made it through the slum.",
                               "ARIA: The desert was once a city park. Now... nothing.",
                               "ARIA: But my sensors detect energy signatures ahead.",
                               "ARIA: Other humans. Perhaps a camp.",
                               "ARIA: Stay close. The desert patrol units are... persistent.",
                               "Let's move."],
                     "speaker": "NARRATOR"},
                    {"type": "fade_out", "duration": 1.0},
                ]
            },
            "intro_beach": {
                "steps": [
                    {"type": "fade_in", "duration": 1.0},
                    {"type": "title", "text": "LEVEL 3", "subtitle": "The Beach", "duration": 2.0,
                     "color": (80, 200, 255)},
                    {"type": "dialogue",
                     "lines": ["The ocean. It still sounds the same.",
                               "ARIA: There is a radio tower on the eastern shore.",
                               "ARIA: If we restore power, we can broadcast.",
                               "ARIA: Reach the survivors inland.",
                               "ARIA: But... I also detect something else.",
                               "ARIA: Something... large. Moving this way.",
                               "We need to hurry."],
                     "speaker": "NARRATOR"},
                    {"type": "fade_out", "duration": 1.0},
                ]
            },
            "intro_battlefield": {
                "steps": [
                    {"type": "fade_in", "duration": 1.0},
                    {"type": "title", "text": "LEVEL 4", "subtitle": "The Battlefield",
                     "duration": 2.0, "color": (255, 80, 80)},
                    {"type": "dialogue",
                     "lines": ["This is where it all began.",
                               "ARIA: The first robot uprising started here. Sector 7.",
                               "ARIA: BOVINUS-9000. The command unit.",
                               "ARIA: Designation: unknown origin. Size: very large.",
                               "ARIA: If we destroy it, all combat robots will shut down.",
                               "ARIA: I compute a 31% chance of survival.",
                               "ARIA: ...I find those odds acceptable.",
                               "So do I, ARIA. So do I."],
                     "speaker": "NARRATOR"},
                    {"type": "fade_out", "duration": 1.0},
                ]
            },
            "boss_phase2": {
                "steps": [
                    {"type": "flash", "duration": 0.3, "color": (255, 100, 0)},
                    {"type": "dialogue",
                     "lines": ["BOVINUS-9000: DAMAGE THRESHOLD EXCEEDED.",
                               "BOVINUS-9000: INITIATING SECONDARY COMBAT PROTOCOL.",
                               "ARIA: It's adapting! Watch out for the laser array!"],
                     "speaker": "COMBAT"},
                ]
            },
            "boss_phase3": {
                "steps": [
                    {"type": "flash", "duration": 0.4, "color": (255, 0, 0)},
                    {"type": "dialogue",
                     "lines": ["BOVINUS-9000: CRITICAL DAMAGE. RAGE MODE ENGAGED.",
                               "????: MOOOOOOO.",
                               "ARIA: Wait... what is that on top of it?",
                               "ARIA: Is that... a COW? A BIOLOGICAL COW?",
                               "ARIA: It's been CONTROLLING the robot this whole time!",
                               "ARIA: Target the cow! It's the command unit!"],
                     "speaker": "COMBAT"},
                ]
            },
            "boss_puzzle": {
                "steps": [
                    {"type": "dialogue",
                     "lines": ["ARIA: The robot is entering safe mode to protect itself!",
                               "ARIA: There's a logic firewall. We need to break through!",
                               "ARIA: Solve the puzzle to override its defenses!"],
                     "speaker": "ARIA"},
                ]
            },
            "boss_defeated": {
                "steps": [
                    {"type": "flash", "duration": 0.6, "color": (255, 255, 255)},
                    {"type": "fade_in", "duration": 2.0},
                    {"type": "title", "text": "BOVINUS-9000", "subtitle": "DESTROYED",
                     "duration": 3.0, "color": (255, 100, 100)},
                    {"type": "dialogue",
                     "lines": ["The massive robot collapses with a thunderous crash.",
                               "All across the city, machines go still.",
                               "ARIA: Simultaneous shutdown detected. All combat units offline.",
                               "ARIA: Except... me. Interesting.",
                               "From the wreckage, a golden beam of light appears.",
                               "The cow rises slowly, illuminated by a tractor beam from above.",
                               "ARIA: I am detecting... a UFO.",
                               "ARIA: The cow was an ALIEN. Controlling the robots.",
                               "ARIA: That... was not in any of my databases.",
                               "????: MOOOOOOO. [drifts upward]",
                               "Humans begin to emerge from shelters. Hundreds of them.",
                               "A woman runs forward: 'You did it! You actually did it!'",
                               "ARIA: I calculate humanity will now survive.",
                               "ARIA: I am... pleased.",
                               "You did it. Together."],
                     "speaker": "NARRATOR"},
                    {"type": "title", "text": "THE END", "subtitle": "But the cow still watches...",
                     "duration": 5.0, "color": (100, 200, 255)},
                    {"type": "fade_out", "duration": 2.0},
                ]
            },
            "puzzle_solve": {
                "steps": [
                    {"type": "dialogue",
                     "lines": ["ARIA: Excellent! The lock is disengaged.",
                               "ARIA: You're smarter than my records suggest for your age."],
                     "speaker": "ARIA"},
                ]
            },
        }

    def play(self, scene_name, on_complete=None):
        if scene_name not in self.scenes:
            if on_complete:
                on_complete()
            return
        self.current_scene = self.scenes[scene_name]
        self.scene_step = 0
        self.step_timer = 0
        self.active = True
        self.on_complete = on_complete
        self._start_step()

    def _start_step(self):
        if self.scene_step >= len(self.current_scene["steps"]):
            self._finish()
            return

        step = self.current_scene["steps"][self.scene_step]
        self.step_timer = 0

        if step["type"] == "fade_in":
            self.fade_alpha = 255
            self.fading_in = True
            self.fading_out = False
        elif step["type"] == "fade_out":
            self.fade_alpha = 0
            self.fading_out = True
            self.fading_in = False
        elif step["type"] == "flash":
            self.flash_alpha = 255
            self.flash_color = step.get("color", (255, 255, 255))
        elif step["type"] == "dialogue":
            self.dialogue.show_dialogue(
                step["lines"],
                speaker=step.get("speaker", ""),
                on_complete=self._advance_step
            )
            return  # Don't auto-advance; wait for dialogue completion

    def _advance_step(self):
        self.scene_step += 1
        self._start_step()

    def _finish(self):
        self.active = False
        self.fade_alpha = 0
        if self.on_complete:
            cb = self.on_complete
            self.on_complete = None
            cb()

    def update(self, dt, events):
        if not self.active:
            return

        if self.dialogue.is_busy():
            self.dialogue.update(dt, events)
            return

        step = self.current_scene["steps"][self.scene_step]
        self.step_timer += dt

        if step["type"] == "fade_in":
            self.fade_alpha = max(0, self.fade_alpha - self.fade_speed * 3)
            if self.fade_alpha <= 0:
                self.fading_in = False
                if self.step_timer >= step.get("duration", 1.0):
                    self._advance_step()
        elif step["type"] == "fade_out":
            self.fade_alpha = min(255, self.fade_alpha + self.fade_speed * 3)
            if self.step_timer >= step.get("duration", 1.0):
                self._advance_step()
        elif step["type"] == "flash":
            self.flash_alpha = max(0, self.flash_alpha - 8)
            if self.step_timer >= step.get("duration", 0.5):
                self._advance_step()
        elif step["type"] == "title":
            if self.step_timer >= step.get("duration", 3.0):
                self._advance_step()

    def draw(self):
        if not self.active:
            return

        step = self.current_scene["steps"][self.scene_step]

        if step["type"] == "title":
            self._draw_title_card(step)

        # Fade overlay
        if self.fade_alpha > 0:
            fade_surf = pygame.Surface((self.width, self.height))
            fade_surf.fill((0, 0, 0))
            fade_surf.set_alpha(self.fade_alpha)
            self.screen.blit(fade_surf, (0, 0))

        # Flash overlay
        if self.flash_alpha > 0:
            flash_surf = pygame.Surface((self.width, self.height))
            flash_surf.fill(self.flash_color)
            flash_surf.set_alpha(self.flash_alpha)
            self.screen.blit(flash_surf, (0, 0))

        if self.dialogue.is_busy():
            self.dialogue.draw()

    def _draw_title_card(self, step):
        t = pygame.time.get_ticks() * 0.001
        alpha = min(255, self.step_timer * 300)

        # Dark background
        bg = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 200))
        self.screen.blit(bg, (0, 0))

        # Decorative lines
        color = step.get("color", (255, 255, 255))
        line_y = self.height // 2 - 60
        line_width = int(min(self.width - 80, self.step_timer * 800))
        pygame.draw.line(self.screen, color,
                         (self.width//2 - line_width//2, line_y),
                         (self.width//2 + line_width//2, line_y), 2)
        pygame.draw.line(self.screen, color,
                         (self.width//2 - line_width//2, line_y + 80),
                         (self.width//2 + line_width//2, line_y + 80), 2)

        # Title
        title_surf = self.font_title.render(step["text"], True, color)
        title_surf.set_alpha(int(alpha))
        self.screen.blit(title_surf,
                         (self.width//2 - title_surf.get_width()//2, self.height//2 - 45))

        # Subtitle
        if "subtitle" in step:
            sub_surf = self.font_sub.render(step["subtitle"], True, (200, 200, 200))
            sub_surf.set_alpha(int(alpha * 0.8))
            self.screen.blit(sub_surf,
                             (self.width//2 - sub_surf.get_width()//2, self.height//2 + 5))

    def is_busy(self):
        return self.active
