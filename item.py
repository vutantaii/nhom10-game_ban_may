import pygame
import os

class HealthItem(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        # Load ảnh mang.png từ images
        img_path = os.path.join(os.path.dirname(__file__), "images", "mang.png")
        if os.path.exists(img_path):
            self.image = pygame.image.load(img_path).convert_alpha()
            # Scale lên 50x50 (to hơn)
            w, h = self.image.get_size()
            scale = min(50 / w, 50 / h)
            new_w, new_h = max(1, int(w * scale)), max(1, int(h * scale))
            self.image = pygame.transform.smoothscale(self.image, (new_w, new_h))
        else:
            # Fallback: vẽ hình chữ thập đỏ to hơn
            self.image = pygame.Surface((50, 50), pygame.SRCALPHA)
            pygame.draw.rect(self.image, (255, 0, 0), (20, 8, 10, 34))
            pygame.draw.rect(self.image, (255, 0, 0), (8, 20, 34, 10))
            pygame.draw.rect(self.image, (255, 255, 255), (20, 8, 10, 34), 2)
            pygame.draw.rect(self.image, (255, 255, 255), (8, 20, 34, 10), 2)
        
        self.rect = self.image.get_rect(center=(x, y))
        self.vy = 2  # tốc độ rơi xuống
        self.active = True

    def update(self):
        self.rect.y += self.vy
        from cauhinh import SCREEN_HEIGHT
        if self.rect.top > SCREEN_HEIGHT:
            self.active = False

    def draw(self, screen):
        screen.blit(self.image, self.rect.topleft)

class PowerUpItem(pygame.sprite.Sprite):
    """Hộp đạn tăng tia bắn cho hero"""
    def __init__(self, x, y, from_boss=False):
        super().__init__()
        # Load ảnh itemdan.png
        img_path = os.path.join(os.path.dirname(__file__), "images", "itemdan.png")
        if os.path.exists(img_path):
            self.image = pygame.image.load(img_path).convert_alpha()
            # Scale về 60x60
            w, h = self.image.get_size()
            scale = min(60 / w, 60 / h)
            self.image = pygame.transform.smoothscale(self.image, (max(1, int(w * scale)), max(1, int(h * scale))))
        else:
            # Fallback: hộp vàng có chữ P
            self.image = pygame.Surface((60, 60), pygame.SRCALPHA)
            pygame.draw.rect(self.image, (255, 200, 0), (5, 5, 50, 50))
            pygame.draw.rect(self.image, (200, 150, 0), (5, 5, 50, 50), 3)
            font = pygame.font.Font(None, 48)
            txt = font.render("P", True, (255, 255, 255))
            self.image.blit(txt, txt.get_rect(center=(30, 30)))
        
        self.rect = self.image.get_rect(center=(x, y))
        self.vy = 2
        self.active = True
        # NEW: đánh dấu nguồn item (từ boss hay rơi từ enemy thường)
        self.from_boss = bool(from_boss)

    def update(self):
        self.rect.y += self.vy
        from cauhinh import SCREEN_HEIGHT
        if self.rect.top > SCREEN_HEIGHT:
            self.active = False

    def draw(self, screen):
        screen.blit(self.image, self.rect.topleft)

class ShieldItem(pygame.sprite.Sprite):
    """Khiên bảo vệ - hero nhặt được khiên sẽ chống 1 lần trúng đạn"""
    def __init__(self, x, y):
        super().__init__()
        # Load ảnh item_khien.png (item rơi ra)
        img_path = os.path.join(os.path.dirname(__file__), "images", "item_khien.png")
        if os.path.exists(img_path):
            self.image = pygame.image.load(img_path).convert_alpha()
            # Scale về 55x55
            w, h = self.image.get_size()
            scale = min(55 / w, 55 / h)
            self.image = pygame.transform.smoothscale(self.image, (max(1, int(w * scale)), max(1, int(h * scale))))
        else:
            # Fallback: hình lục giác xanh có chữ S
            self.image = pygame.Surface((55, 55), pygame.SRCALPHA)
            pygame.draw.circle(self.image, (0, 150, 255), (27, 27), 25)
            pygame.draw.circle(self.image, (0, 100, 200), (27, 27), 25, 3)
            font = pygame.font.Font(None, 42)
            txt = font.render("S", True, (255, 255, 255))
            self.image.blit(txt, txt.get_rect(center=(27, 27)))
        
        self.rect = self.image.get_rect(center=(x, y))
        self.vy = 2
        self.active = True

    def update(self):
        self.rect.y += self.vy
        from cauhinh import SCREEN_HEIGHT
        if self.rect.top > SCREEN_HEIGHT:
            self.active = False

    def draw(self, screen):
        screen.blit(self.image, self.rect.topleft)
