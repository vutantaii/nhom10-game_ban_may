import pygame
import random
import os
import warnings

# Ngăn chặn cảnh báo không quan trọng (pkg_resources deprecation / DeprecationWarning)
warnings.filterwarnings("ignore", message="pkg_resources is deprecated", category=UserWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)


class BossBullet(pygame.sprite.Sprite):
    """Đạn của boss - dùng ảnh boss_fire{level}.png"""
    def __init__(self, x, y, speed=8, level=1):
        super().__init__()
        img_name = f"boss_fire{max(1, min(5, int(level)))}.png"
        img_path = os.path.join(os.path.dirname(__file__), "images", img_name)
        if os.path.exists(img_path):
            try:
                src = pygame.image.load(img_path).convert_alpha()
                TARGET_W, TARGET_H = 48, 48
                w, h = src.get_size()
                scale = min(TARGET_W / w, TARGET_H / h)
                self.image = pygame.transform.smoothscale(src, (max(1, int(w * scale)), max(1, int(h * scale))))
            except Exception:
                # fallback image on any error
                self.image = pygame.Surface((24, 48), pygame.SRCALPHA)
                pygame.draw.ellipse(self.image, (255, 50, 50), (0, 0, 24, 48))
        else:
            # fallback: đạn đỏ vừa phải
            self.image = pygame.Surface((24, 48), pygame.SRCALPHA)
            pygame.draw.ellipse(self.image, (255, 50, 50), (0, 0, 24, 48))

        # tạo rect rồi đặt midtop = vị trí ngay dưới boss (x, y)
        self.rect = self.image.get_rect()
        try:
            self.rect.midtop = (int(x), int(y))
        except Exception:
            self.rect.center = (int(x), int(y))

        self.vy = speed
        self.active = True

    def update(self):
        self.rect.y += self.vy
        from cauhinh import SCREEN_HEIGHT
        if self.rect.top > SCREEN_HEIGHT:
            self.active = False

    def draw(self, screen):
        screen.blit(self.image, self.rect.topleft)


