import math

import pygame

from game.ui import colors

_panel_cache = {}
_shade_cache = {}


def draw_panel(surface, rect, fill_color, border_color, border_radius=14, border_width=2):
    rect = pygame.Rect(rect)
    key = (rect.size, fill_color, border_radius)

    if key not in _panel_cache:
        panel = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(panel, fill_color, panel.get_rect(), border_radius=border_radius)
        _panel_cache[key] = panel

    surface.blit(_panel_cache[key], rect.topleft)
    pygame.draw.rect(surface, border_color, rect, width=border_width, border_radius=border_radius)


def draw_shade(surface, color):
    key = (surface.get_size(), color)

    if key not in _shade_cache:
        shade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        shade.fill(color)
        _shade_cache[key] = shade

    surface.blit(_shade_cache[key], (0, 0))


def star_points(center, outer_radius, inner_radius):
    points = []
    for index in range(10):
        angle = -math.pi / 2 + index * math.pi / 5
        radius = outer_radius if index % 2 == 0 else inner_radius
        points.append(
            (
                center[0] + math.cos(angle) * radius,
                center[1] + math.sin(angle) * radius,
            )
        )
    return points


def draw_stars(surface, center, count, total=3, size=22, gap=12):
    full_color = colors.STAR_FULL
    empty_color = colors.STAR_EMPTY
    width = total * size * 2 + (total - 1) * gap
    start_x = center[0] - width // 2 + size

    for index in range(total):
        star_center = (start_x + index * (size * 2 + gap), center[1])
        points = star_points(star_center, size, size * 0.45)
        color = full_color if index < count else empty_color
        pygame.draw.polygon(surface, color, points)
