# Use module imports so main "calls back" each file and doesn't hard-code values.
import pygame
import sys
import random
import os
import cauhinh as cfg
import menu as menu_mod
import hero as hero_mod
import boss as boss_mod
import dan as dan_mod
import map as map_mod
import xephang as xephang_mod
import item as item_mod
import json

# safe import enemy module
try:
    import enemy as enemy_mod
    ENEMY_AVAILABLE = hasattr(enemy_mod, "Enemy")
except Exception:
    enemy_mod = None
    ENEMY_AVAILABLE = False

pygame.init()
screen = pygame.display.set_mode((cfg.SCREEN_WIDTH, cfg.SCREEN_HEIGHT))
pygame.display.set_caption("🚀 Game Bắn Máy Bay")
clock = pygame.time.Clock()

# Aliases for classes from modules (keeps the rest of main.py unchanged)
Menu = menu_mod.Menu
Hero = hero_mod.Hero
Boss = boss_mod.Boss
GameMap = map_mod.GameMap
Xephang = xephang_mod.Xephang
HealthItem = item_mod.HealthItem
PowerUpItem = item_mod.PowerUpItem
ShieldItem = item_mod.ShieldItem
HeroBullet = getattr(dan_mod, "HeroBullet", None)
EnemyClass = getattr(enemy_mod, "Enemy", None) if ENEMY_AVAILABLE else None

# Local aliases for configuration constants so existing code can use old names
SCREEN_WIDTH = cfg.SCREEN_WIDTH
SCREEN_HEIGHT = cfg.SCREEN_HEIGHT
FPS = getattr(cfg, "FPS", 60)
MAP_SPEED = getattr(cfg, "MAP_SPEED", 1)
VOLUME = getattr(cfg, "VOLUME", 0.5)
BLACK = getattr(cfg, "BLACK", (0,0,0))
WHITE = getattr(cfg, "WHITE", (255,255,255))
ENEMY_SCORE = getattr(cfg, "ENEMY_SCORE", 50)
BOSS_SCORE = getattr(cfg, "BOSS_SCORE", 50)

# If enemy module present, provide convenient name used later
Enemy = EnemyClass

# NEW: Load và phát nhạc nền game
music_path = os.path.join(os.path.dirname(__file__), "sounds", "game_music.wav")
if os.path.exists(music_path):
    pygame.mixer.music.load(music_path)
    pygame.mixer.music.set_volume(VOLUME)
    pygame.mixer.music.play(-1)  # -1 = lặp vô hạn

font = pygame.font.Font(None, 40)
game_state = "menu"
score = 0
boss = None
enemies = []
enemy_bullets = []
health_items = []
powerup_items = []
shield_items = []  # NEW: khiên
last_enemy_spawn = 0
enemy_spawn_delay = 1000
# NEW: danh sách hiệu ứng nổ của boss
boss_explosions = []