class Explosion(pygame.sprite.Sprite):
    """Hiệu ứng nổ dùng ảnh boss_blowup.png (hiệu ứng mờ dần)."""
    def __init__(self, x, y, size=128, duration=700):
        super().__init__()
        img_path = os.path.join(os.path.dirname(__file__), "images", "boss_blowup.png")
        if os.path.exists(img_path):
            try:
                src = pygame.image.load(img_path).convert_alpha()
                w, h = src.get_size()
                scale = min(size / w, size / h) if w and h else 1.0
                self.base_image = pygame.transform.smoothscale(src, (max(1, int(w * scale)), max(1, int(h * scale))))
            except Exception:
                # fallback if image load fails
                surf = pygame.Surface((size, size), pygame.SRCALPHA)
                pygame.draw.circle(surf, (255, 180, 0), (size//2, size//2), size//2)
                self.base_image = surf
        else:
            # fallback: đơn giản một vòng sáng
            surf = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.circle(surf, (255, 180, 0), (size//2, size//2), size//2)
            self.base_image = surf

        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(center=(int(x), int(y)))
        self.start_time = pygame.time.get_ticks()
        self.duration = int(duration)
        self.active = True

    def update(self):
        now = pygame.time.get_ticks()
        elapsed = now - self.start_time
        if elapsed >= self.duration:
            self.active = False
            return
        # fade out alpha
        alpha = max(0, 255 - int(255 * (elapsed / self.duration)))
        try:
            self.image = self.base_image.copy()
            self.image.fill((255,255,255,alpha), special_flags=pygame.BLEND_RGBA_MULT)
        except Exception:
            # if blending not supported, ignore silently
            pass

    def draw(self, screen):
        screen.blit(self.image, self.rect.topleft)


class Boss(pygame.sprite.Sprite):
    def __init__(self, level, screen_width, screen_height):
        super().__init__()
        # nhận level (1..5)
        self.level = max(1, min(5, int(level)))

        # Load ảnh boss theo level (boss1.png -> boss5.png)
        img_path = os.path.join(os.path.dirname(__file__), "images", f"boss{self.level}.png")
        if os.path.exists(img_path):
            img = pygame.image.load(img_path).convert_alpha()
            # thu nhỏ hợp lý (giữ tỉ lệ)
            w, h = img.get_size()
            BOSS_SCALE = 0.4
            new_w, new_h = max(1, int(w * BOSS_SCALE)), max(1, int(h * BOSS_SCALE))
            self.image = pygame.transform.smoothscale(img, (new_w, new_h))
        else:
            self.image = pygame.Surface((120, 80))

        # Đặt boss ở trên, căn giữa ngang màn hình
        self.rect = self.image.get_rect()
        self.screen_width = screen_width
        self.screen_height = screen_height
        # Boss xuất hiện ở trên, giữa màn hình
        self.rect.centerx = self.screen_width // 2
        self.rect.top = 10

        # NEW: HP map theo yêu cầu cụ thể
        hp_map = {1: 15, 2: 45, 3: 135, 4: 405, 5: 1205}
        self.max_hp = int(hp_map.get(self.level, 15))
        self.hp = self.max_hp

        # reward mặc định (không dùng lớn), main sẽ cộng +1
        self.reward = 1

        # di chuyển ngẫu nhiên
        self.vx = random.choice([-3, -2, 2, 3])
        self.vy = random.choice([0, 1])  # di chuyển xuống chậm hoặc đứng yên
        self.move_timer = pygame.time.get_ticks()
        self.move_interval = random.randint(1000, 2000)  # đổi hướng mỗi 1-2s

    def update(self):
        # Di chuyển
        self.rect.x += self.vx
        self.rect.y += self.vy

        # Giữ boss trong màn hình
        if self.rect.left < 0:
            self.rect.left = 0
            self.vx = abs(self.vx)
        if self.rect.right > self.screen_width:
            self.rect.right = self.screen_width
            self.vx = -abs(self.vx)
        if self.rect.top < 10:
            self.rect.top = 10
            self.vy = max(0, self.vy)
        if self.rect.bottom > self.screen_height // 3:
            self.rect.bottom = self.screen_height // 3
            self.vy = min(0, self.vy)

        # Đổi hướng ngẫu nhiên
        now = pygame.time.get_ticks()
        if now - self.move_timer > self.move_interval:
            self.move_timer = now
            self.move_interval = random.randint(1000, 2000)
            self.vx = random.choice([-3, -2, -1, 1, 2, 3])
            self.vy = random.choice([-1, 0, 1])

    def draw(self, screen):
        screen.blit(self.image, self.rect.topleft)
        # Vẽ thanh máu boss
        bar_w = self.rect.width
        bar_h = 8
        bar_x = self.rect.left
        bar_y = self.rect.top - 12
        # Nền đen
        pygame.draw.rect(screen, (50, 50, 50), (bar_x, bar_y, bar_w, bar_h))
        # Máu còn lại (màu đỏ)
        hp_ratio = max(0, self.hp / self.max_hp) if self.max_hp else 0
        pygame.draw.rect(screen, (255, 0, 0), (bar_x, bar_y, int(bar_w * hp_ratio), bar_h))
        # Viền trắng
        pygame.draw.rect(screen, (200, 200, 200), (bar_x, bar_y, bar_w, bar_h), 1)

    def should_fire(self):
        # Boss bắn nhanh hơn theo level
        base_rate = 0.02
        return random.random() < (base_rate + self.level * 0.01)

    def fire(self):
        # tạo đạn sao cho bắt đầu ngay phía dưới boss và dùng ảnh tương ứng theo cấp boss
        return BossBullet(self.rect.centerx, self.rect.bottom, speed=6 + getattr(self, "level", 1), level=getattr(self, "level", 1))

    def take_damage(self, amount=1):
        """Trừ HP boss, trả về True nếu boss chết."""
        try:
            self.hp -= int(amount)
        except Exception:
            # bảo vệ nếu hp không phải số
            try:
                self.hp = int(self.hp) - int(amount)
            except Exception:
                self.hp = 0
        if self.hp <= 0:
            self.hp = 0
            return True
        return False

    def explode(self):
        """Tạo hiệu ứng nổ tại vị trí boss, kích thước dựa trên kích thước boss."""
        size = max(self.rect.width, self.rect.height) * 2 if hasattr(self, "rect") else 128
        try:
            return Explosion(self.rect.centerx, self.rect.centery, int(size), duration=700)
        except Exception:
            return Explosion(self.rect.centerx if hasattr(self, "rect") else 0,
                             self.rect.centery if hasattr(self, "rect") else 0,
                             128, duration=700)