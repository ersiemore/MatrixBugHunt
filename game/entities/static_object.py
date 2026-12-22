class StaticObject:
    def __init__(self, assets, image_path, bottom_center, size):
        self.image = assets.load_image(image_path, size=size)
        self.bottom_center = tuple(bottom_center)
        self.sort_y = self.bottom_center[1]
        self._align_visible_bottom()

    def _align_visible_bottom(self):
        visible = self.image.get_bounding_rect()
        transparent_bottom = self.image.get_height() - visible.bottom
        self.rect = self.image.get_rect()
        self.rect.midbottom = (
            round(self.bottom_center[0]),
            round(self.bottom_center[1] + transparent_bottom),
        )

    @property
    def visible_top(self):
        visible = self.image.get_bounding_rect()
        return self.rect.top + visible.top

    def set_image(self, image):
        if image is self.image:
            return
        self.image = image
        self._align_visible_bottom()

    def update(self, delta_time):
        pass

    def draw(self, surface, offset=(0, 0)):
        surface.blit(self.image, self.rect.move(offset))
