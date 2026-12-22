import pygame

from game.scenes.base_scene import BaseScene
from game.ui import colors
from game.ui.image_button import ImageButton
from game.ui.panels import draw_panel, draw_shade


class MenuScene(BaseScene):
    CONTROLS = [
        ("W A S D / стрелки", "движение"),
        ("E", "взаимодействие"),
        ("F5", "запуск тестов"),
        ("F1", "подсказка"),
        ("ESC", "пауза / назад"),
    ]

    def __init__(self, game):
        super().__init__(game)
        self.assets = game.assets
        self.audio = game.audio
        self.background = self.assets.load_image("menu/menu.png", alpha=False)

        self.logo = self.assets.load_image("menu/logo.png")
        self.logo_rect = self.logo.get_rect(midtop=(960, 330))

        normal = self.assets.load_image("menu/button_normal.png")
        hover = self.assets.load_image("menu/button_hover.png")
        font = self.assets.font(32)

        self.settings_open = False
        self.panel = pygame.Rect(510, 170, 900, 760)
        self.close_rect = pygame.Rect(self.panel.right - 70, self.panel.y + 22, 48, 48)
        self.title_font = self.assets.font(40)
        self.body_font = self.assets.font(24)
        self.setting_rows = self._create_setting_rows()

        self.buttons = [
            ImageButton(normal, hover, "ИГРАТЬ", font, (780, 690, 360, 102), self.open_level_select, self.audio),
            ImageButton(normal, hover, "НАСТРОЙКИ", font, (780, 805, 360, 102), self.open_settings, self.audio),
            ImageButton(normal, hover, "ВЫХОД", font, (780, 920, 360, 102), self.quit_game, self.audio),
        ]

    def _create_setting_rows(self):
        rows = []
        for index, kind in enumerate(("music", "sound", "screen")):
            y = self.panel.y + 140 + index * 72
            rows.append(
                {
                    "kind": kind,
                    "y": y,
                    "minus": pygame.Rect(self.panel.x + 420, y - 4, 48, 48),
                    "plus": pygame.Rect(self.panel.x + 640, y - 4, 48, 48),
                    "toggle": pygame.Rect(self.panel.x + 420, y - 4, 268, 48),
                }
            )
        return rows

    def on_enter(self):
        self.audio.play_music("music/menu")

    def open_level_select(self):
        from game.scenes.level_select_scene import LevelSelectScene

        self.game.change_scene(LevelSelectScene(self.game))

    def open_settings(self):
        self.settings_open = True

    def close_settings(self):
        self.settings_open = False
        self.audio.play("ui/back")

    def quit_game(self):
        self.game.running = False

    def handle_event(self, event):
        if self.settings_open:
            self._handle_settings_event(event)
            return

        for button in self.buttons:
            if button.handle_event(event):
                return

    def _handle_settings_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.close_settings()
            return

        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return

        if self.close_rect.collidepoint(event.pos):
            self.close_settings()
            return

        for row in self.setting_rows:
            if row["kind"] == "screen":
                if row["toggle"].collidepoint(event.pos):
                    self.audio.play("ui/click")
                    self.game.toggle_fullscreen()
            elif row["minus"].collidepoint(event.pos):
                self.audio.change_volume(row["kind"], -0.1)
            elif row["plus"].collidepoint(event.pos):
                self.audio.change_volume(row["kind"], 0.1)

    def draw(self, surface):
        surface.blit(self.background, (0, 0))
        surface.blit(self.logo, self.logo_rect)

        for button in self.buttons:
            button.draw(surface)

        if self.settings_open:
            self._draw_settings(surface)

    def _draw_settings(self, surface):
        draw_shade(surface, colors.SHADE)
        draw_panel(surface, self.panel, colors.PANEL_SOLID, colors.PANEL_BORDER, border_radius=18, border_width=3)

        title = self.title_font.render("НАСТРОЙКИ", False, colors.TEXT)
        surface.blit(title, (self.panel.x + 60, self.panel.y + 44))
        self._draw_small_button(surface, self.close_rect, "X")

        labels = {"music": "Музыка", "sound": "Звуки", "screen": "Экран"}
        for row in self.setting_rows:
            label = self.body_font.render(labels[row["kind"]], False, colors.TEXT_SOFT)
            surface.blit(label, label.get_rect(midleft=(self.panel.x + 60, row["minus"].centery)))

            if row["kind"] == "screen":
                text = "Полный экран" if self.game.fullscreen else "Окно"
                self._draw_small_button(surface, row["toggle"], text)
            else:
                volume = self.audio.music_volume if row["kind"] == "music" else self.audio.sound_volume
                self._draw_small_button(surface, row["minus"], "-")
                self._draw_small_button(surface, row["plus"], "+")
                value = self.body_font.render(f"{round(volume * 100)}%", False, colors.TEXT)
                surface.blit(value, value.get_rect(center=((row["minus"].right + row["plus"].left) // 2, row["minus"].centery)))

        heading_y = self.panel.y + 380
        heading = self.title_font.render("УПРАВЛЕНИЕ", False, colors.TEXT)
        surface.blit(heading, (self.panel.x + 60, heading_y))

        for index, (keys, action) in enumerate(self.CONTROLS):
            y = heading_y + 76 + index * 50
            key_text = self.body_font.render(keys, False, colors.ACCENT)
            action_text = self.body_font.render(action, False, colors.TEXT_SOFT)
            surface.blit(key_text, (self.panel.x + 60, y))
            surface.blit(action_text, (self.panel.x + 420, y))

    def _draw_small_button(self, surface, rect, text):
        hovered = rect.collidepoint(pygame.mouse.get_pos())
        fill = colors.CARD_SELECTED if hovered else colors.CARD
        pygame.draw.rect(surface, fill, rect, border_radius=8)
        pygame.draw.rect(surface, colors.PANEL_BORDER, rect, width=2, border_radius=8)
        label = self.body_font.render(text, False, colors.TEXT)
        surface.blit(label, label.get_rect(center=rect.center))
