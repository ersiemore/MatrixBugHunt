import pygame

from game.ui import colors


class ImageButton:
    def __init__(
        self,
        normal_image,
        hover_image,
        text,
        font,
        rect,
        on_click=None,
        audio=None,
        click_sound="ui/click",
        text_color=colors.TEXT,
    ):
        self.rect = pygame.Rect(rect)
        self.normal_image = pygame.transform.scale(normal_image, self.rect.size)
        self.hover_image = pygame.transform.scale(hover_image, self.rect.size)

        self.text = text
        self.font = font
        self.on_click = on_click
        self.audio = audio
        self.click_sound = click_sound
        self.text_color = text_color
        self.label = None
        self.hovered = False

        if self.text and self.font:
            self.label = self.font.render(self.text, False, self.text_color)

    def handle_event(self, event):
        clicked = (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )
        if not clicked:
            return False

        if self.audio is not None:
            self.audio.play(self.click_sound)

        if self.on_click is not None:
            self.on_click()

        return True

    def draw(self, surface):
        hovered = self.rect.collidepoint(pygame.mouse.get_pos())
        if hovered and not self.hovered and self.audio is not None:
            self.audio.play("ui/hover")
        self.hovered = hovered

        if hovered:
            surface.blit(self.hover_image, self.rect)
        else:
            surface.blit(self.normal_image, self.rect)

        if self.label is not None:
            surface.blit(self.label, self.label.get_rect(center=self.rect.center))