# NEW: ensure highscores.json exists and is valid (list). Backup malformed file.
hs_path = os.path.join(os.path.dirname(__file__), "highscores.json")
try:
    if not os.path.exists(hs_path):
        with open(hs_path, "w", encoding="utf-8") as f:
            json.dump([], f)
    else:
        # validate JSON structure
        with open(hs_path, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except Exception:
                data = None
        if not isinstance(data, list):
            # backup malformed file and create a fresh one
            try:
                bak = hs_path + ".bak"
                if os.path.exists(bak):
                    os.remove(bak)
                os.rename(hs_path, bak)
            except Exception:
                pass
            with open(hs_path, "w", encoding="utf-8") as f:
                json.dump([], f)
except Exception:
    # best-effort: ensure file exists
    try:
        with open(hs_path, "w", encoding="utf-8") as f:
            json.dump([], f)
    except Exception:
        pass

def play_sound(sound_path):
    """Play a sound file only if sounds are enabled (menu toggles pygame.SOUND_ON)."""
    if not getattr(pygame, "SOUND_ON", True):
        return
    if not sound_path or not os.path.exists(sound_path):
        return
    try:
        pygame.mixer.Sound(sound_path).play()
    except Exception:
        pass

def start_game():
    global game_state, score, boss, enemies, enemy_bullets, health_items, powerup_items, shield_items, last_enemy_spawn, hero
    game_state = "playing"
    score = 0
    boss = None
    enemies.clear()
    enemy_bullets.clear()
    health_items.clear()
    powerup_items.clear()
    shield_items.clear()  # NEW
    hero = Hero(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100)
    last_enemy_spawn = pygame.time.get_ticks()
    # safe reset difficulty
    if ENEMY_AVAILABLE and hasattr(Enemy, "reset_difficulty"):
        Enemy.reset_difficulty()
    pygame.mouse.set_visible(False)

menu = Menu(screen, start_game)
game_map = GameMap(SCREEN_WIDTH, SCREEN_HEIGHT, MAP_SPEED)
hero = Hero(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100)
xephang = Xephang(font)

running = True
while running:
    dt = clock.tick(FPS)

    if game_state == "menu":
        pygame.mouse.set_visible(True)
        # NEW: sync music with menu state (do not un-mute if user muted)
        if hasattr(menu, 'volume'):
            try:
                if menu.sound_on:
                    pygame.mixer.music.set_volume(menu.volume)
                    if pygame.mixer.get_init():
                        pygame.mixer.unpause()
                        pygame.mixer.music.unpause()
                else:
                    if pygame.mixer.get_init():
                        pygame.mixer.pause()
                        pygame.mixer.music.pause()
                        pygame.mixer.music.set_volume(0.0)
            except Exception:
                pass
        menu.run()
        if game_state == "playing":
            continue
        if not menu.is_running:
            running = False
            continue
        screen.fill(BLACK)
        menu.draw(screen)
        pygame.display.flip()
        continue

    elif game_state == "playing":
        screen.fill(BLACK)
        game_map.update()
        game_map.draw(screen)

        hero.update(dt)
        hero.draw(screen)

        now = pygame.time.get_ticks()
        # only spawn enemies when Enemy class is available AND no boss is present
        if ENEMY_AVAILABLE and boss is None:
            if now - last_enemy_spawn > enemy_spawn_delay:
                enemies.append(Enemy(SCREEN_WIDTH, SCREEN_HEIGHT))
                last_enemy_spawn = now

        for e in enemies[:]:
            e.update()
            e.draw(screen)
            if hasattr(e, "should_fire") and callable(e.should_fire) and e.should_fire():
                if hasattr(e, "fire") and callable(e.fire):
                    enemy_bullets.append(e.fire())
            if e.rect.top > SCREEN_HEIGHT:
                # enemy đã vượt đáy: remove và trừ 1 mạng cho hero
                enemies.remove(e)
                # dùng hero.take_damage() để tôn trọng khiên/bất tử; nếu trả True => chết
                try:
                    if hero.take_damage():
                        game_state = "gameover"
                        xephang.add_score(score)
                except Exception:
                    # nếu hero chưa khởi tạo hoặc lỗi, bỏ qua
                    pass

        for b in hero.bullets.sprites():
            b.update()
            b.draw(screen)

        for eb in enemy_bullets[:]:
            eb.update()
            eb.draw(screen)
            if not getattr(eb, "active", True):
                enemy_bullets.remove(eb)

        # NEW: Cập nhật vật phẩm máu
        for item in health_items[:]:
            item.update()
            item.draw(screen)
            if not item.active:
                health_items.remove(item)
            # Hero nhặt máu
            elif hero.rect.colliderect(item.rect):
                if hero.heal():
                    health_items.remove(item)
                    # Phát âm thanh nhặt item nếu có
                    snd_path = os.path.join(os.path.dirname(__file__), "sounds", "pickup.wav")
                    play_sound(snd_path)

        # NEW: Cập nhật hộp đạn
        for item in powerup_items[:]:
            item.update()
            item.draw(screen)
            if not item.active:
                powerup_items.remove(item)
            elif hero.rect.colliderect(item.rect):
                # If dropped by boss, give one immediate bullet regardless of power_up() result
                if getattr(item, "from_boss", False):
                    try:
                        hero.bullets.add(HeroBullet(hero.rect.centerx, hero.rect.top))
                    except Exception:
                        pass
                # Attempt to increase hero power (may fail if already max)
                try:
                    hero.power_up()
                except Exception:
                    pass
                # remove item and play pickup sound
                powerup_items.remove(item)
                snd_path = os.path.join(os.path.dirname(__file__), "sounds", "pickup.wav")
                play_sound(snd_path)

        # NEW: Cập nhật vật phẩm khiên
        for item in shield_items[:]:
            item.update()
            item.draw(screen)
            if not item.active:
                shield_items.remove(item)
            elif hero.rect.colliderect(item.rect):
                if hero.add_shield():
                    shield_items.remove(item)
                    import os
                    snd_path = os.path.join(os.path.dirname(__file__), "sounds", "pickup.wav")
                    play_sound(snd_path)

        # NEW: Va chạm hero <-> đạn enemy (dùng take_damage)
        for eb in enemy_bullets:
            if not hero.invincible and hero.rect.colliderect(eb.rect):
                enemy_bullets.remove(eb)
                if hero.take_damage():
                    # Hero hết mạng -> gameover
                    game_state = "gameover"
                    xephang.add_score(score)
                break

        # Va chạm hero <-> enemy (mất mạng)
        for e in enemies[:]:
            if hero.rect.colliderect(e.rect):
                if not hero.invincible:
                    if hero.take_damage():
                        game_state = "gameover"
                        xephang.add_score(score)
                    enemies.remove(e)
                    break

        # Va chạm hero <-> boss (mất mạng)
        if boss and hero.rect.colliderect(boss.rect):
            if not hero.invincible:
                if hero.take_damage():
                    game_state = "gameover"
                    xephang.add_score(score)
                # Boss không biến mất khi va chạm

        # Va chạm đạn hero <-> enemy
        for e in enemies[:]:
            for b in hero.bullets.sprites():
                if e.rect.colliderect(b.rect):
                    snd_path = os.path.join(os.path.dirname(__file__), "sounds", "got_enemy.wav")
                    play_sound(snd_path)
                    # Use single random draw; make drops rarer
                    import random
                    r = random.random()
                    # Health drop ~8%, Shield drop additional ~3%
                    if r < 0.08:
                        health_items.append(HealthItem(e.rect.centerx, e.rect.centery))
                    elif r < 0.08 + 0.03:
                        shield_items.append(ShieldItem(e.rect.centerx, e.rect.centery))
                    # Trừ máu enemy, chỉ xóa khi hết máu
                    if hasattr(e, "hp"):
                        e.hp -= 1
                        # CHỈ XÓA 1 VIÊN ĐẠN hero SAU VA CHẠM
                        b.kill()
                        if e.hp <= 0:
                            enemies.remove(e)
                            score += ENEMY_SCORE
                        break  # THÊM break để không xử lý tiếp các viên đạn khác trên cùng enemy
                    else:
                        enemies.remove(e)
                        b.kill()
                        score += ENEMY_SCORE
                        break

        # --- spawn boss theo ngưỡng điểm cụ thể ---
        # ngưỡng: 2000 -> boss level1, 4000->level2, 6000->3, 8000->4, 10000->5
        boss_thresholds = [2000, 4000, 6000, 8000, 10000]
        if boss is None and score in boss_thresholds:
            level = boss_thresholds.index(score) + 1
            boss = Boss(level, SCREEN_WIDTH, SCREEN_HEIGHT)

        if boss:
            boss.update()
            boss.draw(screen)
            if hasattr(boss, "should_fire") and callable(boss.should_fire) and hasattr(boss, "fire"):
                if boss.should_fire():
                    enemy_bullets.append(boss.fire())

            for b in hero.bullets.sprites():
                if boss.rect.colliderect(b.rect):
                    # kill bullet visually
                    b.kill()
                    # use Boss.take_damage() if available
                    try:
                        died = boss.take_damage(1)
                    except Exception:
                        # fallback nếu method không tồn tại
                        try:
                            boss.hp -= 1
                            died = boss.hp <= 0
                        except Exception:
                            died = True
                    if died:
                        # tạo hiệu ứng nổ
                        try:
                            explosion = boss.explode()
                            if explosion:
                                boss_explosions.append(explosion)
                        except Exception:
                            pass
                        # âm thanh nổ
                        snd_path = os.path.join(os.path.dirname(__file__), "sounds", "explode.wav")
                        play_sound(snd_path)
                        # cộng điểm cấu hình
                        score += BOSS_SCORE
                        # tăng độ khó sau boss
                        if ENEMY_AVAILABLE and hasattr(Enemy, "increase_difficulty"):
                            Enemy.increase_difficulty()
                        # drop hộp đạn (đánh dấu là từ boss)
                        powerup_items.append(PowerUpItem(boss.rect.centerx, boss.rect.centery, from_boss=True))
                        # remove boss instance (visual effect handled by explosion list)
                        boss = None
                        break

            # NEW: vẽ HUD thanh máu lớn ở đầu màn hình (an toàn)
            if getattr(boss, "hp", None) is not None and getattr(boss, "max_hp", None):
                hud_w = int(SCREEN_WIDTH * 0.6)
                hud_h = 28
                hud_x = (SCREEN_WIDTH - hud_w) // 2
                hud_y = 10
                pygame.draw.rect(screen, (40, 40, 40), (hud_x, hud_y, hud_w, hud_h))
                pygame.draw.rect(screen, (200, 200, 200), (hud_x, hud_y, hud_w, hud_h), 2)
                hp_ratio = max(0.0, min(1.0, boss.hp / boss.max_hp))
                inner_w = int((hud_w - 6) * hp_ratio)
                pygame.draw.rect(screen, (180, 30, 30), (hud_x + 3, hud_y + 3, inner_w, hud_h - 6))
                txt = font.render(f"Boss L{getattr(boss, 'level', 1)} HP: {int(boss.hp)}/{int(boss.max_hp)}", True, WHITE)
                txtr = txt.get_rect(center=(SCREEN_WIDTH // 2, hud_y + hud_h // 2))
                screen.blit(txt, txtr)

        # NEW: Vẽ icon khiên nếu hero có khiên
        if hero.has_shield:
            shield_icon_text = font.render("SHIELD", True, (0, 255, 255))
            screen.blit(shield_icon_text, (SCREEN_WIDTH - 150, 50))

        # NEW: Vẽ power & shield ở góc dưới trái; Score & Lives ở góc dưới phải
        import os
        mang_img_path = os.path.join(os.path.dirname(__file__), "images", "mang.png")
        mang_img = None
        heart_w = heart_h = 44
        if os.path.exists(mang_img_path):
            try:
                mang_img = pygame.image.load(mang_img_path).convert_alpha()
                # Scale về ~40x40
                w, h = mang_img.get_size()
                scale = min(40 / w, 40 / h)
                mang_img = pygame.transform.smoothscale(mang_img, (max(1, int(w * scale)), max(1, int(h * scale))))
                heart_w, heart_h = mang_img.get_size()
            except Exception:
                mang_img = None

        margin = 10
        gap = 8

        # LEFT: Shield (top) and Power (below) anchored bottom-left
        power_surf = font.render(f"Power: {hero.power_level}", True, WHITE)
        power_rect = power_surf.get_rect(left=margin, bottom=SCREEN_HEIGHT - margin)
        if getattr(hero, "has_shield", False):
            shield_surf = font.render("SHIELD", True, (0, 255, 255))
            shield_rect = shield_surf.get_rect(left=margin, bottom=power_rect.top - gap)
            screen.blit(shield_surf, shield_rect)
            power_rect = power_surf.get_rect(left=margin, bottom=shield_rect.top - gap)  # shift power if shield shown
        screen.blit(power_surf, power_rect)

        # RIGHT: Lives (hearts) anchored bottom-right, Score above hearts
        lives_count = getattr(hero, "lives", 0)
        hearts_bottom = SCREEN_HEIGHT - margin
        hearts_top = hearts_bottom - heart_h
        # draw hearts from right to left
        for i in range(lives_count):
            hx = SCREEN_WIDTH - margin - (i + 1) * (heart_w + gap)
            hy = hearts_top
            if mang_img:
                screen.blit(mang_img, (hx, hy))
            else:
                # fallback heart shape
                hw, hh = heart_w, heart_h
                cx = hx + hw // 2
                cy = hy + hh // 2
                pygame.draw.circle(screen, (255, 0, 0), (cx - hw//4, cy), hh//3)
                pygame.draw.circle(screen, (255, 0, 0), (cx + hw//4, cy), hh//3)
                pygame.draw.polygon(screen, (255, 0, 0), [
                    (hx + hw//8, hy + hh//2),
                    (hx + hw//2, hy + hh),
                    (hx + hw - hw//8, hy + hh//2)
                ])
        # Score above hearts
        score_surf = font.render(f"Score: {score}", True, WHITE)
        score_rect = score_surf.get_rect(right=SCREEN_WIDTH - margin, bottom=hearts_top - gap)
        screen.blit(score_surf, score_rect)

    elif game_state == "gameover":
        pygame.mouse.set_visible(True)
        screen.fill(BLACK)
        
        # Vẽ bảng xếp hạng (xephang tự quản lý trạng thái nhập tên/hiển thị)
        xephang.draw(screen)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            # Xử lý input cho xephang
            elif xephang.handle_input(event):
                # Khi hoàn tất nhập tên, chuyển sang trạng thái showing
                pass
            # Khi đang showing, nhấn ENTER để về menu
            elif xephang.input_state == "showing":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                    xephang.reset_state()
                    game_state = "menu"

        continue

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    pygame.display.flip()

pygame.quit()
sys.exit()