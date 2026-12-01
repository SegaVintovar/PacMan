"""Abstract base class of everything that walks through the maze."""

from abc import ABC, abstractmethod
from .constants import TILE
import pygame
from typing import Optional
from .cell import Cell


class Creature(ABC):
    """Abstract base class of Pacman and the Ghosts.

    A creature stands on a cell of the maze (``cell_x``, ``cell_y``) and moves,
    pixel by pixel, to the center of its destination. The subclasses decide
    where it spawns, which walls block it and where it goes next.

    Attributes:
        name: Name of the creature.
        position: Position given when the creature was created.
        cell_x: Current column in the grid (-1 until it is spawned).
        cell_y: Current row in the grid (-1 until it is spawned).
        sprite: The current picture.
        start: The (column, row) of the spawn cell.
        path: Cells that still have to be walked through (used by ghosts).
        rect: Hitbox of the creature, in pixels.
    """

    def __init__(self, name: str, position: tuple[int, int]) -> None:
        """Create a creature that is not placed on the maze yet.

        Args:
            name: Name of the creature.
            position: Initial pixel position.
        """
        self.name = name
        self.position = position
        self.cell_x: int = -1
        self.cell_y: int = -1
        self.sprite: pygame.Surface
        self.start: tuple[int, int]
        self.path: list[Cell]
        self.rect: pygame.Rect
        self._destination: tuple[int, int] | None = None
        self._direction: str | None = None

    # @abstractmethod
    # def check(self, pacman: pygame.Rect | None) -> bool:
    #     pass

    @abstractmethod
    def measure_spawn(self) -> None:
        """Put the creature on its spawn cell.

        The subclasses set ``cell_x``, ``cell_y`` and ``start`` and move
        ``rect`` to the center of that cell.
        """
        pass

    # @abstractmethod
    # def get_direction_destination(self, direction: str) -> tuple[int, int]:
    #     pass

    def _cell_center(self, coords: tuple[int, int] | None) -> tuple[int, int]:
        """Return the pixel position of the center of a cell.

        Args:
            coords: The (column, row) of the cell, or None for the cell where
            the creature stands now.

        Returns:
            The (x, y) pixel position of the center of the cell.
        """
        if coords is None:
            return (self.cell_x * TILE + TILE // 2,
                    self.cell_y * TILE + TILE // 2)
        x, y = coords
        return x * TILE + TILE // 2, y * TILE + TILE // 2

    @abstractmethod
    def _bounce(self, char: Optional[str]) -> bool:
        """Tell whether a wall blocks the way.

        Args:
            char: The direction to test (for example "W"), or None for the
            current direction. A subclass may ignore it.

        Returns:
            True if there is a wall in the way.
        """
        pass

    # @abstractmethod
    # def _switchable(self, map: Map) -> bool:
    #     pass

    def spawn(self, screen: pygame.Surface) -> None:
        """Draw the creature on the screen.

        Args:
            screen: The surface to draw on.
        """
        screen.blit(self.sprite, self.rect)

    @abstractmethod
    def _set_destination(self) -> None:
        """Make the next cell in the current direction the destination.

        The subclasses move ``cell_x`` / ``cell_y`` one cell and store the
        pixel center of that cell as the new destination.
        """
        pass

    # src/creature.py:45: error: "Creature" has no attribute "rect"
    # [attr-defined]
    def _at_destination(self) -> bool:
        """Tell whether the creature has reached its destination.

        Returns:
            True if the center of ``rect`` is exactly on the destination.
        """
        answer: bool = self.rect.center == self._destination
        return answer
