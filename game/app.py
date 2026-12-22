import pygame

from game.asset_manager import AssetManager
from game.audio_manager import AudioManager
from game.save_manager import SaveManager
from game.scenes.menu_scene import MenuScene
from game.settings import Settings


class Game:
    def __init__(self):
        pygame.mixer.pre_init(44100, -16, 2, 512)
        pygame.init()

        self.settings = Settings()
        self.assets = AssetManager()
        self.save = SaveManager()
        self.fullscreen = self.settings.fullscreen and self.save.data.get("settings", {}).get("fullscreen", True)
        self._set_window_icon()
        self._create_window()
        pygame.key.stop_text_input()

        self.audio = AudioManager(self.assets, self.save)
        self.clock = pygame.time.Clock()
        self.running = True
        self.scene = MenuScene(self)
        self.scene.on_enter()

    def _set_window_icon(self):
        icon_path = self.assets.asset_path("ui/icon.png")
        if icon_path.exists():
            pygame.display.set_icon(pygame.image.load(str(icon_path)))

    def _create_window(self):
        flags = pygame.SCALED

        if self.fullscreen:
            flags |= pygame.FULLSCREEN
        else:
            flags |= pygame.RESIZABLE

        self.screen = pygame.display.set_mode(
            (self.settings.width, self.settings.height),
            flags,
        )
        pygame.display.set_caption(self.settings.window_title)

    def change_scene(self, scene):
        self.scene.on_exit()
        self.scene = scene
        self.scene.on_enter()

    def toggle_fullscreen(self):
        pygame.display.toggle_fullscreen()
        self.fullscreen = not self.fullscreen
        self.save.data.setdefault("settings", {})["fullscreen"] = self.fullscreen
        self.save.save()

    def run(self):
        while self.running:
            delta_time = self.clock.tick(self.settings.fps) / 1000
            delta_time = min(delta_time, self.settings.max_delta_time)

            self._handle_events()

            if not self.running:
                break

            self.scene.update(delta_time)
            self._draw_frame()

        self._close_game()

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                break

            self.scene.handle_event(event)

    def _draw_frame(self):
        self.scene.draw(self.screen)
        pygame.display.flip()

    def _close_game(self):
        pygame.key.stop_text_input()
        pygame.quit()
