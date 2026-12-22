import pygame

from game.ui import colors
from game.ui.image_button import ImageButton
from game.ui.panels import draw_panel, draw_shade


class PauseMenu:
    def __init__(self, assets, audio, on_resume, on_restart, on_exit):
        self.is_open = False
        self.audio = audio
        self.on_resume = on_resume
        self.panel_rect = pygame.Rect(0, 0, 560, 540)
        self.panel_rect.center = (960, 540)
        self.title_font = assets.font(48, bold=True)

        normal = assets.load_image("menu/button_normal.png")
        hover = assets.load_image("menu/button_hover.png")
        font = assets.font(24)
        x = self.panel_rect.centerx - 180
        self.buttons = [
            ImageButton(normal, hover, "ПРОДОЛЖИТЬ", font, (x, 400, 360, 102), on_click=self.resume, audio=audio),
            ImageButton(normal, hover, "НАЧАТЬ ЗАНОВО", font, (x, 515, 360, 102), on_click=on_restart, audio=audio),
            ImageButton(normal, hover, "К УРОВНЯМ", font, (x, 630, 360, 102), on_click=on_exit, audio=audio, click_sound="ui/back"),
        ]

    def open(self):
        self.is_open = True
        self.audio.play("ui/click")
        self.audio.pause_loop()

    def resume(self):
        self.is_open = False
        self.audio.resume_loop()
        self.on_resume()

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.audio.play("ui/back")
            self.resume()
            return

        for button in self.buttons:
            if button.handle_event(event):
                return

    def draw(self, surface):
        draw_shade(surface, colors.SHADE)
        draw_panel(surface, self.panel_rect, colors.PANEL_SOLID, colors.PANEL_BORDER, border_radius=20, border_width=3)

        title = self.title_font.render("ПАУЗА", False, colors.TEXT)
        surface.blit(title, title.get_rect(center=(self.panel_rect.centerx, self.panel_rect.y + 80)))

        for button in self.buttons:
            button.draw(surface)
