import pygame

from game.levels import LEVELS
from game.scenes.base_scene import BaseScene
from game.ui import colors
from game.ui.image_button import ImageButton
from game.ui.panels import draw_panel, draw_stars


class LevelSelectScene(BaseScene):
    def __init__(self, game):
        super().__init__(game)
        self.assets = game.assets
        self.background = self.assets.load_image("menu/level_select.png", alpha=False)

        self.title_font = self.assets.font(48, bold=True)
        self.heading_font = self.assets.font(32)
        self.body_font = self.assets.font(24)
        self.small_font = self.assets.font(16)
        self.number_font = self.assets.font(32)

        self.normal_button = self.assets.load_image("menu/button_normal.png")
        self.hover_button = self.assets.load_image("menu/button_hover.png")

        self.world_panel = pygame.Rect(70, 150, 400, 690)
        self.level_panel = pygame.Rect(495, 150, 840, 690)
        self.details_panel = pygame.Rect(1360, 150, 490, 690)

        self.world_cards = [
            pygame.Rect(95, 240, 350, 170),
            pygame.Rect(95, 440, 350, 170),
            pygame.Rect(95, 640, 350, 170),
        ]
        self.worlds = [
            ("МИР 1", "НОЧНАЯ СТУДИЯ", True),
            ("МИР 2", "СЕРВЕРНАЯ", False),
            ("МИР 3", "ДЕНЬ РЕЛИЗА", False),
        ]

        self.level_tiles = {}
        for number in range(1, 21):
            index = number - 1
            row = index // 5
            column = index % 5
            self.level_tiles[number] = pygame.Rect(
                530 + column * 150,
                255 + row * 142,
                128,
                118,
            )

        self.selected_world = 1
        self.selected_level = 1
        self.notice = ""
        self.notice_timer = 0.0

        self.back_button = ImageButton(
            self.normal_button,
            self.hover_button,
            "НАЗАД",
            self.body_font,
            (840, 960, 240, 68),
            on_click=self.back_to_menu,
            audio=self.game.audio,
            click_sound="ui/back",
        )
        self.start_button = ImageButton(
            self.normal_button,
            self.hover_button,
            "НАЧАТЬ УРОВЕНЬ",
            self.body_font,
            (1424, 715, 360, 102),
            on_click=self.start_selected_level,
            audio=self.game.audio,
        )

    def on_enter(self):
        self.game.audio.play_music("music/menu")

    def show_notice(self, text):
        self.game.audio.play("terminal/test_fail")
        self.notice = text
        self.notice_timer = 2.5

    def back_to_menu(self):
        from game.scenes.menu_scene import MenuScene

        self.game.change_scene(MenuScene(self.game))

    def is_unlocked(self, world, number):
        return (world, number) in LEVELS

    def start_selected_level(self):
        key = (self.selected_world, self.selected_level)
        if key in LEVELS:
            from game.scenes.level_scene import LevelScene

            self.game.change_scene(LevelScene(self.game, LEVELS[key]))
            return

        self.show_notice("ЭТОТ УРОВЕНЬ ПОКА ЗАКРЫТ")

    def handle_event(self, event):
        if self.back_button.handle_event(event):
            return
        if self.start_button.handle_event(event):
            return

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.audio.play("ui/back")
            self.back_to_menu()
            return

        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return

        for index, rect in enumerate(self.world_cards):
            if rect.collidepoint(event.pos):
                if index == 0:
                    self.selected_world = 1
                    self.game.audio.play("ui/click")
                    self.selected_level = 1
                    self.notice = ""
                else:
                    self.show_notice("СНАЧАЛА ПРОЙДИ МИР 1")
                return

        for number, rect in self.level_tiles.items():
            if rect.collidepoint(event.pos):
                if self.is_unlocked(self.selected_world, number):
                    self.selected_level = number
                    self.game.audio.play("ui/click")
                    self.notice = ""
                else:
                    self.show_notice("УРОВЕНЬ ПОКА НЕДОСТУПЕН")
                return

    def update(self, dt):
        if self.notice_timer > 0:
            self.notice_timer -= dt
            if self.notice_timer <= 0:
                self.notice = ""

    def draw(self, surface):
        surface.blit(self.background, (0, 0))
        self._draw_panel(surface, self.world_panel)
        self._draw_panel(surface, self.level_panel)
        self._draw_panel(surface, self.details_panel)

        title = self.title_font.render(
            "ВЫБОР МИРА И УРОВНЯ", False, colors.TEXT
        )
        surface.blit(title, title.get_rect(center=(960, 92)))

        self._draw_worlds(surface)
        self._draw_levels(surface)
        self._draw_details(surface)
        self.back_button.draw(surface)

        if self.notice:
            notice = self.body_font.render(
                self.notice, False, colors.ACCENT
            )
            surface.blit(
                notice,
                notice.get_rect(center=(960, 895)),
            )

    def _draw_panel(self, surface, rect):
        draw_panel(surface, rect, colors.PANEL, colors.PANEL_BORDER, border_radius=18)

    def _draw_worlds(self, surface):
        heading = self.heading_font.render(
            "МИРЫ", False, colors.TEXT
        )
        surface.blit(heading, (105, 180))

        for index, (world_id, name, unlocked) in enumerate(self.worlds):
            rect = self.world_cards[index]
            is_selected = index + 1 == self.selected_world
            if is_selected:
                fill_color = colors.CARD_SELECTED
                border_color = colors.PANEL_BORDER
            elif unlocked:
                fill_color = colors.CARD
                border_color = colors.CARD_BORDER
            else:
                fill_color = colors.CARD_LOCKED
                border_color = colors.CARD_BORDER_LOCKED
            pygame.draw.rect(
                surface, fill_color, rect, border_radius=14
            )
            pygame.draw.rect(
                surface, border_color, rect,
                width=3 if is_selected else 2,
                border_radius=14,
            )

            color = colors.TEXT if unlocked else colors.MUTED
            label = self.body_font.render(world_id, False, color)
            surface.blit(label, (rect.x + 22, rect.y + 22))

            name_text = self.body_font.render(name, False, color)
            surface.blit(name_text, (rect.x + 22, rect.y + 64))

            status = "ДОСТУПЕН" if unlocked else "ЗАКРЫТ"
            status_color = colors.GREEN if unlocked else colors.MUTED
            status_text = self.small_font.render(
                status, False, status_color
            )
            surface.blit(status_text, (rect.x + 22, rect.y + 123))

    def _draw_levels(self, surface):
        heading = self.heading_font.render(
            "УРОВНИ СТУДИИ", False, colors.TEXT
        )
        surface.blit(heading, (530, 180))

        for number, rect in self.level_tiles.items():
            unlocked = self.is_unlocked(self.selected_world, number)
            completed = self.game.save.is_completed(self.selected_world, number)
            selected = self.selected_level == number and unlocked

            if selected:
                fill_color = colors.CARD_SELECTED
                border_color = colors.PANEL_BORDER
            elif completed:
                fill_color = colors.CARD_DONE
                border_color = colors.GREEN
            elif unlocked:
                fill_color = colors.CARD
                border_color = colors.CARD_BORDER
            else:
                fill_color = colors.CARD_LOCKED
                border_color = colors.CARD_BORDER_LOCKED

            pygame.draw.rect(
                surface, fill_color, rect, border_radius=12
            )
            pygame.draw.rect(
                surface, border_color, rect,
                width=3 if selected or completed else 2,
                border_radius=12,
            )

            number_text = self.number_font.render(
                f"{number:02}", False,
                colors.TEXT if unlocked else colors.MUTED,
            )
            surface.blit(
                number_text,
                number_text.get_rect(center=(rect.centerx, rect.centery + 5)),
            )

            if not unlocked:
                self._draw_lock(surface, rect.right - 27, rect.y + 13)

            if completed:
                result = self.game.save.get_result(self.selected_world, number)
                draw_stars(surface, (rect.centerx, rect.bottom - 18), result.get("stars", 1), size=9, gap=4)

    def _draw_lock(self, surface, x, y):
        shackle = pygame.Rect(x + 3, y, 14, 14)
        body = pygame.Rect(x, y + 9, 20, 17)
        pygame.draw.arc(surface, colors.MUTED, shackle, 0, 3.14, 3)
        pygame.draw.rect(
            surface, colors.MUTED, body, border_radius=3
        )

    def _draw_details(self, surface):
        x = self.details_panel.x + 38
        y = self.details_panel.y + 42

        label = self.small_font.render(
            "ВЫБРАНО", False, colors.ACCENT
        )
        surface.blit(label, (x, y))

        heading = self.heading_font.render(
            f"УРОВЕНЬ {self.selected_level:02}",
            False, colors.TEXT,
        )
        surface.blit(heading, (x, y + 54))

        pygame.draw.line(
            surface, colors.CARD_BORDER,
            (x, y + 112),
            (self.details_panel.right - 38, y + 112),
            2,
        )

        level = LEVELS.get((self.selected_world, self.selected_level))
        result = self.game.save.get_result(self.selected_world, self.selected_level)

        if level is not None:
            lines = level["select_lines"]
            status = "ТЕСТЫ ПРОЙДЕНЫ" if result is not None else "ГОТОВ К ПРОВЕРКЕ"
            status_color = colors.GREEN
        else:
            lines = [
                "Уровень пока",
                "недоступен.",
                "",
                "Сначала пройди",
                "предыдущие",
                "испытания.",
            ]
            status = "ЗАКРЫТ"
            status_color = colors.MUTED

        for index, line in enumerate(lines):
            text = self.body_font.render(
                line, False, colors.TEXT_SOFT
            )
            surface.blit(text, (x, y + 155 + index * 39))

        status_text = self.body_font.render(status, False, status_color)
        surface.blit(status_text, (x, y + 440))

        if result is not None:
            draw_stars(surface, (self.details_panel.centerx, y + 505), result.get("stars", 1), size=16, gap=10)
        self.start_button.draw(surface)