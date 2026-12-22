import random

import pygame


class AudioManager:
    SOUND_VOLUMES = {
        "ui/hover": 0.35,
        "ui/click": 0.7,
        "ui/back": 0.7,
        "terminal/key_1": 0.35,
        "terminal/key_2": 0.35,
        "terminal/key_3": 0.35,
        "ambient/server_room": 0.5,
    }

    def __init__(self, assets, save):
        self.assets = assets
        self.save = save
        self.sounds = {}
        self.current_music = None
        self.loop_channel = None
        self.enabled = pygame.mixer.get_init() is not None

        settings = save.data.setdefault("settings", {})
        self.music_volume = settings.get("music_volume", 0.5)
        self.sound_volume = settings.get("sound_volume", 0.8)

        if self.enabled:
            pygame.mixer.set_num_channels(16)
            self.loop_channel = pygame.mixer.Channel(15)
            pygame.mixer.set_reserved(1)

    def _sound_path(self, name):
        return self.assets.asset_path(f"sounds/{name}.ogg")

    def _get_sound(self, name):
        if name not in self.sounds:
            path = self._sound_path(name)
            if not path.exists():
                self.sounds[name] = None
            else:
                self.sounds[name] = pygame.mixer.Sound(str(path))
        return self.sounds[name]

    def play(self, name):
        if not self.enabled:
            return
        sound = self._get_sound(name)
        if sound is None:
            return
        sound.set_volume(self.sound_volume * self.SOUND_VOLUMES.get(name, 1.0))
        sound.play()

    def play_key(self):
        self.play(f"terminal/key_{random.randint(1, 3)}")

    def play_music(self, name, fade_ms=800):
        if not self.enabled or self.current_music == name:
            return
        path = self._sound_path(name)
        if not path.exists():
            return
        pygame.mixer.music.load(str(path))
        pygame.mixer.music.set_volume(self.music_volume)
        pygame.mixer.music.play(-1, fade_ms=fade_ms)
        self.current_music = name

    def stop_music(self, fade_ms=600):
        if not self.enabled:
            return
        pygame.mixer.music.fadeout(fade_ms)
        self.current_music = None

    def play_loop(self, name):
        if not self.enabled:
            return
        sound = self._get_sound(name)
        if sound is None:
            return
        sound.set_volume(self.sound_volume * self.SOUND_VOLUMES.get(name, 1.0))
        self.loop_channel.play(sound, loops=-1, fade_ms=800)

    def stop_loop(self, fade_ms=500):
        if self.enabled:
            self.loop_channel.unpause()
            self.loop_channel.fadeout(fade_ms)

    def pause_loop(self):
        if self.enabled:
            self.loop_channel.pause()

    def resume_loop(self):
        if self.enabled:
            self.loop_channel.unpause()

    def change_volume(self, kind, step):
        if kind == "music":
            self.music_volume = round(max(0.0, min(1.0, self.music_volume + step)), 1)
            if self.enabled:
                pygame.mixer.music.set_volume(self.music_volume)
        else:
            self.sound_volume = round(max(0.0, min(1.0, self.sound_volume + step)), 1)
            self.play("ui/click")

        settings = self.save.data.setdefault("settings", {})
        settings["music_volume"] = self.music_volume
        settings["sound_volume"] = self.sound_volume
        self.save.save()
