import pygame
import os

class BulletBase(pygame.sprite.Sprite):
    def __init__(self, x, y, vx, vy, image_key):
        super().__init__()
        # Thử load ảnh theo tên cụ thể trước
        img_path = os.path.join(os.path.dirname(__file__), "images", f"{image_key}.png")
        if os.path.exists(img_path):
            self.image = pygame.image.load(img_path).convert_alpha()
        else:
            # Fallback: dùng ảnh bullet.png chung nếu không có ảnh riêng
            img_path = os.path.join(os.path.dirname(__file__), "images", "bullet.png")
            if os.path.exists(img_path):
                self.image = pygame.image.load(img_path).convert_alpha()
            else:
                # Tạo surface mặc định nếu không có ảnh nào
                self.image = pygame.Surface((6, 12), pygame.SRCALPHA)
                pygame.draw.rect(self.image, (255, 255, 0), (0, 0, 6, 12))
        self.rect = self.image.get_rect(center=(x, y))
        self.vx, self.vy = vx, vy
        self.active = True

    def update(self):
        self.rect.x += self.vx
        self.rect.y += self.vy
        from cauhinh import SCREEN_WIDTH, SCREEN_HEIGHT
        if (self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT or
            self.rect.right < 0 or self.rect.left > SCREEN_WIDTH):
            self.active = False

    def draw(self, screen):
        screen.blit(self.image, self.rect.topleft)

class EnemyBullet(BulletBase):
    def __init__(self, x, y, speed=6):
        super().__init__(x, y, 0, speed, "enemy_bullet")

class HeroBullet(BulletBase):
    def __init__(self, x, y, speed=10):
        super().__init__(x, y, 0, -speed, "hero_bullet")