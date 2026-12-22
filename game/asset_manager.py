import os
from pathlib import Path
import pygame


class GameFont(pygame.font.Font):
    def __init__(self, path, size, smooth):
        super().__init__(path, size)
        self.smooth = smooth

    def render(self, text, antialias, color, background=None):
        if background is None:
            return super().render(text, self.smooth, color)
        return super().render(text, self.smooth, color, background)


class AssetManager:
    UI_FONT = ("fonts/PixCyrillic.ttf", False)
    CODE_FONT = ("fonts/JetBrainsMono.ttf", True)

    def __init__(self):
        self.project_root = Path(__file__).resolve().parents[1]
        self._images = {}
        self._fonts = {}

    def asset_path(self, relative_path):
        return self.project_root / "assets" / relative_path

    def load_image(self, relative_path, size=None, alpha=True):
        size_key = tuple(size) if size is not None else None
        key = (relative_path, size_key, alpha)

        if key not in self._images:
            path = self.asset_path(relative_path)
            if not path.exists():
                raise FileNotFoundError(f"Не найден файл ассета: {path}")

            image = pygame.image.load(str(path))

            if alpha:
                image = image.convert_alpha()
            else:
                image = image.convert()

            if size_key is not None:
                image = pygame.transform.scale(image, size_key)

            self._images[key] = image

        return self._images[key]

    def load_frames(self, folder, size=None):
        path = self.asset_path(folder)
        if not path.exists():
            raise FileNotFoundError(f"Не найдена папка с кадрами: {path}")

        names = sorted(name for name in os.listdir(path) if name.endswith(".png"))
        return [self.load_image(f"{folder}/{name}", size=size) for name in names]

    def load_font(self, relative_path, size, smooth=False):
        key = (relative_path, size, smooth)

        if key not in self._fonts:
            path = self.asset_path(relative_path)
            if not path.exists():
                raise FileNotFoundError(f"Не найден шрифт: {path}")
            self._fonts[key] = GameFont(str(path), size, smooth)

        return self._fonts[key]

    def font(self, size, bold=False):
        path, smooth = self.UI_FONT
        return self.load_font(path, size, smooth)

    def code_font(self, size):
        path, smooth = self.CODE_FONT
        return self.load_font(path, size, smooth)
