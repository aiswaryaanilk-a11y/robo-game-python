"""
Dialogue System - speech bubbles, conversation boxes, narrator
"""
import pygame


class DialogueSystem:
    def __init__(self, screen, width, height):
        self.screen = screen
        self.width = width
        self.height = height
        self.active = False
        self.lines = []
        self.current_line = 0
        self.speaker = ""
        self.on_complete = None

        # Text display
        self.displayed_text = ""
        self.full_text = ""
        self.text_timer = 0
        self.text_speed = 0.03  # seconds per character
        self.char_index = 0
        self.done_typing = False

        # Fonts
        self.font_name = pygame.font.SysFont("courier", 18, bold=True)
        self.font_text = pygame.font.SysFont("courier", 17)
        self.font_hint = pygame.font.SysFont("courier", 13)

        # Colors
        self.BG = (8, 12, 28, 220)
        self.BORDER = (0, 180, 200)
        self.TEXT_COLOR = (220, 240, 255)
        self.NAME_COLOR = (0, 255, 200)
        self.HINT_COLOR = (80, 100, 140)

        # Narration mode
        self.narration_active = False
        self.narration_text = ""
        self.narration_timer = 0
        self.narration_duration = 4.0
        self.narration_alpha = 0

    def show_dialogue(self, lines, speaker="", on_complete=None):
        """Show a sequence of dialogue lines."""
        self.lines = lines if isinstance(lines, list) else [lines]
        self.speaker = speaker
        self.current_line = 0
        self.active = True
        self.on_complete = on_complete
        self._start_line()

    def show_narration(self, text, duration=4.0):
        """Show narrative text overlay."""
        self.narration_text = text
        self.narration_active = True
        self.narration_timer = duration
        self.narration_duration = duration
        self.narration_alpha = 0

    def _start_line(self):
        if self.current_line < len(self.lines):
            self.full_text = self.lines[self.current_line]
            self.displayed_text = ""
            self.char_index = 0
            self.done_typing = False
            self.text_timer = 0

    def update(self, dt, events):
        # Narration update
        if self.narration_active:
            self.narration_timer -= dt
            if self.narration_timer > self.narration_duration - 0.5:
                self.narration_alpha = min(255, self.narration_alpha + 10)
            elif self.narration_timer < 0.5:
                self.narration_alpha = max(0, self.narration_alpha - 8)
            else:
                self.narration_alpha = 255
            if self.narration_timer <= 0:
                self.narration_active = False

        if not self.active:
            return

        # Typing effect
        if not self.done_typing:
            self.text_timer += dt
            while self.text_timer >= self.text_speed and self.char_index < len(self.full_text):
                self.text_timer -= self.text_speed
                self.char_index += 1
                self.displayed_text = self.full_text[:self.char_index]
            if self.char_index >= len(self.full_text):
                self.done_typing = True

        # Input handling
        for event in events:
            if event.type == pygame.KEYDOWN and event.key in (
                    pygame.K_SPACE, pygame.K_RETURN, pygame.K_z, pygame.K_j):
                if not self.done_typing:
                    # Skip typing, show full text
                    self.displayed_text = self.full_text
                    self.done_typing = True
                else:
                    # Advance to next line
                    self.current_line += 1
                    if self.current_line >= len(self.lines):
                        self.active = False
                        if self.on_complete:
                            cb = self.on_complete
                            self.on_complete = None
                            cb()
                    else:
                        self._start_line()

    def draw(self):
        # Draw narration
        if self.narration_active and self.narration_text:
            surf = pygame.Surface((self.width, 60), pygame.SRCALPHA)
            surf.fill((0, 0, 0, 160))
            surf.set_alpha(self.narration_alpha)
            self.screen.blit(surf, (0, 10))
            font = pygame.font.SysFont("courier", 20, bold=True)
            text = font.render(self.narration_text, True, (200, 220, 255))
            text.set_alpha(self.narration_alpha)
            self.screen.blit(text, (self.width // 2 - text.get_width() // 2, 25))

        if not self.active:
            return

        # Dialogue box
        box_h = 130
        box_y = self.height - box_h - 10
        box_w = self.width - 40
        box_x = 20

        # Background
        bg = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        bg.fill(self.BG)
        self.screen.blit(bg, (box_x, box_y))
        pygame.draw.rect(self.screen, self.BORDER, (box_x, box_y, box_w, box_h), 2, border_radius=8)

        # Speaker name
        if self.speaker:
            name_surf = self.font_name.render(f"[ {self.speaker} ]", True, self.NAME_COLOR)
            pygame.draw.rect(self.screen, (0, 40, 55),
                             (box_x + 10, box_y - 22, name_surf.get_width() + 16, 24), border_radius=4)
            pygame.draw.rect(self.screen, self.BORDER,
                             (box_x + 10, box_y - 22, name_surf.get_width() + 16, 24), 1, border_radius=4)
            self.screen.blit(name_surf, (box_x + 18, box_y - 20))

        # Dialogue text - wrapped
        self._draw_wrapped_text(self.displayed_text, box_x + 20, box_y + 15,
                                box_w - 40, self.TEXT_COLOR)

        # Continue prompt
        if self.done_typing:
            t = pygame.time.get_ticks()
            prompt = "▶ SPACE/ENTER to continue" if self.current_line < len(self.lines) - 1 else "▶ SPACE/ENTER to close"
            if (t // 500) % 2 == 0:
                hint = self.font_hint.render(prompt, True, self.HINT_COLOR)
                self.screen.blit(hint, (box_x + box_w - hint.get_width() - 15, box_y + box_h - 20))

        # Line counter
        if len(self.lines) > 1:
            counter = self.font_hint.render(
                f"{self.current_line + 1}/{len(self.lines)}", True, (80, 100, 140))
            self.screen.blit(counter, (box_x + 10, box_y + box_h - 18))

    def _draw_wrapped_text(self, text, x, y, max_width, color):
        words = text.split()
        line = ""
        line_y = y
        for word in words:
            test = line + (" " if line else "") + word
            if self.font_text.size(test)[0] <= max_width:
                line = test
            else:
                if line:
                    surf = self.font_text.render(line, True, color)
                    self.screen.blit(surf, (x, line_y))
                    line_y += 22
                line = word
        if line:
            surf = self.font_text.render(line, True, color)
            self.screen.blit(surf, (x, line_y))

    def is_busy(self):
        return self.active
