import sys


class Settings:
    def __init__(self):
        self.fps = 60
        self.width = 1920
        self.height = 1080
        self.fullscreen = "--windowed" not in sys.argv
        self.window_title = "Matrix: Bug Hunt"
        self.max_delta_time = 0.05
