import pygame
import os
from cauhinh import VOLUME

class Menu:
    def __init__(self, screen, on_start):
        self.screen = screen
        self.on_start = on_start
        self.is_running = True

        def _load_img(filename):
            path = os.path.join(os.path.dirname(__file__), "images", filename)
            return pygame.image.load(path).convert_alpha() if os.path.exists(path) else None

        # Load ảnh từ folder images
        self.bg_img = _load_img("background.png")
        self.start_no = _load_img("start_no.png"); self.start_yes = _load_img("start_yes.png")
        self.guide_no = _load_img("guide_no.png"); self.guide_yes = _load_img("guide_yes.png")
        self.quit_no  = _load_img("quit_no.png");  self.quit_yes  = _load_img("quit_yes.png")
        self.setting_no = _load_img("setting_no.png"); self.setting_yes = _load_img("setting_yes.png")
        self.sound_on_img = _load_img("sound_on.png"); self.sound_off_img = _load_img("sound_off.png")

        # Scale ảnh
        sw, sh = self.screen.get_width(), self.screen.get_height()
        def _fit(img, max_w, max_h):
            if not img: return None
            w, h = img.get_width(), img.get_height()
            scale = min(max_w / w, max_h / h, 1.0)
            if scale >= 1.0: return img
            nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
            return pygame.transform.smoothscale(img, (nw, nh))

        BUTTON_MAX_W = int(sw * 0.28)
        BUTTON_MAX_H = int(sh * 0.12)
        self.start_no  = _fit(self.start_no,  BUTTON_MAX_W, BUTTON_MAX_H)
        self.start_yes = _fit(self.start_yes, BUTTON_MAX_W, BUTTON_MAX_H)
        self.guide_no  = _fit(self.guide_no,  BUTTON_MAX_W, BUTTON_MAX_H)
        self.guide_yes = _fit(self.guide_yes, BUTTON_MAX_W, BUTTON_MAX_H)
        self.quit_no   = _fit(self.quit_no,   BUTTON_MAX_W, BUTTON_MAX_H)
        self.quit_yes  = _fit(self.quit_yes,  BUTTON_MAX_W, BUTTON_MAX_H)
        self.setting_no  = _fit(self.setting_no,  BUTTON_MAX_W, BUTTON_MAX_H)
        self.setting_yes = _fit(self.setting_yes, BUTTON_MAX_W, BUTTON_MAX_H)
        self.sound_on_img  = _fit(self.sound_on_img,  BUTTON_MAX_W, BUTTON_MAX_H)
        self.sound_off_img = _fit(self.sound_off_img, BUTTON_MAX_W, BUTTON_MAX_H)

        # Fallback text button creator (guarantee buttons exist)
        btn_font = pygame.font.Font(None, max(18, int(BUTTON_MAX_H * 0.5)))
        def _make_text_btn(label):
            text = btn_font.render(label, True, (240,240,240))
            pw, ph = text.get_size()
            padding_x = max(16, int(pw * 0.2))
            padding_y = max(8, int(ph * 0.4))
            surf = pygame.Surface((pw + padding_x*2, ph + padding_y*2), pygame.SRCALPHA)
            # background
            pygame.draw.rect(surf, (30,30,30,220), (0,0,surf.get_width(), surf.get_height()), border_radius=8)
            surf.blit(text, text.get_rect(center=(surf.get_width()//2, surf.get_height()//2)))
            return surf

        # Ensure button images exist (use text fallback if not)
        if not (self.start_no or self.start_yes):
            self.start_no = _make_text_btn("Start")
        if not (self.guide_no or self.guide_yes):
            self.guide_no = _make_text_btn("Guide")
        if not (self.setting_no or self.setting_yes):
            self.setting_no = _make_text_btn("Settings")
        if not (self.quit_no or self.quit_yes):
            self.quit_no = _make_text_btn("Quit")

        # ENHANCEMENT: enlarge sound icon for better visibility / click target
        # set sound icon size to fixed 200x200 as requested
        SOUND_ICON_SIZE = 200
        if self.sound_on_img:
            try:
                self.sound_on_img = pygame.transform.smoothscale(self.sound_on_img, (SOUND_ICON_SIZE, SOUND_ICON_SIZE))
            except Exception:
                pass
        if self.sound_off_img:
            try:
                self.sound_off_img = pygame.transform.smoothscale(self.sound_off_img, (SOUND_ICON_SIZE, SOUND_ICON_SIZE))
            except Exception:
                pass
        # If no sound images, create a simple speaker icon
        if not (self.sound_on_img or self.sound_off_img):
            surf = pygame.Surface((SOUND_ICON_SIZE, SOUND_ICON_SIZE), pygame.SRCALPHA)
            # simple speaker-like rectangle + waves for fallback
            pad = max(10, SOUND_ICON_SIZE // 12)
            rect_w = SOUND_ICON_SIZE - pad * 2
            rect_h = SOUND_ICON_SIZE - pad * 2
            pygame.draw.rect(surf, (200,200,200), (pad, pad, rect_w, rect_h), border_radius=16)
            wave_col = (60, 60, 60)
            # draw simple arcs/waves
            try:
                pygame.draw.arc(surf, wave_col, (pad//2, pad//2, rect_w, rect_h), 3.14/6, 3.14/2, width=max(6, SOUND_ICON_SIZE//40))
                pygame.draw.arc(surf, wave_col, (pad, pad, rect_w+pad, rect_h+pad), 3.14/6, 3.14/2, width=max(6, SOUND_ICON_SIZE//45))
            except Exception:
                # fallback simple text if arc unsupported
                c = pygame.font.Font(None, max(24, SOUND_ICON_SIZE//6)).render("♪", True, (10,10,10))
                surf.blit(c, c.get_rect(center=(SOUND_ICON_SIZE//2, SOUND_ICON_SIZE//2)))
            self.sound_on_img = surf
            off = surf.copy()
            off.fill((0,0,0,160), special_flags=pygame.BLEND_RGBA_SUB)
            self.sound_off_img = off

        # Icon âm thanh (reposition with padding)
        ref_sound = self.sound_on_img or self.sound_off_img
        if ref_sound:
            padding = 12
            self.sound_rect = ref_sound.get_rect(topright=(sw - padding, padding))

        # Overlay UI
        self.sub_state = None
        self._font = pygame.font.Font(None, 30)
        self._big_font = pygame.font.Font(None, 44)
        self._guide_panel = pygame.Rect(0, 0, int(sw * 0.7), int(sh * 0.6))
        self._guide_panel.center = (sw // 2, sh // 2)
        self._settings_panel = pygame.Rect(0, 0, int(sw * 0.7), int(sh * 0.35))
        self._settings_panel.center = (sw // 2, sh // 2)
        bar_w = int(self._settings_panel.width * 0.6)
        bar_h = 14
        self._vol_bar = pygame.Rect(0, 0, bar_w, bar_h)
        self._vol_bar.centerx = self._settings_panel.centerx
        self._vol_bar.centery = self._settings_panel.centery + 10
        self.volume = float(VOLUME)
        self.sound_on = self.volume > 0.0

        # ensure mixer (music) reflects initial state
        try:
            if pygame.mixer.get_init():
                pygame.mixer.music.set_volume(self.volume if self.sound_on else 0.0)
                if not self.sound_on:
                    pygame.mixer.pause()
                    pygame.mixer.music.pause()
        except Exception:
            pass

        # GLOBAL FLAG: indicate whether game sounds are enabled
        # used by other modules to avoid playing SFX when muted
        pygame.SOUND_ON = self.sound_on

        # Create button rects (always create using available surfaces)
        center_x = sw // 2
        btn_gap = 20
        ref_start = self.start_no or self.start_yes
        ref_guide = self.guide_no or self.guide_yes or ref_start
        ref_set   = self.setting_no or self.setting_yes or ref_guide
        ref_quit  = self.quit_no  or self.quit_yes  or ref_set
        def _mk_rect(img, cx, cy, fallback):
            base = img or fallback
            r = base.get_rect(); r.center = (cx, cy); return r
        y_start = sh // 2 - (ref_start or ref_guide or ref_quit).get_height() - btn_gap
        self.start_rect = _mk_rect(ref_start, center_x, y_start, ref_start or ref_guide or ref_quit)
        y_guide = self.start_rect.centery + (ref_start or ref_guide).get_height() + btn_gap
        self.guide_rect = _mk_rect(ref_guide, center_x, y_guide, ref_start or ref_guide or ref_quit)
        y_settings = self.guide_rect.centery + (ref_guide or ref_set).get_height() + btn_gap
        self.settings_rect = _mk_rect(ref_set, center_x, y_settings, ref_set)
        y_quit = self.settings_rect.centery + (ref_set or ref_quit).get_height() + btn_gap
        self.quit_rect  = _mk_rect(ref_quit,  center_x, y_quit, ref_quit)

    def _toggle_sound(self):
        # toggle flag
        self.sound_on = not self.sound_on
        # update global flag so other modules know
        pygame.SOUND_ON = self.sound_on
        # if turning on -> unpause and restore volume
        if self.sound_on:
            try:
                if pygame.mixer.get_init():
                    pygame.mixer.unpause()
                    pygame.mixer.music.unpause()
                    pygame.mixer.music.set_volume(self.volume)
            except Exception:
                pass
        else:
            # turning off -> pause channels + music and mute
            try:
                if pygame.mixer.get_init():
                    pygame.mixer.pause()
                    pygame.mixer.music.pause()
                    pygame.mixer.music.set_volume(0.0)
            except Exception:
                pass

    def _change_volume(self, delta):
        self.volume = max(0.0, min(1.0, self.volume + delta))
        self.sound_on = self.volume > 0.0
        # apply to music and pause/unpause channels accordingly
        try:
            if pygame.mixer.get_init():
                # set music volume (0 if muted)
                pygame.mixer.music.set_volume(self.volume if self.sound_on else 0.0)
                if self.sound_on:
                    pygame.mixer.unpause()
                    pygame.mixer.music.unpause()
                else:
                    pygame.mixer.pause()
                    pygame.mixer.music.pause()
        except Exception:
            pass

    def run(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.is_running = False
                continue
            if self.sub_state == "guide":
                if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE, pygame.K_RETURN):
                    self.sub_state = None
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if not self._guide_panel.collidepoint(event.pos):
                        self.sub_state = None
                continue
            if self.sub_state == "settings":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if not self._settings_panel.collidepoint(event.pos):
                        self.sub_state = None
                    else:
                        if self._vol_bar.collidepoint(event.pos):
                            rel = (event.pos[0] - self._vol_bar.left) / self._vol_bar.width
                            self.volume = max(0.0, min(1.0, rel))
                            self.sound_on = self.volume > 0.0
                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_BACKSPACE):
                        self.sub_state = None
                    elif event.key in (pygame.K_LEFT, pygame.K_MINUS):
                        self._change_volume(-0.05)
                    elif event.key in (pygame.K_RIGHT, pygame.K_EQUALS, pygame.K_PLUS):
                        self._change_volume(+0.05)
                elif event.type == pygame.MOUSEWHEEL:
                    self._change_volume(event.y * 0.05)
                continue
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos
                if self.start_rect and self.start_rect.collidepoint(pos):
                    self.on_start()
                    return
                if self.guide_rect and self.guide_rect.collidepoint(pos):
                    self.sub_state = "guide"
                    continue
                if hasattr(self, "settings_rect") and self.settings_rect.collidepoint(pos):
                    self.sub_state = "settings"
                    continue
                if self.quit_rect and self.quit_rect.collidepoint(pos):
                    self.is_running = False
                    continue
                if hasattr(self, "sound_rect") and self.sound_rect.collidepoint(pos):
                    self._toggle_sound()
                    continue

    def draw(self, screen):
        bg = getattr(self, "bg_img", None)
        if bg:
            if bg.get_width() != screen.get_width() or bg.get_height() != screen.get_height():
                bg = pygame.transform.smoothscale(bg, screen.get_size())
            screen.blit(bg, (0, 0))
        mouse = pygame.mouse.get_pos()

        # use getattr to avoid AttributeError if rects were not created
        sr = getattr(self, "start_rect", None)
        gr = getattr(self, "guide_rect", None)
        setr = getattr(self, "settings_rect", None)
        qr = getattr(self, "quit_rect", None)
        srect = getattr(self, "sound_rect", None)

        if sr:
            hover = sr.collidepoint(mouse)
            img = (self.start_yes if hover and getattr(self, "start_yes", None) else getattr(self, "start_no", None)) or getattr(self, "start_yes", None)
            if img: screen.blit(img, sr.topleft)
        if gr:
            hover = gr.collidepoint(mouse)
            img = (self.guide_yes if hover and getattr(self, "guide_yes", None) else getattr(self, "guide_no", None)) or getattr(self, "guide_yes", None)
            if img: screen.blit(img, gr.topleft)
        if setr:
            hover = setr.collidepoint(mouse)
            img = (self.setting_yes if hover and getattr(self, "setting_yes", None) else getattr(self, "setting_no", None)) or getattr(self, "setting_yes", None)
            if img: screen.blit(img, setr.topleft)
        if qr:
            hover = qr.collidepoint(mouse)
            img = (self.quit_yes if hover and getattr(self, "quit_yes", None) else getattr(self, "quit_no", None)) or getattr(self, "quit_yes", None)
            if img: screen.blit(img, qr.topleft)
        if srect:
            img = self.sound_on_img if self.sound_on else self.sound_off_img
            if img: screen.blit(img, srect.topleft)
        # Overlay GUIDE
        if self.sub_state == "guide":
            dim = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            dim.fill((0, 0, 0, 160))
            screen.blit(dim, (0, 0))
            pygame.draw.rect(screen, (20, 20, 20), self._guide_panel, border_radius=10)
            pygame.draw.rect(screen, (200, 200, 200), self._guide_panel, width=2, border_radius=10)
            lines = [
                "How to Play:",
                "- The hero shoots automatically.",
                "- Move with your mouse.",
                "- Destroy enemies to score points.",
                "- Avoid enemy bullets.",
                "- Boss appears at score milestones.",
                "",
                "Press ESC or click outside this box to close",
            ]
            y = self._guide_panel.top + 20
            for i, text in enumerate(lines):
                font = self._big_font if i == 0 else self._font
                color = (255, 255, 255) if i == 0 else (220, 220, 220)
                surf = font.render(text, True, color)
                rect = surf.get_rect(centerx=self._guide_panel.centerx, y=y)
                screen.blit(surf, rect)
                y += surf.get_height() + 10
        # Overlay SETTINGS
        if self.sub_state == "settings":
            dim = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            dim.fill((0, 0, 0, 160))
            screen.blit(dim, (0, 0))
            pygame.draw.rect(screen, (20, 20, 20), self._settings_panel, border_radius=10)
            pygame.draw.rect(screen, (200, 200, 200), self._settings_panel, width=2, border_radius=10)
            title = self._big_font.render("Settings", True, (255, 255, 255))
            tr = title.get_rect(centerx=self._settings_panel.centerx, y=self._settings_panel.top + 16)
            screen.blit(title, tr)
            vol_txt = self._font.render(f"Volume: {int(self.volume * 100)}%", True, (230, 230, 230))
            vr = vol_txt.get_rect(centerx=self._settings_panel.centerx, y=tr.bottom + 20)
            screen.blit(vol_txt, vr)
            bg_col = (80, 80, 80)
            fg_col = (0, 180, 120)
            pygame.draw.rect(screen, bg_col, self._vol_bar, border_radius=6)
            fill_w = int(self._vol_bar.width * max(0.0, min(1.0, self.volume)))
            if fill_w > 0:
                fill_rect = pygame.Rect(self._vol_bar.left, self._vol_bar.top, fill_w, self._vol_bar.height)
                pygame.draw.rect(screen, fg_col, fill_rect, border_radius=6)
            hint = self._font.render("Left/Right or +/- or Mouse Wheel. ESC to close.", True, (180, 180, 180))
            hr = hint.get_rect(centerx=self._settings_panel.centerx, y=self._vol_bar.bottom + 16)
            screen.blit(hint, hr)