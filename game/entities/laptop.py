import pygame

from game.entities.static_object import StaticObject


class Laptop(StaticObject):
    BLINK_TIME = 0.45

    def __init__(self, assets, bottom_center, size, interaction_rect, depth_y):
        super().__init__(assets, "room/laptop/normal.png", bottom_center, size)
        self.images = {
            "normal": self.image,
            "error": assets.load_image("room/laptop/error.png", size=size),
            "success": assets.load_image("room/laptop/success.png", size=size),
        }
        self.interaction_rect = pygame.Rect(interaction_rect)
        self.sort_y = depth_y
        self.mode = "error"
        self.blink_timer = 0.0
        self.show_error = True
        self.set_image(self.images["error"])

    def can_interact(self, player_rect):
        return self.interaction_rect.collidepoint(player_rect.midbottom)

    def set_mode(self, mode):
        self.mode = mode
        self.blink_timer = 0.0
        self.show_error = True
        self.set_image(self.images[mode])

    def update(self, delta_time):
        if self.mode != "error":
            return

        self.blink_timer += delta_time
        if self.blink_timer >= self.BLINK_TIME:
            self.blink_timer -= self.BLINK_TIME
            self.show_error = not self.show_error
            if self.show_error:
                self.set_image(self.images["error"])
            else:
                self.set_image(self.images["normal"])
