"""A single cell of the maze grid, and how it draws its walls."""

import pygame
from .constants import TILE, WALL_COLOR
# from .gum import Gum


class Cell():
    """One cell of the maze grid.

    Each cell has four walls (north, east, south, west) that are either closed
    (True) or open (False). The cell knows where it is in the grid and in
    pixels, and draws its own walls on a TILE x TILE surface.

    Attributes:
        n: True if the north wall is closed.
        e: True if the east wall is closed.
        s: True if the south wall is closed.
        w: True if the west wall is closed.
        position: Top-left corner of the cell on the map image, in pixels.
        grid_coord: The (column, row) of the cell in the grid.
        value: Wall bitmask from the maze generator (bit 0 = north,
        bit 1 = east, bit 2 = south, bit 3 = west). 15 is a fully closed
        cell.
        special: Optional string marker. It is stored but not used for
        drawing at the moment.
        surface: The TILE x TILE surface with the walls drawn on it.
        rect: Rectangle of the cell on the map image.
    """

    def __init__(
            self,
            n: bool, e: bool, s: bool, w: bool, position: tuple[int, int],
            value: int, coord: tuple[int, int], special: str = ""
            ) -> None:
        """Create the cell and draw its walls.

        Args:
            n: True if the north wall is closed.
            e: True if the east wall is closed.
            s: True if the south wall is closed.
            w: True if the west wall is closed.
            position: Top-left corner of the cell on the map image, in pixels.
            value: Wall bitmask given by the maze generator (15 = fully
                closed).
            coord: The (column, row) of the cell in the grid.
            special: Optional string marker.
        """
        self.n = n
        self.e = e
        self.s = s
        self.w = w
        self.special = special
        self.grid_coord = coord
        self.position = position
        self.value = value
        self.surface: pygame.Surface
        self.rect: pygame.Rect
        # self.gum: Gum | None
        self._set_surface()
        self._set_rect()
        self.render_walls()
        # self.gum: Gum | None = None

    def _set_surface(self) -> None:
        """Create the empty TILE x TILE surface of the cell."""
        self.surface = pygame.Surface((TILE, TILE))

    def _set_rect(self) -> None:
        """Create the rectangle of the cell, placed at its pixel position."""
        self.rect = pygame.Rect(self.position, (TILE, TILE))

    def render_walls(self) -> None:
        """Draw the walls of the cell on its surface.

        A fully closed cell (value 15) is filled completely with WALL_COLOR. On
        every closed side a line of 4 pixels is drawn as well.
        """
        # cell_base = pygame.Surface(size=(TILE, TILE))
        # closed Cell
        if self.value == 15:
            self.surface.fill(WALL_COLOR)
        walls = []
        # cell_base.set_alpha()
        if self.n:
            walls.append(pygame.Rect((0, 0), (TILE, 4)))
        if self.e:
            walls.append(pygame.Rect((TILE - 4, 0), (4, TILE)))
        if self.s:
            walls.append(pygame.Rect((0, TILE - 4), (TILE, 4)))
        if self.w:
            walls.append(pygame.Rect((0, 0), (4, TILE)))
        for w in walls:
            pygame.draw.rect(self.surface, WALL_COLOR, w)
