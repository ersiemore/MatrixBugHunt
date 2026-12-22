import pygame

from game.logic.code_runner import CodeRunner
from game.ui.code_editor import CodeEditor
from game.ui.panels import draw_shade


class TerminalUI:
    COLORS = {
        "window": (30, 22, 44),
        "title_text": (255, 236, 200),
        "text": (240, 232, 220),
        "muted": (160, 140, 170),
        "user": (242, 138, 178),
        "path": (110, 220, 210),
        "yellow": (250, 210, 90),
        "red": (240, 110, 110),
        "green": (140, 225, 130),
        "bar": (242, 166, 90),
        "bar_text": (40, 24, 30),
        "keyword": (200, 150, 255),
        "string": (160, 225, 150),
        "number": (250, 170, 100),
        "comment": (130, 115, 145),
        "builtin": (110, 210, 230),
        "selection": (70, 46, 92),
        "line_number": (120, 100, 130),
        "cursor": (255, 211, 138),
    }
    USER = "qa@matrix"
    FOLDER = "~/tests"
    LINE_HEIGHT = 32
    PADDING = 24
    TITLE_HEIGHT = 51
    EARS_HEIGHT = 66
    EDITOR_LINES = 9
    OUTPUT_LIMIT = 200
    PAW_FRAME_TIME = 35

    def __init__(self, assets, audio, puzzle, on_success, screen_size=(1920, 1080)):
        self.audio = audio
        self.puzzle = puzzle
        self.on_success = on_success
        self.is_open = False
        self.passed = False
        self.run_count = 0
        self.failed_runs = 0
        self.hints_used = 0
        self.ignore_text_input = False
        self.runner = CodeRunner()

        self.font = assets.code_font(22)

        width, height = screen_size
        self.frame = assets.load_image("ui/terminal_frame.png")
        self.window_rect = pygame.Rect(0, 0, self.frame.get_width(), self.frame.get_height() - self.EARS_HEIGHT)
        self.window_rect.center = (width // 2, height // 2 + self.EARS_HEIGHT // 2)
        self.title_rect = pygame.Rect(self.window_rect.x, self.window_rect.y, self.window_rect.width, self.TITLE_HEIGHT)
        self.close_normal = assets.load_image("ui/close_normal.png")
        self.close_hover = assets.load_image("ui/close_hover.png")
        self.paws = [assets.load_frames("paws/left"), assets.load_frames("paws/right")]
        self.paw_centers = [130, width - 130]
        self.paw_pressed_at = [-10000, -10000]
        self.next_paw = 0
        self.screen_height = height
        self.close_rect = self.close_normal.get_rect(midright=(self.title_rect.right - 15, self.title_rect.centery - 3))

        self.content_left = self.window_rect.x + self.PADDING
        self.content_width = self.window_rect.width - self.PADDING * 2
        self.header_lines = self._build_header_lines()

        top = self.title_rect.bottom + self.PADDING // 2
        self.header_top = top
        self.nano_bar_rect = pygame.Rect(self.content_left, top + len(self.header_lines) * self.LINE_HEIGHT, self.content_width, self.LINE_HEIGHT)
        editor_rect = pygame.Rect(self.content_left, self.nano_bar_rect.bottom + 8, self.content_width, self.EDITOR_LINES * self.LINE_HEIGHT)
        self.shortcut_rect = pygame.Rect(self.content_left, editor_rect.bottom + 8, self.content_width, self.LINE_HEIGHT)
        self.output_rect = pygame.Rect(
            self.content_left,
            self.shortcut_rect.bottom + 16,
            self.content_width,
            self.window_rect.bottom - self.PADDING // 2 - self.shortcut_rect.bottom - 16,
        )
        self.output_visible_lines = max(1, self.output_rect.height // self.LINE_HEIGHT)

        self.editor = CodeEditor(editor_rect, self.font, self.COLORS, puzzle["starter_code"], self.LINE_HEIGHT)
        self.output_lines = []
        self.output_scroll = 0

    def _build_header_lines(self):
        lines = [self._prompt_line("cat bug_report.txt")]
        for text, color_name in self.puzzle["report"]:
            lines.append([(text, color_name)])
        lines.append([])
        lines.append(self._prompt_line(f"nano {self.puzzle['file_name']}"))
        return lines

    def _prompt_line(self, command):
        return [
            (self.USER, "user"),
            (":", "text"),
            (self.FOLDER, "path"),
            ("$ ", "text"),
            (command, "text"),
        ]

    def open(self):
        self.is_open = True
        self.audio.play("terminal/open")
        self.ignore_text_input = True
        pygame.key.start_text_input()
        pygame.key.set_text_input_rect(self.editor.rect)

    def close(self):
        self.is_open = False
        self.audio.play("terminal/close")
        pygame.key.stop_text_input()

    def handle_event(self, event):
        if not self.is_open:
            return

        if event.type == pygame.KEYUP:
            self.ignore_text_input = False
            return

        if event.type == pygame.TEXTINPUT:
            if self.ignore_text_input:
                return
            self.audio.play_key()
            self.press_paw()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.close_rect.collidepoint(event.pos):
                self.close()
            else:
                self.editor.handle_event(event)
            return

        if event.type == pygame.MOUSEWHEEL:
            if self.output_rect.collidepoint(pygame.mouse.get_pos()):
                self.output_scroll -= event.y
                self._clamp_output_scroll()
            else:
                self.editor.handle_event(event)
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.close()
                return
            if event.key == pygame.K_F5 or (
                event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and event.mod & pygame.KMOD_CTRL
            ):
                self.press_paw()
                self.run_tests()
                return
            if event.key == pygame.K_F1:
                self.press_paw()
                self.show_hint()
                return
            if event.key in (pygame.K_BACKSPACE, pygame.K_DELETE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_TAB):
                self.audio.play_key()
            self.press_paw()

        self.editor.handle_event(event)

    def press_paw(self):
        self.paw_pressed_at[self.next_paw] = pygame.time.get_ticks()
        self.next_paw = 1 - self.next_paw

    def _add_output(self, parts):
        if isinstance(parts, str):
            parts = [(parts, "text")]
        self.output_lines.append(parts)

    def _add_wrapped(self, text, color_name, indent=""):
        line = indent
        for word in text.split(" "):
            candidate = line + word if line == indent else line + " " + word
            if self.font.size(candidate)[0] > self.content_width and line != indent:
                self._add_output([(line, color_name)])
                line = indent + word
            else:
                line = candidate
        self._add_output([(line, color_name)])

    def show_hint(self):
        hints = self.puzzle["hints"]
        self.audio.play("terminal/hint")
        self._add_output(self._prompt_line("hint"))

        if self.hints_used < len(hints):
            self.hints_used += 1
        text = f"Подсказка {self.hints_used}/{len(hints)}: {hints[self.hints_used - 1]}"
        self._add_wrapped(text, "yellow")
        self._finish_output()

    def run_tests(self):
        self.run_count += 1
        source = self.editor.text
        self._add_output(self._prompt_line(f"pytest {self.puzzle['file_name']}"))

        passed_count = 0
        failed_count = 0
        first_output = None
        error_text = ""

        for test in self.puzzle["tests"]:
            result = self.runner.run(source, test["inputs"])
            if first_output is None:
                first_output = result.output

            if result.error:
                error_text = result.error
                self._add_test_line(test["name"], "ERROR", "red")
                failed_count += 1
                break

            problems = self._compare_expected(test["expected"], result.variables)
            if problems:
                self._add_test_line(test["name"], "FAILED", "red")
                for problem in problems:
                    self._add_output([("    " + problem, "muted")])
                failed_count += 1
            else:
                self._add_test_line(test["name"], "PASSED", "green")
                passed_count += 1

        if error_text:
            self._add_wrapped(error_text, "red", indent="    ")

        if first_output:
            self._add_output([("вывод print():", "muted")])
            for line in first_output.splitlines()[:6]:
                self._add_output([("    " + line, "text")])

        self._add_summary(passed_count, failed_count)

        if failed_count == 0 and passed_count > 0:
            self.audio.play("terminal/test_pass")
            self._on_all_passed()
        else:
            self.audio.play("terminal/test_fail")
            self.failed_runs += 1

        self._finish_output()

    def _compare_expected(self, expected, variables):
        problems = []
        for name, expected_value in expected.items():
            actual = variables.get(name, "не задано")
            same_type = type(actual) is type(expected_value)
            if not same_type or actual != expected_value:
                problems.append(f"ожидалось {name} = {expected_value}, получено {actual}")
        return problems

    def _add_test_line(self, name, status, color_name):
        dots = " "
        while self.font.size(name + dots)[0] < 520:
            dots += "."
        self._add_output([(name + dots + " ", "text"), (status, color_name)])

    def _add_summary(self, passed_count, failed_count):
        parts = []
        if failed_count:
            parts.append(f"{failed_count} failed")
        if passed_count:
            parts.append(f"{passed_count} passed")
        color_name = "red" if failed_count else "green"
        self._add_output([("=== " + ", ".join(parts) + " ===", color_name)])

    def _on_all_passed(self):
        self._add_wrapped("Все тесты пройдены. Закрой терминал (Esc) и приложи лапу к сканеру у двери.", "green")
        if not self.passed:
            self.passed = True
            self.on_success()

    def _finish_output(self):
        self._add_output([])
        self.output_lines = self.output_lines[-self.OUTPUT_LIMIT:]
        self.output_scroll = max(0, len(self.output_lines) - self.output_visible_lines)

    def _clamp_output_scroll(self):
        maximum = max(0, len(self.output_lines) - self.output_visible_lines)
        self.output_scroll = max(0, min(self.output_scroll, maximum))

    def draw(self, surface):
        if not self.is_open:
            return

        draw_shade(surface, (10, 6, 20, 170))
        surface.blit(self.frame, (self.window_rect.x, self.window_rect.y - self.EARS_HEIGHT))
        self._draw_title_bar(surface)

        for index, parts in enumerate(self.header_lines):
            self._draw_parts(surface, parts, self.content_left, self.header_top + index * self.LINE_HEIGHT)

        self._draw_nano_bar(surface)
        self.editor.draw(surface)
        self._draw_shortcuts(surface)
        self._draw_output(surface)
        self._draw_paws(surface)

    def _draw_paws(self, surface):
        now = pygame.time.get_ticks()
        for index in range(2):
            frames = self.paws[index]
            frame_index = (now - self.paw_pressed_at[index]) // self.PAW_FRAME_TIME
            if frame_index >= len(frames):
                frame_index = 0
            image = frames[frame_index]
            rect = image.get_rect(midbottom=(self.paw_centers[index], self.screen_height + 60))
            surface.blit(image, rect)

    def _draw_title_bar(self, surface):
        title = self.font.render(f"{self.USER}: {self.FOLDER}", False, self.COLORS["title_text"])
        surface.blit(title, title.get_rect(center=self.title_rect.center))

        if self.close_rect.collidepoint(pygame.mouse.get_pos()):
            surface.blit(self.close_hover, self.close_rect)
        else:
            surface.blit(self.close_normal, self.close_rect)

    def _draw_nano_bar(self, surface):
        pygame.draw.rect(surface, self.COLORS["bar"], self.nano_bar_rect, border_radius=6)
        left = self.font.render("  GNU nano 7.2", False, self.COLORS["bar_text"])
        surface.blit(left, (self.nano_bar_rect.x + 8, self.nano_bar_rect.y))

        name = self.font.render(self.puzzle["file_name"], False, self.COLORS["bar_text"])
        surface.blit(name, name.get_rect(midtop=(self.nano_bar_rect.centerx, self.nano_bar_rect.y)))

        if self.editor.modified:
            modified = self.font.render("Изменён  ", False, self.COLORS["bar_text"])
            surface.blit(modified, modified.get_rect(topright=(self.nano_bar_rect.right - 8, self.nano_bar_rect.y)))

    def _draw_shortcuts(self, surface):
        shortcuts = [("F5", "Запуск тестов"), ("F1", "Подсказка"), ("Ctrl+Z", "Отмена"), ("Esc", "Выход")]
        x = self.shortcut_rect.x
        for key, action in shortcuts:
            key_surface = self.font.render(key, False, self.COLORS["bar_text"])
            key_rect = pygame.Rect(x, self.shortcut_rect.y, key_surface.get_width() + 12, self.LINE_HEIGHT)
            pygame.draw.rect(surface, self.COLORS["bar"], key_rect, border_radius=6)
            surface.blit(key_surface, (x + 6, self.shortcut_rect.y))
            action_surface = self.font.render(action, False, self.COLORS["text"])
            surface.blit(action_surface, (key_rect.right + 10, self.shortcut_rect.y))
            x = key_rect.right + 10 + action_surface.get_width() + 48

    def _draw_output(self, surface):
        previous_clip = surface.get_clip()
        surface.set_clip(self.output_rect)

        visible = self.output_lines[self.output_scroll:self.output_scroll + self.output_visible_lines]
        for index, parts in enumerate(visible):
            self._draw_parts(surface, parts, self.output_rect.x, self.output_rect.y + index * self.LINE_HEIGHT)

        if not self.output_lines:
            prompt = self._prompt_line("")
            self._draw_parts(surface, prompt, self.output_rect.x, self.output_rect.y)

        surface.set_clip(previous_clip)

    def _draw_parts(self, surface, parts, x, y):
        for text, color_name in parts:
            if not text:
                continue
            rendered = self.font.render(text, False, self.COLORS[color_name])
            surface.blit(rendered, (x, y))
            x += rendered.get_width()
