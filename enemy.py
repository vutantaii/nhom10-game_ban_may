import pygame
import random
import os
from dan import EnemyBullet

class Enemy(pygame.sprite.Sprite):
    # biến class để tăng độ khó sau mỗi vòng boss
    difficulty_level = 0
    # NEW: hệ số tốc độ rơi, tăng theo mỗi lần qua vòng boss
    speed_multiplier = 1.0
    speed_increase_per_level = 0.25  # tăng 25% mỗi level (tùy chỉnh)
    hp_per_level = [1, 2, 3, 4, 5]  # số viên đạn cần để diệt enemy sau mỗi boss

    @classmethod
    def increase_difficulty(cls):
        """Gọi sau khi tiêu diệt boss để tăng độ khó"""
        cls.difficulty_level += 1
        # tăng hệ số tốc độ rơi
        cls.speed_multiplier *= (1.0 + cls.speed_increase_per_level)

    @classmethod
    def reset_difficulty(cls):
        """Reset khi bắt đầu game mới"""
        cls.difficulty_level = 0
        cls.speed_multiplier = 1.0

    def __init__(self, screen_width, screen_height):
        super().__init__()
        # Load ảnh enemy từ images nếu có
        img_path = os.path.join(os.path.dirname(__file__), "images", "enemy.png")
        if os.path.exists(img_path):
            self.image = pygame.image.load(img_path).convert_alpha()
        else:
            # fallback: simple surface
            self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
            pygame.draw.rect(self.image, (200, 50, 50), (0, 0, 40, 40))

        self.rect = self.image.get_rect()
        self.screen_width = screen_width
        self.screen_height = screen_height

        # Ensure movement attributes exist before update() can be called
        self.random_move = False
        self.vx = 0

        # Tốc độ rơi ban đầu chậm, tăng dần sau boss
        base_vy = random.randint(1, 2)  # chậm hơn
        self.vy = max(1, int(base_vy * Enemy.speed_multiplier))

        self.rect.x = random.randint(0, max(0, self.screen_width - self.rect.width))
        self.rect.y = -self.rect.height

        # HP tăng sau mỗi boss
        level = min(Enemy.difficulty_level, 4)
        self.hp = Enemy.hp_per_level[level]

        # Di chuyển ngẫu nhiên sau boss 1
        self.random_move = Enemy.difficulty_level >= 1
        self.vx = random.choice([-2, -1, 0, 1, 2]) if self.random_move else 0

        # Cooldown bắn đạn: (CHANGED) base 2000ms, giảm 50ms theo difficulty_level
        base_cooldown = 2000   # 2.0s initial delay
        reduction_per_level = 50  # 50 ms (0.05s) reduction per boss/level
        self.fire_cooldown = max(300, base_cooldown - (Enemy.difficulty_level * reduction_per_level))
        self._last_fire = pygame.time.get_ticks() - random.randint(0, self.fire_cooldown)

    def update(self):
        # move down
        self.rect.y += self.vy
        # move horizontally if random_move enabled (attribute guaranteed to exist)
        if getattr(self, "random_move", False):
            self.rect.x += getattr(self, "vx", 0)
            # giữ trong màn hình
            if self.rect.left < 0:
                self.rect.left = 0
                self.vx = abs(self.vx)
            if self.rect.right > self.screen_width:
                self.rect.right = self.screen_width
                self.vx = -abs(self.vx)

    def draw(self, screen):
        screen.blit(self.image, self.rect.topleft)

    def should_fire(self):
        """Bắn từng viên theo cooldown thời gian"""
        now = pygame.time.get_ticks()
        if now - self._last_fire >= self.fire_cooldown:
            self._last_fire = now
            return True
        return False

    def fire(self):
        return EnemyBullet(self.rect.centerx, self.rect.bottom)