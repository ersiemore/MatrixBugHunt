import io
import keyword
import tokenize

import pygame


class CodeEditor:
    BUILTINS = {"print", "len", "range", "int", "str", "bool", "abs", "min", "max", "round", "door"}
    GUTTER_WIDTH = 56
    UNDO_LIMIT = 40

    def __init__(self, rect, font, colors, initial_code, line_height=32):
        self.rect = pygame.Rect(rect)
        self.font = font
        self.colors = colors
        self.line_height = line_height
        self.lines = initial_code.split("\n") or [""]
        self.cursor_line = 0
        self.cursor_column = 0
        self.selected_all = False
        self.undo_stack = []
        self.scroll = 0
        self.modified = False
        self.space_width = self.font.size("n")[0]

        self.text_area = pygame.Rect(
            self.rect.left + self.GUTTER_WIDTH,
            self.rect.top,
            self.rect.width - self.GUTTER_WIDTH,
            self.rect.height,
        )
        self.visible_line_count = max(1, self.rect.height // self.line_height)
        self.token_colors = {}
        self._refresh_tokens()

    @property
    def text(self):
        return "\n".join(self.lines)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self._place_cursor(event.pos)
            return

        if event.type == pygame.MOUSEWHEEL:
            self.scroll -= event.y
            self._clamp_scroll()
            return

        if event.type == pygame.TEXTINPUT:
            self._insert_text(event.text)
        elif event.type == pygame.KEYDOWN:
            self._handle_key(event)

    def _handle_key(self, event):
        key = event.key
        control = bool(event.mod & pygame.KMOD_CTRL)

        if control and key == pygame.K_a:
            self.selected_all = True
        elif control and key == pygame.K_z:
            self._undo()
        elif key == pygame.K_BACKSPACE:
            self._backspace()
        elif key == pygame.K_DELETE:
            self._delete_forward()
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self._insert_new_line()
        elif key == pygame.K_TAB:
            self._insert_text("    ")
        elif key == pygame.K_LEFT:
            self._move_cursor(-1, 0)
        elif key == pygame.K_RIGHT:
            self._move_cursor(1, 0)
        elif key == pygame.K_UP:
            self._move_cursor(0, -1)
        elif key == pygame.K_DOWN:
            self._move_cursor(0, 1)
        elif key == pygame.K_HOME:
            self.selected_all = False
            self.cursor_column = 0
        elif key == pygame.K_END:
            self.selected_all = False
            self.cursor_column = len(self.lines[self.cursor_line])

    def _insert_new_line(self):
        if self.selected_all:
            self._insert_text("\n")
            return

        line_before_cursor = self.lines[self.cursor_line][:self.cursor_column]
        stripped = line_before_cursor.lstrip(" ")
        indentation = " " * (len(line_before_cursor) - len(stripped))
        if line_before_cursor.rstrip().endswith(":"):
            indentation += "    "
        self._insert_text("\n" + indentation)

    def _save_undo(self):
        self.undo_stack.append((self.lines[:], self.cursor_line, self.cursor_column))
        if len(self.undo_stack) > self.UNDO_LIMIT:
            self.undo_stack.pop(0)

    def _undo(self):
        if not self.undo_stack:
            return
        self.lines, self.cursor_line, self.cursor_column = self.undo_stack.pop()
        self._after_edit()

    def _insert_text(self, text):
        if not text:
            return

        self._save_undo()
        if self.selected_all:
            self.lines = [""]
            self.cursor_line = 0
            self.cursor_column = 0

        text = text.replace("\r", "").replace("\t", "    ")
        current_line = self.lines[self.cursor_line]
        before = current_line[:self.cursor_column]
        after = current_line[self.cursor_column:]
        parts = text.split("\n")

        if len(parts) == 1:
            self.lines[self.cursor_line] = before + parts[0] + after
            self.cursor_column += len(parts[0])
        else:
            replacement = [before + parts[0]] + parts[1:-1] + [parts[-1] + after]
            self.lines[self.cursor_line:self.cursor_line + 1] = replacement
            self.cursor_line += len(replacement) - 1
            self.cursor_column = len(parts[-1])

        self._after_edit()

    def _backspace(self):
        if self.selected_all:
            self._clear_all()
            return
        if self.cursor_column == 0 and self.cursor_line == 0:
            return

        self._save_undo()
        line = self.lines[self.cursor_line]
        if self.cursor_column > 0:
            before = line[:self.cursor_column]
            remove_count = 1
            if before.endswith("    ") and before.strip() == "":
                remove_count = 4
            self.lines[self.cursor_line] = line[:self.cursor_column - remove_count] + line[self.cursor_column:]
            self.cursor_column -= remove_count
        else:
            previous_line = self.lines[self.cursor_line - 1]
            self.cursor_column = len(previous_line)
            self.lines[self.cursor_line - 1] = previous_line + line
            del self.lines[self.cursor_line]
            self.cursor_line -= 1

        self._after_edit()

    def _delete_forward(self):
        if self.selected_all:
            self._clear_all()
            return

        line = self.lines[self.cursor_line]
        is_last_line = self.cursor_line == len(self.lines) - 1
        if self.cursor_column == len(line) and is_last_line:
            return

        self._save_undo()
        if self.cursor_column < len(line):
            self.lines[self.cursor_line] = line[:self.cursor_column] + line[self.cursor_column + 1:]
        else:
            self.lines[self.cursor_line] += self.lines[self.cursor_line + 1]
            del self.lines[self.cursor_line + 1]

        self._after_edit()

    def _clear_all(self):
        self._save_undo()
        self.lines = [""]
        self.cursor_line = 0
        self.cursor_column = 0
        self._after_edit()

    def _move_cursor(self, delta_column, delta_line):
        self.selected_all = False

        if delta_line:
            self.cursor_line = max(0, min(self.cursor_line + delta_line, len(self.lines) - 1))
            self.cursor_column = min(self.cursor_column, len(self.lines[self.cursor_line]))
        elif delta_column < 0:
            if self.cursor_column > 0:
                self.cursor_column -= 1
            elif self.cursor_line > 0:
                self.cursor_line -= 1
                self.cursor_column = len(self.lines[self.cursor_line])
        elif delta_column > 0:
            if self.cursor_column < len(self.lines[self.cursor_line]):
                self.cursor_column += 1
            elif self.cursor_line < len(self.lines) - 1:
                self.cursor_line += 1
                self.cursor_column = 0

        self._ensure_cursor_visible()

    def _place_cursor(self, mouse_position):
        self.selected_all = False
        visible_line = (mouse_position[1] - self.text_area.top) // self.line_height
        self.cursor_line = max(0, min(self.scroll + visible_line, len(self.lines) - 1))

        relative_x = max(0, mouse_position[0] - self.text_area.left)
        line = self.lines[self.cursor_line]
        self.cursor_column = len(line)
        for index in range(len(line)):
            middle_of_char = self.measure(line[:index]) + self.measure(line[index]) // 2
            if middle_of_char >= relative_x:
                self.cursor_column = index
                break

    def _after_edit(self):
        self.selected_all = False
        self.modified = True
        self._refresh_tokens()
        self._ensure_cursor_visible()

    def _ensure_cursor_visible(self):
        if self.cursor_line < self.scroll:
            self.scroll = self.cursor_line
        elif self.cursor_line >= self.scroll + self.visible_line_count:
            self.scroll = self.cursor_line - self.visible_line_count + 1
        self._clamp_scroll()

    def _clamp_scroll(self):
        maximum = max(0, len(self.lines) - self.visible_line_count)
        self.scroll = max(0, min(self.scroll, maximum))

    def _refresh_tokens(self):
        self.token_colors = {}
        try:
            tokens = tokenize.generate_tokens(io.StringIO(self.text).readline)
            for item in tokens:
                if item.start[0] != item.end[0]:
                    continue
                color = self._color_for_token(item)
                if color is not None:
                    line_number = item.start[0] - 1
                    self.token_colors.setdefault(line_number, []).append((item.start[1], item.end[1], color))
        except (tokenize.TokenError, IndentationError, SyntaxError):
            pass

    def _color_for_token(self, item):
        if item.type == tokenize.COMMENT:
            return self.colors["comment"]
        if item.type == tokenize.STRING:
            return self.colors["string"]
        if item.type == tokenize.NUMBER:
            return self.colors["number"]
        if item.type == tokenize.NAME:
            if item.string in ("True", "False", "None"):
                return self.colors["number"]
            if item.string in keyword.kwlist:
                return self.colors["keyword"]
            if item.string in self.BUILTINS:
                return self.colors["builtin"]
        return None

    def draw(self, surface):
        first_line = self.scroll
        last_line = min(len(self.lines), first_line + self.visible_line_count)
        previous_clip = surface.get_clip()
        surface.set_clip(self.rect)

        for line_number in range(first_line, last_line):
            y = self.text_area.top + (line_number - first_line) * self.line_height

            if self.selected_all:
                pygame.draw.rect(surface, self.colors["selection"], (self.text_area.left, y, self.text_area.width, self.line_height))

            number = self.font.render(str(line_number + 1), False, self.colors["line_number"])
            surface.blit(number, (self.rect.left + self.GUTTER_WIDTH - 20 - number.get_width(), y))
            self._draw_highlighted_line(surface, self.lines[line_number], line_number, self.text_area.left, y)

        self._draw_cursor(surface, first_line)
        surface.set_clip(previous_clip)

    def _draw_cursor(self, surface, first_line):
        if self.selected_all or pygame.time.get_ticks() % 1000 >= 530:
            return
        if not first_line <= self.cursor_line < first_line + self.visible_line_count:
            return

        line = self.lines[self.cursor_line]
        x = self.text_area.left + self.measure(line[:self.cursor_column])
        y = self.text_area.top + (self.cursor_line - first_line) * self.line_height
        char = line[self.cursor_column] if self.cursor_column < len(line) else " "
        width = max(self.measure(char), 12)

        pygame.draw.rect(surface, self.colors["cursor"], (x, y + 2, width, self.line_height - 4))
        if char != " ":
            surface.blit(self.font.render(char, False, self.colors["window"]), (x, y))

    def _draw_highlighted_line(self, surface, line, line_number, x, y):
        current_column = 0
        current_x = x

        for start, end, color in self.token_colors.get(line_number, []):
            if start < current_column:
                continue
            current_x = self._draw_text_part(surface, line[current_column:start], self.colors["text"], current_x, y)
            current_x = self._draw_text_part(surface, line[start:end], color, current_x, y)
            current_column = end

        self._draw_text_part(surface, line[current_column:], self.colors["text"], current_x, y)

    def measure(self, text):
        width = 0
        for word in text.split(" "):
            if word:
                width += self.font.size(word)[0]
        return width + text.count(" ") * self.space_width

    def _draw_text_part(self, surface, text, color, x, y):
        words = text.split(" ")
        for index, word in enumerate(words):
            if word:
                surface.blit(self.font.render(word, False, color), (x, y))
                x += self.font.size(word)[0]
            if index < len(words) - 1:
                x += self.space_width
        return x
