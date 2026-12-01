"""A simple text button, used by the menus."""

import pygame
from .constants import FONT_PATH, FONT_SIZE, PINK, CYAN


class Button():
    """A text button of the menus.

    The button owns a transparent surface with its label and a rectangle that
    is used to find out if the mouse clicked on it.

    Attributes:
        text: The label of the button.
        go_to_module: Id of the module that the button leads to (0 = exit,
        1 = game, 2 = menu, 3 = scoreboard, 4 = instructions, 5 = pause,
        6 = win/lose screen).
        image: The surface with the rendered label.
        rect: Position and size of the button on the WINDOW_SIZE canvas.
        font: The font of the label.
        font_color: The color of the label when the button is not selected.
    """

    def __init__(self,
                 text: str,
                 size: tuple[int, int],
                 position: tuple[int, int],
                 go_to_module: int,
                 font_color: pygame.Color = pygame.Color(PINK)
                 ) -> None:
        """Create the button and render its label.

        Args:
            text: The label to show.
            size: Width and height of the button, in pixels.
            position: Top-left corner of the button, in pixels.
            go_to_module: Id of the module to go to when the button is chosen.
            font_color: Color of the label when the button is not selected.

        Raises:
            FileNotFoundError: If the font file is missing.
            PermissionError: If the font file cannot be read.
        """
        self.text = text
        self.go_to_module = go_to_module
        self.image: pygame.Surface = pygame.Surface(
            size, pygame.SRCALPHA)
        self.rect: pygame.Rect = pygame.rect.Rect(position, size)
        try:
            self.font: pygame.font.Font = pygame.font.Font(
                FONT_PATH, FONT_SIZE)
        except (FileNotFoundError, PermissionError) as e:
            raise e
        self.font_color: pygame.color.Color = font_color
        self.image.blit(
            self.font.render(self.text, True, self.font_color),
            # dest=(FONT_SIZE * 2, FONT_SIZE // 2)
            dest=(position)
            )

    def update_button_image(self, selected: bool) -> None:
        """Draw the label again, highlighted when the button is selected.

        Args:
            selected: True if this is the selected button of the menu. The
                label
            is then drawn in CYAN, otherwise in the normal font color.
        """
        font_color = self.font_color if not selected else CYAN
        self.image.blit(
            self.font.render(self.text, True, font_color),
            dest=(FONT_SIZE * 2, FONT_SIZE // 2)
            )
