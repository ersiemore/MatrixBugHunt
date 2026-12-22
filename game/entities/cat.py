import math

import pygame


class Cat:
    DIRECTIONS = ("north", "south", "east", "west")
    LOOP_STATES = ("stand", "walk", "idle", "sit_down")
    ACTIONS = {
        "reach": "north",
        "fail": "south",
        "success": "south",
    }
    FRAME_DELAYS = {
        "stand": 0.16,
        "walk": 0.09,
        "idle": 0.2,
        "sit_down": 0.1,
        "sleep": 0.3,
    }
    SOURCE_SCALE = 3
    SPRITE_SIZE = (192, 192)
    FOOT_LINE = 176
    ACTION_FRAME_DELAY = 0.09
    SIT_DELAY = 2.5
    SLEEP_DELAY = 12.0
    frame_cache = {}

    def __init__(self, assets, start_position, movement_bounds):
        self.speed = 330.0
        self.movement_bounds = pygame.Rect(movement_bounds)
        self.position = pygame.Vector2(start_position)

        self.facing = "south"
        self.state = "idle"
        self.frame_index = 0
        self.frame_timer = 0.0
        self.rest_timer = self.SIT_DELAY
        self.sleep_time = 0.0
        self.locked = False

        self.action = None
        self.action_frames = []
        self.on_action_finished = None

        self.animations = {}
        for state in self.LOOP_STATES:
            for direction in self.DIRECTIONS:
                self.animations[(state, direction)] = self._load_frames(assets, f"cat/{state}/{direction}")
        self.sleep_frames = self._load_frames(assets, "cat/sleep/south")

        self.action_animations = {}
        for action, direction in self.ACTIONS.items():
            self.action_animations[action] = self._load_frames(assets, f"cat/{action}/{direction}")

        self.z_images = []
        for name in ("z_small", "z_medium", "z_large"):
            image = assets.load_image(f"effects/zzz/{name}.png")
            self.z_images.append(pygame.transform.scale_by(image, self.SOURCE_SCALE))

        self.image = self.animations[(self.state, self.facing)][0]
        self.sprite_rect = self.image.get_rect()
        self.hitbox = pygame.Rect(0, 0, 70, 28)
        self.shadow = self._create_shadow()
        self._sync_rectangles()

    def _load_frames(self, assets, folder):
        if folder not in Cat.frame_cache:
            frames = []
            for source in assets.load_frames(folder):
                frames.append(self._scale_frame(source))
            Cat.frame_cache[folder] = frames
        return Cat.frame_cache[folder]

    def _scale_frame(self, source):
        scale = self.SOURCE_SCALE
        return pygame.transform.scale(source, (source.get_width() * scale, source.get_height() * scale))

    def _create_shadow(self):
        shadow = pygame.Surface((110, 24), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (10, 4, 20, 90), shadow.get_rect())
        return shadow

    @property
    def is_busy(self):
        return self.action is not None

    @property
    def is_sleeping(self):
        return self.state == "sleep"

    def wake_up(self):
        self.rest_timer = 0.0
        if self.state in ("sleep", "idle", "sit_down"):
            self._set_state("stand")

    def go_to_sleep(self, position):
        self.position.update(position)
        self._clamp_to_room()
        self.rest_timer = self.SLEEP_DELAY
        self._set_state("sleep")
        self._sync_rectangles()

    def play_action(self, action, on_finished=None):
        self.action = action
        self.facing = self.ACTIONS[action]
        self.action_frames = self.action_animations[action]
        self.frame_index = 0
        self.frame_timer = 0.0
        self.on_action_finished = on_finished
        self.image = self.action_frames[0]

    def update(self, delta_time, keys, solid_rects=()):
        if self.action is not None:
            self._update_action(delta_time)
            self._sync_rectangles()
            return

        if self.locked:
            movement = pygame.Vector2(0, 0)
        else:
            movement = self._get_movement(keys)

        self._update_facing(movement)
        self._move_axis(movement.x * self.speed * delta_time, solid_rects, "x")
        self._move_axis(movement.y * self.speed * delta_time, solid_rects, "y")
        self._update_state(movement, delta_time)
        self._update_animation(delta_time)
        self._sync_rectangles()

    def _update_action(self, delta_time):
        self.frame_timer += delta_time
        while self.frame_timer >= self.ACTION_FRAME_DELAY and self.action is not None:
            self.frame_timer -= self.ACTION_FRAME_DELAY
            self.frame_index += 1

            if self.frame_index >= len(self.action_frames):
                self._finish_action()
            else:
                self.image = self.action_frames[self.frame_index]

    def _finish_action(self):
        self.action = None
        self.rest_timer = 0.0
        self._set_state("stand")

        callback = self.on_action_finished
        self.on_action_finished = None
        if callback is not None:
            callback()

    def _set_state(self, state):
        self.state = state
        self.frame_index = 0
        self.frame_timer = 0.0
        self.image = self._current_frames()[0]

    def _current_frames(self):
        if self.state == "sleep":
            return self.sleep_frames
        return self.animations[(self.state, self.facing)]

    def _update_state(self, movement, delta_time):
        if movement.length_squared() > 0:
            self.rest_timer = 0.0
            if self.state != "walk":
                self._set_state("walk")
            return

        self.rest_timer += delta_time

        if self.state == "walk":
            self._set_state("stand")
        elif self.state == "stand" and self.rest_timer >= self.SIT_DELAY:
            self._set_state("sit_down")
        elif self.state == "idle" and self.rest_timer >= self.SLEEP_DELAY:
            self._set_state("sleep")

        if self.state == "sleep":
            self.sleep_time += delta_time
        else:
            self.sleep_time = 0.0

    def _update_animation(self, delta_time):
        frames = self._current_frames()
        delay = self.FRAME_DELAYS[self.state]
        self.frame_timer += delta_time

        while self.frame_timer >= delay:
            self.frame_timer -= delay
            self.frame_index += 1

            if self.frame_index >= len(frames):
                if self.state == "sit_down":
                    self._set_state("idle")
                    frames = self._current_frames()
                else:
                    self.frame_index = 0

        self.image = frames[self.frame_index % len(frames)]

    def _get_movement(self, keys):
        horizontal = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT])
        vertical = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(keys[pygame.K_w] or keys[pygame.K_UP])

        movement = pygame.Vector2(horizontal, vertical)
        if movement.length_squared() > 1:
            movement = movement.normalize()
        return movement

    def _update_facing(self, movement):
        if movement.length_squared() == 0:
            return

        if abs(movement.x) > abs(movement.y):
            self.facing = "east" if movement.x > 0 else "west"
        else:
            self.facing = "south" if movement.y > 0 else "north"

    def _sync_rectangles(self):
        x = round(self.position.x)
        y = round(self.position.y)

        self.hitbox.midbottom = (x, y)
        self.sprite_rect.centerx = x
        self.sprite_rect.top = y - self.FOOT_LINE
        self.sort_y = y

    def _clamp_to_room(self):
        half_width = self.hitbox.width // 2
        bounds = self.movement_bounds
        self.position.x = max(bounds.left + half_width, min(self.position.x, bounds.right - half_width))
        self.position.y = max(bounds.top, min(self.position.y, bounds.bottom))

    def _move_axis(self, amount, solid_rects, axis):
        if amount == 0:
            return

        if axis == "x":
            self.position.x += amount
        else:
            self.position.y += amount

        self._clamp_to_room()
        self._sync_rectangles()

        for solid_rect in solid_rects:
            if not self.hitbox.colliderect(solid_rect):
                continue

            if axis == "x":
                if amount > 0:
                    self.hitbox.right = solid_rect.left
                else:
                    self.hitbox.left = solid_rect.right
                self.position.x = self.hitbox.centerx
            else:
                if amount > 0:
                    self.hitbox.bottom = solid_rect.top
                else:
                    self.hitbox.top = solid_rect.bottom
                self.position.y = self.hitbox.bottom

            self._clamp_to_room()
            self._sync_rectangles()

    def draw(self, surface, offset=(0, 0)):
        shadow_rect = self.shadow.get_rect(center=(self.hitbox.centerx + offset[0], self.hitbox.bottom - 6 + offset[1]))
        surface.blit(self.shadow, shadow_rect)
        surface.blit(self.image, self.sprite_rect.move(offset))

        if self.state == "sleep":
            self._draw_sleep_letters(surface, offset)

    def _draw_sleep_letters(self, surface, offset):
        start_x = self.sprite_rect.centerx + 40 + offset[0]
        start_y = self.sprite_rect.top + 90 + offset[1]

        for index, image in enumerate(self.z_images):
            progress = (self.sleep_time * 0.5 + index / 3) % 1
            x = start_x + index * 18 + math.sin(progress * 6) * 6
            y = start_y - progress * 80
            if progress < 0.85:
                surface.blit(image, (round(x), round(y)))
