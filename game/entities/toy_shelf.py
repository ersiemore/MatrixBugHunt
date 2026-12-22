import random

from game.entities.static_object import StaticObject


class ToyShelf(StaticObject):
    BLINK_ORDER = (0, 1, 0, 2, 0, 3, 0, 4)

    def __init__(self, assets, bottom_center, size):
        super().__init__(assets, "room/toy_shelf/shelf.png", bottom_center, size)
        frames = assets.load_frames("room/toy_shelf/blink", size=size)
        self.frames = []
        for index in self.BLINK_ORDER:
            if index < len(frames):
                self.frames.append(frames[index])
        self.frame_index = 0
        self.timer = self.next_delay()

    def next_delay(self):
        return random.uniform(0.4, 1.2)

    def update(self, delta_time):
        if not self.frames:
            return

        self.timer -= delta_time
        if self.timer <= 0:
            self.frame_index = (self.frame_index + 1) % len(self.frames)
            self.set_image(self.frames[self.frame_index])
            self.timer = self.next_delay()
