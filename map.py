import pygame
import os

class GameMap:
    def __init__(self, w, h, speed):
        self.w, self.h, self.speed = w, h, speed
        # Load ảnh background từ images/background.png
        img_path = os.path.join(os.path.dirname(__file__), "images", "background.png")
        if os.path.exists(img_path):
            self.bg = pygame.image.load(img_path).convert_alpha()
        else:
            self.bg = None
        self.offset = 0

    def update(self):
        if self.bg:
            self.offset = (self.offset + self.speed) % self.h

    def draw(self, screen):
        if not self.bg:
            return
        bg = self.bg
        if bg.get_width() != self.w or bg.get_height() != self.h:
            bg = pygame.transform.smoothscale(bg, (self.w, self.h))
        y1 = -self.offset
        y2 = y1 + self.h
        screen.blit(bg, (0, y1))
        screen.blit(bg, (0, y2))