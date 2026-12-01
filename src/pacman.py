"""The player: Pacman."""

import pygame
from .config import GameConfig
from .cell import Cell
from .map import Map
from .creature import Creature
from .spriteBank import SpriteBank
from .constants import TILE, KEY_DIRECTIONS, SPRIE_SIZE, SPEEDS
from typing import Optional
from .paths import ASSETS_DIR

SPRITES = ASSETS_DIR / "sprites"


class Pacman(Creature):
    """The character of the player.

    Pacman moves from cell to cell with W / A / S / D. A turn that is asked for
    is remembered and done as soon as Pacman is in the middle of a cell
    (turning around is done at once). The class also keeps the score, the lives
    and the cheat flag "invincible".

    Attributes:
        map: The map of the current level.
        lives: Lives that are left.
        points: The score.
        sprite: The current picture.
        rect: Hitbox of Pacman, in pixels.
        invincible: True if the cheat mode "invincible" is on.
    """

    def __init__(self, map: Map, config: GameConfig) -> None:
        """Create Pacman on the spawn cell of a map.

        Args:
            map: The map of the first level.
            config: The game configuration (number of lives).
        """
        # initially spawn column is as centralized as possible
        self.map = map
        self.lives: int = config.lives
        self.points: int = 0
        self._direction: str = 'A'
        self._next_direction: str = ''
        self._opening: str = "wide"
        self._sprite_id: str = f"{self._direction}-{self._opening}"
        self.sprite = SpriteBank.get_sprite("pacman", self._sprite_id)
        coord = (TILE - SPRIE_SIZE) // 2
        self.rect: pygame.Rect = self.sprite.get_rect(topleft=(coord, coord))
        self.measure_spawn()
        self._destination: tuple[int, int] = self._cell_center(None)
        self._origin: tuple[int, int] = self.rect.center
        self._pixel_moved: float = 0
        self.invincible = False

    def measure_spawn(self) -> None:
        """Put Pacman on the spawn cell in the middle of the maze.

        The middle cell is (width // 2, height // 2). If that cell is fully
        closed (value 15, for example a part of the "42" of the generator), the
        cell to its left is used. The pending turn is cleared.
        """
        # cell_x is a column (width), cell_y is a row (height)
        x = self.map.width // 2
        y = self.map.height // 2
        if self.map.map[y][x].value == 15:
            x -= 1
        self.cell_x = x
        self.cell_y = y
        self.start = (self.cell_x, self.cell_y)
        self.rect.center = self._cell_center(None)
        self._destination = self.rect.center
        self._next_direction = ''

    def go_to_next_level(self, map: Map) -> None:
        """Move Pacman to the map of the next level, on its spawn cell.

        Args:
            map: The map of the new level.
        """
        self.map = map
        self.measure_spawn()

    def _update_pic(self) -> None:
        """Choose the picture of the mouth: wide, narrow or closed.

        It depends on how far Pacman has walked in the current cell. The
        picture also looks in the current direction.
        """
        if (self._pixel_moved > TILE * 0.5 and
           self._pixel_moved <= TILE * 0.75):
            self._opening = "closed"
        elif ((self._pixel_moved <= TILE * 0.5 and
              self._pixel_moved > TILE * 0.25) or
                (self._pixel_moved > TILE * 0.75)):
            self._opening = "narrow"
        else:
            self._opening = "wide"
        self._sprite_id = f"{self._direction}-{self._opening}"
        self.sprite = SpriteBank.get_sprite("pacman", self._sprite_id)

    def _in_linear(self, new: str) -> bool:
        """Tell whether a key is the opposite of the current direction.

        Args:
            new: The key that was pressed ("W", "A", "S" or "D").

        Returns:
            True for W against S and for A against D.
        """
        return (True if self._direction == 'W' and new == 'S'
                or self._direction == 'S' and new == 'W'
                or self._direction == 'D' and new == 'A'
                or self._direction == 'A' and new == 'D' else False)

    def _pass_pixel(self) -> None:
        """Count the pixels walked, for the animation of the mouth.

        The counter grows by the speed of Pacman and starts again after a full
        tile.
        """
        if self._pixel_moved >= TILE:
            self._pixel_moved = SPEEDS["pacman"]
        else:
            self._pixel_moved += SPEEDS["pacman"]

    def _start_walking(self, direction: str) -> None:
        """Start walking one cell in the given direction.

        ``cell_x`` / ``cell_y`` always point to the cell we are walking to (or
        standing in), so they are moved exactly ONE step here.

        Args:
            direction: "W", "A", "S" or "D".
        """
        dx, dy = KEY_DIRECTIONS[direction]
        self._direction = direction
        self.cell_x += dx
        self.cell_y += dy
        self._destination = self._cell_center(None)

    def check(self, pacman: "Pacman | None" = None) -> bool:
        """Move Pacman one frame. Called every frame by the level.

        In the middle of a cell Pacman takes the turn that the player asked
        for, if there is no wall there. Otherwise he goes straight on, if there
        is no wall, or stands still. Then he moves towards the center of the
        next cell.

        Args:
            pacman: Not used. It is only there for the common interface.

        Returns:
            Always False.
        """
        if self._at_destination():
            # we are standing in the middle of a cell: choose what to do.
            # 1. the turn the player asked for, if there is no wall there
            wanted = self._next_direction
            self._next_direction = ''
            if wanted and not self._bounce(wanted):
                self._start_walking(wanted)
            # 2. otherwise keep going straight, if there is no wall there
            elif not self._bounce(self._direction):
                self._start_walking(self._direction)
            # 3. wall in front of us: stand still
            else:
                return False
        speed = int(SPEEDS["pacman"])  # rect works with whole pixels
        cx, cy = self.rect.center
        tx, ty = self._destination
        self._pass_pixel()
        self._update_pic()
        # never step further than what is left to the destination
        step_x = max(-speed, min(speed, tx - cx))
        step_y = max(-speed, min(speed, ty - cy))
        self.rect.move_ip(step_x, step_y)
        return False

    def die(self) -> None:
        """Take away one life and put Pacman back on his spawn cell.

        The death pictures are assigned one after the other in a loop without
        any waiting, so the animation is not visible. Only the last picture
        stays until Pacman moves again.
        """
        self.lives -= 1
        dying_stage: int = 0
        while not dying_stage == 11:
            self._sprite_id = (f"death-0{dying_stage}"
                               if dying_stage < 10 else f"death-{dying_stage}")
            self.sprite = SpriteBank.get_sprite("pacman", self._sprite_id)
            dying_stage += 1
        self.measure_spawn()

    def _bounce(self, char: Optional[str]) -> bool:
        """Tell whether a wall blocks a direction.

        Args:
            char: The direction to test ("W", "A", "S" or "D"), or None for the
            current direction.

        Returns:
            True if the current cell has a wall on that side.
        """
        cell: Cell = self.map.get_cel_by_coords(self.cell_x, self.cell_y)
        if char is not None:
            if cell.n and char == 'W':
                return True
            elif cell.e and char == "D":
                return True
            elif cell.s and char == "S":
                return True
            elif cell.w and char == "A":
                return True
            else:
                return False
        else:
            if cell.n and self._direction == 'W':
                return True
            elif cell.e and self._direction == "D":
                return True
            elif cell.s and self._direction == "S":
                return True
            elif cell.w and self._direction == "A":
                return True
            else:
                return False

    def _set_destination(self) -> None:
        """Make the next cell in the current direction the destination.

        ``cell_x`` / ``cell_y`` move one cell and the pixel center of that cell
        is stored as the destination. An unknown direction is skipped.
        """
        if self._direction not in KEY_DIRECTIONS:
            print(f"skipping '{self._direction}'")
            return
        col, row = KEY_DIRECTIONS[self._direction]
        self.cell_y += row
        self.cell_x += col
        centered: tuple[int, int] = self._cell_center(None)
        destx, desty = centered
        self._destination = (destx, desty)

    def update_direction(self, char: str) -> None:
        """Handle a key press (W, A, S or D).

        Turning around between two cells is done at once. Any other direction
        is remembered and used as soon as Pacman is in the middle of a cell.

        Args:
            char: The key that was pressed, in upper case.
        """
        if self._in_linear(char) and not self._at_destination():
            # turning around between two cells is always possible:
            # we just walk back to the cell we came from
            self._start_walking(char)
            self._next_direction = ''
        else:
            # remember the wish, check() uses it as soon as we are
            # standing in the middle of a cell
            self._next_direction = char
