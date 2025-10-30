import pygame
import os
from dan import HeroBullet

class Hero(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        # Load ảnh hero trực tiếp từ thư mục images
        img_path = os.path.join(os.path.dirname(__file__), "images", "hero.png")
        if os.path.exists(img_path):
            img = pygame.image.load(img_path).convert_alpha()
        else:
            img = pygame.Surface((50, 50), pygame.SRCALPHA)
        HERO_SCALE = 0.12
        w, h = img.get_width(), img.get_height()
        if 0 < HERO_SCALE < 1.0:
            img = pygame.transform.smoothscale(img, (max(1, int(w * HERO_SCALE)), max(1, int(h * HERO_SCALE))))
        self.image = img
        self.rect = self.image.get_rect(center=(x, y))
        self.bullets = pygame.sprite.Group()
        self.fire_cooldown = 750  # 0.75 giây giữa mỗi viên đạn
        self._last_fire = 0
        pygame.mouse.set_visible(False)
        # Load âm thanh gun nếu có
        snd_path = os.path.join(os.path.dirname(__file__), "sounds", "gun.wav")
        self.gun_sound = pygame.mixer.Sound(snd_path) if os.path.exists(snd_path) else None
        
        # NEW: hệ thống mạng
        self.max_lives = 3
        self.lives = 3
        self.invincible = False
        self.invincible_time = 0
        self.invincible_duration = 2000  # 2 giây bất tử sau khi mất mạng
        # NEW: power level (số tia đạn)
        self.power_level = 1  # 1 = bắn 1 tia, 2 = 2 tia, ...

        # NEW: shield state + timer
        self.has_shield = False
        self.shield_img = None
        self._shield_start = 0
        self._shield_duration = 5000  # 5000 ms = 5 seconds
        shield_path = os.path.join(os.path.dirname(__file__), "images", "khien.png")
        if os.path.exists(shield_path):
            img = pygame.image.load(shield_path).convert_alpha()
            # Scale khiên vừa khít với hero
            w, h = img.get_size()
            hero_w, hero_h = self.image.get_size()
            scale = max(hero_w / w, hero_h / h) * 1.3  # to hơn hero 30%
            self.shield_img = pygame.transform.smoothscale(img, (max(1, int(w * scale)), max(1, int(h * scale))))

    def update(self, dt):
        """Cập nhật vị trí hero & tự động bắn"""
        # di chuyển bám theo vị trí chuột
        mouse_x, mouse_y = pygame.mouse.get_pos()
        self.rect.centerx = mouse_x
        self.rect.centery = mouse_y
        from cauhinh import SCREEN_WIDTH, SCREEN_HEIGHT
        self.rect.clamp_ip(pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        now = pygame.time.get_ticks()
        # HERO TỰ ĐỘNG BẮN (không cần nhấn phím/chuột)
        # RESTORED: bắn nhiều viên theo power_level mỗi lần cooldown
        if now - self._last_fire >= self.fire_cooldown:
            self._last_fire = now
            # Nếu power_level = N, bắn N viên theo spread
            n = max(1, getattr(self, "power_level", 1))
            # center bullet plus symmetrical offsets
            if n == 1:
                self.bullets.add(HeroBullet(self.rect.centerx, self.rect.top))
            else:
                spread = 14  # pixel horizontal spacing
                # nếu số chẵn, lệch 0.5 spacing
                for i in range(n):
                    offset = (i - (n - 1) / 2) * spread
                    self.bullets.add(HeroBullet(int(self.rect.centerx + offset), self.rect.top))
            # âm thanh bắn (chỉ khi bật âm)
            if getattr(self, "gun_sound", None) and getattr(pygame, "SOUND_ON", True):
                try:
                    self.gun_sound.play()
                except Exception:
                    pass
        self.bullets.update()
        if self.invincible and now - self.invincible_time > self.invincible_duration:
            self.invincible = False
        # NEW: shield expiry check
        if self.has_shield and self._shield_start:
            elapsed = now - self._shield_start
            if elapsed >= self._shield_duration:
                # shield expired
                self.has_shield = False
                self._shield_start = 0
                # play shield break sound if exists
                snd = os.path.join(os.path.dirname(__file__), "sounds", "shield_break.wav")
                if os.path.exists(snd):
                    try:
                        pygame.mixer.Sound(snd).play()
                    except Exception:
                        pass

    def draw(self, screen):
        # Vẽ khiên (có hiệu ứng chớp chớp khi sắp hết)
        if self.has_shield and self.shield_img:
            now = pygame.time.get_ticks()
            if self._shield_start:
                remaining = self._shield_duration - (now - self._shield_start)
            else:
                remaining = self._shield_duration
            # Blink when remaining < 1000ms
            draw_shield = True
            if remaining <= 1000:
                # blink frequency ~ 6 times per second
                interval = 150
                draw_shield = ((remaining // interval) % 2) == 0
            if draw_shield:
                shield_rect = self.shield_img.get_rect(center=self.rect.center)
                screen.blit(self.shield_img, shield_rect.topleft)

        # Nhấp nháy khi bất tử
        if not self.invincible or (pygame.time.get_ticks() // 100) % 2 == 0:
            screen.blit(self.image, self.rect.topleft)
        
        for b in self.bullets.sprites():
            b.draw(screen)

    def take_damage(self):
        """Hero bị trúng đạn"""
        # NEW: nếu có khiên, mất khiên thay vì mất mạng
        if self.has_shield:
            self.has_shield = False
            self._shield_start = 0
            # Phát âm thanh khiên vỡ nếu có và âm thanh bật
            snd_path = os.path.join(os.path.dirname(__file__), "sounds", "shield_break.wav")
            if getattr(pygame, "SOUND_ON", True) and os.path.exists(snd_path):
                try:
                    pygame.mixer.Sound(snd_path).play()
                except Exception:
                    pass
            return False  # không chết
        
        if self.invincible:
            return False
        self.lives -= 1
        if self.lives > 0:
            self.invincible = True
            self.invincible_time = pygame.time.get_ticks()
            return False
        else:
            snd_path = os.path.join(os.path.dirname(__file__), "sounds", "explode.wav")
            if getattr(pygame, "SOUND_ON", True) and os.path.exists(snd_path):
                try:
                    pygame.mixer.Sound(snd_path).play()
                except Exception:
                    pass
            return True

    def heal(self):
        """Nhặt được vật phẩm máu"""
        if self.lives < self.max_lives:
            self.lives += 1
            return True
        return False

    def power_up(self):
        """Tăng 1 tia đạn (tối đa 5)"""
        if self.power_level < 5:
            self.power_level += 1
            return True
        return False

    def add_shield(self):
        """Nhặt item khiên"""
        if not self.has_shield:
            self.has_shield = True
            self._shield_start = pygame.time.get_ticks()
            return True
        return False