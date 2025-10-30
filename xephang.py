import json
import os
import pygame
from cauhinh import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK, SAVE_FILE

# =============================
# 📊 LỚP QUẢN LÝ BẢNG XẾP HẠNG
# =============================
class Xephang:
    def __init__(self, font):
        self.font = font
        self.scores = []
        self.save_file = os.path.join(os.path.dirname(__file__), "highscores.json")
        self._load_scores()
        
        # Trạng thái nhập tên
        self.input_state = "waiting"  # "waiting" | "inputting" | "showing"
        self.player_name = ""
        self.temp_score = 0
        self.input_font = pygame.font.Font(None, 36)
        self.title_font = pygame.font.Font(None, 48)

    def _load_scores(self):
        """Load điểm từ file JSON"""
        if os.path.exists(self.save_file):
            try:
                with open(self.save_file, 'r', encoding='utf-8') as f:
                    self.scores = json.load(f)
            except Exception:
                self.scores = []
        else:
            self.scores = []

    def _save_scores(self):
        """Lưu điểm vào file JSON"""
        try:
            with open(self.save_file, 'w', encoding='utf-8') as f:
                json.dump(self.scores, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def add_score(self, score):
        """Bắt đầu quá trình nhập tên cho điểm mới"""
        self.temp_score = score
        self.player_name = ""
        self.input_state = "inputting"

    def handle_input(self, event):
        """Xử lý input khi nhập tên"""
        if self.input_state != "inputting":
            return False
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                # Xác nhận tên
                if len(self.player_name.strip()) > 0:
                    self.scores.append({
                        "name": self.player_name.strip(),
                        "score": self.temp_score
                    })
                    self.scores.sort(key=lambda x: x["score"], reverse=True)
                    self.scores = self.scores[:10]  # Giữ top 10
                    self._save_scores()
                    self.input_state = "showing"
                    return True
            elif event.key == pygame.K_BACKSPACE:
                self.player_name = self.player_name[:-1]
            elif event.key == pygame.K_ESCAPE:
                # Hủy nhập, vẫn lưu với tên mặc định
                self.player_name = "Player"
                self.scores.append({
                    "name": self.player_name,
                    "score": self.temp_score
                })
                self.scores.sort(key=lambda x: x["score"], reverse=True)
                self.scores = self.scores[:10]
                self._save_scores()
                self.input_state = "showing"
                return True
            else:
                # Thêm ký tự (giới hạn 15 ký tự)
                if len(self.player_name) < 15 and event.unicode.isprintable():
                    self.player_name += event.unicode
        
        return False

    def draw(self, screen):
        """Vẽ màn hình tương ứng với trạng thái"""
        if self.input_state == "inputting":
            self._draw_input_screen(screen)
        elif self.input_state == "showing":
            self._draw_leaderboard(screen)

    def _draw_input_screen(self, screen):
        """Màn hình nhập tên"""
        sw, sh = screen.get_size()
        
        # Tiêu đề
        title = self.title_font.render("GAME OVER", True, (255, 100, 100))
        tr = title.get_rect(centerx=sw // 2, y=sh // 4)
        screen.blit(title, tr)
        
        # Điểm
        score_txt = self.font.render(f"Your Score: {self.temp_score}", True, (255, 255, 255))
        sr = score_txt.get_rect(centerx=sw // 2, y=tr.bottom + 30)
        screen.blit(score_txt, sr)
        
        # Hướng dẫn nhập tên
        prompt = self.input_font.render("Enter your name:", True, (200, 200, 200))
        pr = prompt.get_rect(centerx=sw // 2, y=sr.bottom + 50)
        screen.blit(prompt, pr)
        
        # Ô nhập tên
        input_box = pygame.Rect(0, 0, 400, 50)
        input_box.center = (sw // 2, pr.bottom + 40)
        pygame.draw.rect(screen, (60, 60, 60), input_box)
        pygame.draw.rect(screen, (150, 150, 150), input_box, 2)
        
        # Text đang nhập
        name_surface = self.input_font.render(self.player_name + "|", True, (255, 255, 255))
        name_rect = name_surface.get_rect(center=input_box.center)
        screen.blit(name_surface, name_rect)
        
        # Hướng dẫn
        hint1 = self.input_font.render("Press ENTER to confirm", True, (150, 150, 150))
        h1r = hint1.get_rect(centerx=sw // 2, y=input_box.bottom + 30)
        screen.blit(hint1, h1r)
        
        hint2 = self.input_font.render("Press ESC to skip", True, (150, 150, 150))
        h2r = hint2.get_rect(centerx=sw // 2, y=h1r.bottom + 10)
        screen.blit(hint2, h2r)

    def _draw_leaderboard(self, screen):
        """Màn hình bảng xếp hạng"""
        sw, sh = screen.get_size()
        
        # Tiêu đề
        title = self.title_font.render("TOP 10 HIGH SCORES", True, (255, 215, 0))
        tr = title.get_rect(centerx=sw // 2, y=50)
        screen.blit(title, tr)
        
        # Vẽ bảng xếp hạng
        y = tr.bottom + 40
        for i, entry in enumerate(self.scores[:10], 1):
            # Rank
            rank_txt = self.font.render(f"{i}.", True, (200, 200, 200))
            rank_rect = rank_txt.get_rect(x=sw // 4, y=y)
            screen.blit(rank_txt, rank_rect)
            
            # Name
            name_txt = self.font.render(entry["name"], True, (255, 255, 255))
            name_rect = name_txt.get_rect(x=sw // 4 + 60, y=y)
            screen.blit(name_txt, name_rect)
            
            # Score
            score_txt = self.font.render(str(entry["score"]), True, (100, 255, 100))
            score_rect = score_txt.get_rect(right=sw * 3 // 4, y=y)
            screen.blit(score_txt, score_rect)
            
            y += 45
        
        # Hướng dẫn quay lại menu
        hint = self.input_font.render("Press ENTER to return to menu", True, (180, 180, 180))
        hr = hint.get_rect(centerx=sw // 2, bottom=sh - 30)
        screen.blit(hint, hr)

    def reset_state(self):
        """Reset về trạng thái chờ"""
        self.input_state = "waiting"
        self.player_name = ""
        self.temp_score = 0