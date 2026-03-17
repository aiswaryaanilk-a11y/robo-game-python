"""
Input Handler - keyboard and mouse input management
"""
import pygame


class InputHandler:
    def __init__(self):
        self.keys_pressed = {}
        self.keys_just_pressed = {}
        self.mouse_pos = (0, 0)
        self.mouse_clicked = [False, False, False]

    def get_keys(self):
        return pygame.key.get_pressed()

    def update(self, events):
        self.keys_just_pressed = {}
        self.mouse_clicked = [False, False, False]
        self.mouse_pos = pygame.mouse.get_pos()

        for event in events:
            if event.type == pygame.KEYDOWN:
                self.keys_just_pressed[event.key] = True
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button <= 3:
                    self.mouse_clicked[event.button - 1] = True

    def just_pressed(self, key):
        return self.keys_just_pressed.get(key, False)

    def mouse_left_click(self):
        return self.mouse_clicked[0]

    def get_mouse_pos(self):
        return self.mouse_pos
