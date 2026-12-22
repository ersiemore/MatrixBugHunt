import random

import pygame

from game.entities.cat import Cat
from game.entities.door import Door
from game.entities.laptop import Laptop
from game.entities.static_object import StaticObject
from game.entities.toy_shelf import ToyShelf
from game.scenes.base_scene import BaseScene
from game.ui import colors
from game.ui.image_button import ImageButton
from game.ui.panels import draw_panel, draw_shade, draw_stars
from game.ui.pause_menu import PauseMenu
from game.ui.terminal import TerminalUI


class LevelScene(BaseScene):
    DOOR_ERROR_TIME = 2.8
    SHAKE_TIME = 0.25

    def __init__(self, game, level):
        super().__init__(game)
        self.level = level
        self.assets = game.assets
        self.audio = game.audio
        self.screen_rect = pygame.Rect(0, 0, game.settings.width, game.settings.height)
        self.background = self.assets.load_image(level["background"], alpha=False)

        self.shelf = ToyShelf(self.assets, level["shelf_position"], level["shelf_size"])
        self.desk = StaticObject(self.assets, level["desk_image"], level["desk_position"], level["desk_size"])
        self.door = Door(self.assets, level["door_position"], level["door_size"])
        self.door_scanner_rect = pygame.Rect(level["door_scanner_rect"])
        self.bed = StaticObject(self.assets, "room/cat_bed.png", level["bed_position"], level["bed_size"])
        self.bed.sort_y = level["shelf_position"][1] + 1
        self.bed_rect = pygame.Rect(level["bed_rect"])

        laptop_position = (level["desk_position"][0], self.desk.visible_top)
        self.laptop = Laptop(
            self.assets,
            laptop_position,
            level["laptop_size"],
            level["laptop_interaction_rect"],
            depth_y=self.desk.sort_y,
        )
        self.player = Cat(self.assets, level["player_start"], level["movement_bounds"])
        self.static_blockers = [pygame.Rect(rect) for rect in level["blockers"]]
        self.world_objects = [self.shelf, self.bed, self.door, self.desk, self.laptop, self.player]

        self.title_font = self.assets.font(32, bold=True)
        self.body_font = self.assets.font(24)
        self.small_font = self.assets.font(16)
        self.big_font = self.assets.font(48, bold=True)

        self.hud_panel = pygame.Rect(40, 32, 720, 120)
        self.terminal = TerminalUI(
            self.assets,
            self.audio,
            level["puzzle"],
            self.on_tests_passed,
            (game.settings.width, game.settings.height),
        )
        self.pause_menu = PauseMenu(self.assets, self.audio, self.on_resume, self.restart, self.back_to_levels)

        self.code_solved = False
        self.level_completed = False
        self.elapsed_time = 0.0
        self.door_error_timer = 0.0
        self.shake_timer = 0.0
        self.result = None

        normal = self.assets.load_image("menu/button_normal.png")
        hover = self.assets.load_image("menu/button_hover.png")
        self.complete_buttons = [
            ImageButton(normal, hover, "ЗАНОВО", self.body_font, (580, 700, 360, 102), on_click=self.restart, audio=self.audio),
            ImageButton(normal, hover, "К УРОВНЯМ", self.body_font, (980, 700, 360, 102), on_click=self.back_to_levels, audio=self.audio, click_sound="ui/back"),
        ]

    def on_tests_passed(self):
        self.code_solved = True
        self.laptop.set_mode("success")

    def on_enter(self):
        self.audio.stop_music()
        self.audio.play_loop("ambient/server_room")

    def on_exit(self):
        self.audio.stop_loop()

    def on_resume(self):
        pass

    def restart(self):
        self.game.change_scene(LevelScene(self.game, self.level))

    def back_to_levels(self):
        from game.scenes.level_select_scene import LevelSelectScene

        self.game.change_scene(LevelSelectScene(self.game))

    def handle_event(self, event):
        if self.pause_menu.is_open:
            self.pause_menu.handle_event(event)
            return

        if self.terminal.is_open:
            self.terminal.handle_event(event)
            return

        if self.level_completed:
            for button in self.complete_buttons:
                if button.handle_event(event):
                    return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.back_to_levels()
            return

        if event.type != pygame.KEYDOWN:
            return

        if event.key == pygame.K_ESCAPE:
            self.pause_menu.open()
        elif event.key == pygame.K_e and not self.player.is_busy:
            if self.player.is_sleeping:
                self.player.wake_up()
            else:
                self._interact_with_nearby_object()

    def _interact_with_nearby_object(self):
        if self._player_is_near_door() and self.door.state == "closed":
            self.player.play_action("reach", on_finished=self._on_paw_scanned)
        elif self.laptop.can_interact(self.player.hitbox):
            self.player.wake_up()
            self.terminal.open()
        elif self._player_is_near_bed():
            self.player.go_to_sleep((self.bed.rect.centerx, self.bed.rect.bottom - 15))

    def _player_is_near_bed(self):
        return self.bed_rect.collidepoint(self.player.hitbox.midbottom)

    def _player_is_near_door(self):
        return self.door_scanner_rect.collidepoint(self.player.hitbox.midbottom)

    def _on_paw_scanned(self):
        if self.code_solved:
            self.player.locked = True
            self.audio.play("door/card_accepted")
            self.audio.play("door/open")
            self.door.open(on_opened=self._on_door_opened)
        else:
            self.audio.play("door/card_denied")
            self.door_error_timer = self.DOOR_ERROR_TIME
            self.shake_timer = self.SHAKE_TIME
            self.player.play_action("fail")

    def _on_door_opened(self):
        self.player.play_action("success", on_finished=self._finish_level)

    def _finish_level(self):
        self.player.locked = True
        self.level_completed = True
        self.audio.play("level/complete")

        stars = 1
        if self.terminal.hints_used == 0:
            stars += 1
        if self.terminal.failed_runs == 0:
            stars += 1

        self.result = {
            "stars": stars,
            "time": round(self.elapsed_time, 1),
            "runs": self.terminal.run_count,
            "hints": self.terminal.hints_used,
        }
        self.game.save.complete_level(self.level["world"], self.level["number"], self.result)

    def update(self, delta_time):
        if self.pause_menu.is_open:
            return

        self.door_error_timer = max(0.0, self.door_error_timer - delta_time)
        self.shake_timer = max(0.0, self.shake_timer - delta_time)

        for world_object in (self.shelf, self.door, self.laptop):
            world_object.update(delta_time)

        if self.level_completed:
            return

        self.elapsed_time += delta_time
        if self.terminal.is_open:
            return

        keys = pygame.key.get_pressed()
        self.player.update(delta_time, keys, self.static_blockers)

    def draw(self, surface):
        offset = (0, 0)
        if self.shake_timer > 0:
            offset = (random.randint(-5, 5), random.randint(-3, 3))

        surface.fill((14, 8, 24))
        surface.blit(self.background, offset)
        for world_object in sorted(self.world_objects, key=lambda item: item.sort_y):
            world_object.draw(surface, offset)

        self._draw_hud(surface)

        if not self.level_completed and not self.player.is_busy and not self.player.locked:
            self._draw_nearby_interaction_prompt(surface)

        if self.door_error_timer > 0:
            self._draw_door_error(surface)

        if self.level_completed:
            self._draw_complete(surface)

        self.terminal.draw(surface)

        if self.pause_menu.is_open:
            self.pause_menu.draw(surface)

    def _draw_hud(self, surface):
        draw_panel(surface, self.hud_panel, colors.PANEL, colors.PANEL_BORDER)

        title = self.title_font.render(
            f"МИР {self.level['world']}  /  УРОВЕНЬ {self.level['number']:02}",
            False,
            colors.ACCENT,
        )
        surface.blit(title, (self.hud_panel.x + 24, self.hud_panel.y + 18))

        objective_key = "objective_after" if self.code_solved else "objective_before"
        objective = self.body_font.render(self.level[objective_key], False, colors.TEXT)
        surface.blit(objective, (self.hud_panel.x + 24, self.hud_panel.y + 70))

        pause_hint = self.small_font.render("ESC - пауза", False, colors.MUTED)
        surface.blit(pause_hint, pause_hint.get_rect(topright=(self.screen_rect.right - 40, 40)))

    def _draw_nearby_interaction_prompt(self, surface):
        if self.player.is_sleeping:
            self._draw_interaction_prompt(surface, "E - РАЗБУДИТЬ")
        elif self._player_is_near_door() and self.door.state == "closed":
            self._draw_interaction_prompt(surface, "E - ПРИЛОЖИТЬ ЛАПУ")
        elif self.laptop.can_interact(self.player.hitbox):
            self._draw_interaction_prompt(surface, "E - ОТКРЫТЬ ТЕРМИНАЛ")
        elif self._player_is_near_bed():
            self._draw_interaction_prompt(surface, "E - ПОСПАТЬ")

    def _draw_interaction_prompt(self, surface, text):
        rendered = self.body_font.render(text, False, colors.TEXT)
        prompt_rect = pygame.Rect(0, 0, rendered.get_width() + 48, 56)
        prompt_rect.centerx = self.player.hitbox.centerx
        prompt_rect.bottom = self.player.sprite_rect.top + 40
        prompt_rect.clamp_ip(self.screen_rect)

        draw_panel(surface, prompt_rect, colors.PANEL, colors.PANEL_BORDER, border_radius=12)
        surface.blit(rendered, rendered.get_rect(center=prompt_rect.center))

    def _draw_door_error(self, surface):
        panel_rect = pygame.Rect(0, 0, 860, 100)
        panel_rect.center = (960, 220)
        draw_panel(surface, panel_rect, colors.RED_PANEL, colors.RED, border_radius=12)

        title = self.body_font.render("ОШИБКА: ЛАПА НЕ ПРИНЯТА", False, colors.RED)
        hint = self.small_font.render("Сканер не пускает Матрикса. Сначала найди баг в коде у ноутбука.", False, colors.TEXT_SOFT)
        surface.blit(title, title.get_rect(center=(960, panel_rect.y + 34)))
        surface.blit(hint, hint.get_rect(center=(960, panel_rect.y + 72)))

    def _draw_complete(self, surface):
        draw_shade(surface, colors.SHADE)
        panel_rect = pygame.Rect(560, 240, 800, 600)
        draw_panel(surface, panel_rect, colors.PANEL_SOLID, colors.PANEL_BORDER, border_radius=20, border_width=3)

        title = self.big_font.render("УРОВЕНЬ ПРОЙДЕН", False, colors.GREEN)
        surface.blit(title, title.get_rect(center=(960, 320)))
        draw_stars(surface, (960, 410), self.result["stars"], size=30, gap=18)

        minutes = int(self.result["time"]) // 60
        seconds = int(self.result["time"]) % 60
        lines = [
            f"Время: {minutes}:{seconds:02}",
            f"Запусков тестов: {self.result['runs']}",
            f"Подсказок: {self.result['hints']}",
        ]
        for index, line in enumerate(lines):
            rendered = self.body_font.render(line, False, colors.TEXT)
            surface.blit(rendered, rendered.get_rect(center=(960, 500 + index * 44)))

        tip = self.small_font.render("Звёзды: пройти уровень / без подсказок / тесты с первого запуска", False, colors.MUTED)
        surface.blit(tip, tip.get_rect(center=(960, 650)))

        for button in self.complete_buttons:
            button.draw(surface)
