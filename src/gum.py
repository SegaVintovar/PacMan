"""The gums (dots) that Pacman eats."""

import pygame
from .constants import TILE


class Gum():
    """A pacgum (small white dot) or a super-pacgum (big yellow dot).

    Attributes:
        position: Top-left corner of the cell where the gum is, in pixels.
        type: "" for a pacgum, "super" for a super-pacgum.
        size: Size of the dot, in pixels.
        image: The picture of the dot.
        hovered: Not used at the moment.
        rect: Rectangle of the dot, centered in its cell.
        x: Horizontal center of the dot.
        y: Vertical center of the dot.
    """

    def __init__(self, position: tuple[int, int], t: str = "") -> None:
        """Create a gum, centered in a cell.

        Args:
            position: Top-left corner of the cell, in pixels.
            t: Any non-empty string makes it a super-pacgum. An empty string
            makes it a normal pacgum.
        """
        self.position = position
        self.type: str = t if not t else "super"
        self.size: tuple[int, int] = (5, 5) if not self.type else (10, 10)
        self.image: pygame.Surface = pygame.Surface(self.size)
        color = "yellow" if self.type else "white"
        self.image.fill(color)
        self.hovered: bool = False
        self.rect = pygame.Rect(
            (
                self.position[0] + TILE // 2 - self.size[0] // 2,
                self.position[1] + TILE // 2 - self.size[1] // 2
            ),
            self.size,
        )
        self.x: int = self.rect.centerx
        self.y: int = self.rect.centery
