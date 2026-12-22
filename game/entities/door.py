from game.entities.static_object import StaticObject


class Door(StaticObject):
    FRAME_DELAY = 0.07

    def __init__(self, assets, bottom_center, size):
        super().__init__(assets, "room/door/closed.png", bottom_center, size)
        self.opening_frames = assets.load_frames("room/door/opening", size=size)
        self.state = "closed"
        self.frame_index = 0
        self.frame_timer = 0.0
        self.on_opened = None

    @property
    def is_open(self):
        return self.state == "open"

    def open(self, on_opened=None):
        if self.state != "closed":
            return
        self.state = "opening"
        self.frame_index = 0
        self.frame_timer = 0.0
        self.on_opened = on_opened
        self.set_image(self.opening_frames[0])

    def update(self, delta_time):
        if self.state != "opening":
            return

        self.frame_timer += delta_time
        while self.frame_timer >= self.FRAME_DELAY and self.state == "opening":
            self.frame_timer -= self.FRAME_DELAY
            self.frame_index += 1

            if self.frame_index >= len(self.opening_frames):
                self._finish_opening()
            else:
                self.set_image(self.opening_frames[self.frame_index])

    def _finish_opening(self):
        self.state = "open"
        self.set_image(self.opening_frames[-1])
        callback = self.on_opened
        self.on_opened = None
        if callback is not None:
            callback()
