# ============================
# ⚙️ CẤU HÌNH CHUNG CỦA GAME
# ============================

# 🎮 Kích thước màn hình
SCREEN_WIDTH = 480
SCREEN_HEIGHT = 800

# 🕹️ FPS (khung hình/giây)
FPS = 60

# 🚀 Tốc độ cuộn của background
MAP_SPEED = 2

# 🧍 Tốc độ hero di chuyển
HERO_SPEED = 8

# 💥 Tốc độ đạn
BULLET_SPEED = 10

# 👾 Tốc độ enemy
ENEMY_SPEED_MIN = 2
ENEMY_SPEED_MAX = 5

# 💣 Tốc độ đạn của enemy/boss
ENEMY_BULLET_SPEED = 6

# 🔊 Âm lượng mặc định (0.0 → 1.0)
VOLUME = 0.5

# 🎨 Màu sắc (R, G, B)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED   = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE  = (0, 0, 255)
GRAY  = (150, 150, 150)

# 💯 Điểm cộng mỗi khi tiêu diệt enemy
ENEMY_SCORE = 1

# NEW: điểm cấu hình
ENEMY_SCORE = 50
BOSS_SCORE = 50

# 🧠 Ngưỡng điểm để xuất hiện boss
BOSS_APPEAR_SCORE = 100

# 🔁 Thời gian delay giữa các viên đạn hero (giây)
HERO_FIRE_DELAY = 1.0  # 1 giây bắn 2 viên

# 🎵 Âm nhạc nền
BACKGROUND_MUSIC = "game_music.wav"

# ============================
# 📁 CÁC ĐƯỜNG DẪN QUAN TRỌNG
# ============================
# (dùng cho khi cần load/save file xếp hạng hoặc cấu hình)
SAVE_FILE = "data/xephang.json"