"""The ghosts: their possible behaviors and the Ghost class."""

from .creature import Creature
import pygame
import random
from .cell import Cell
from .constants import GHOSTS, SPEEDS, GHOST_DIRECTIONS, GHOST_COWARD_TIME
from .config import GameConfig
from .map import Map
from .pacman import Pacman
from .spriteBank import SpriteBank
from .timer import Timer
from enum import Enum
from typing import Optional
# from .paths import ASSETS_DIR
from .pathfinder import Pathfinder


class behavior(Enum):
    """Behaviors a ghost can have.

    The names are chasing, blocking, wandering and cowardish. The enum is not
    used by the code at the moment.
    """

    chasing = 0,
    blocking = 1,
    wandering = 2,
    cowardish = 3


class Ghost(Creature):
    """A ghost: it chases Pacman, runs away from Pacman or wanders around.

    Normally it follows a path to Pacman, calculated by the Pathfinder. After
    Pacman has eaten a super-pacgum the ghost is a coward for GHOST_COWARD_TIME
    seconds: it is slower, runs away and can be eaten. An eaten ghost turns
    into a pair of eyes, goes back to its corner very fast and then becomes a
    normal ghost again. When Pacman is invincible (cheat mode) the ghosts walk
    around at random.

    Attributes:
        map: The map of the level.
        config: The game configuration.
        eaten: True while only the eyes are left.
        being_coward: True while the ghost can be eaten.
        coward_timer: Timer of the period in which the ghost is a coward.
        sprite: The current picture.
        rect: Hitbox of the ghost, in pixels.
        path: Cells that the ghost still has to walk through.
    """

    def __init__(self, name: str, map: Map, config: GameConfig) -> None:
        """Create a ghost in its home corner.

        Args:
            name: Name of the ghost, a key of GHOSTS (for example "Blinky").
            map: The map of the level.
            config: The game configuration.
        """
        # self.name = name
        super().__init__(name, (0, 0))
        self.map = map
        self.config = config
        self._direction: str = "left"
        self.eaten: bool = False
        self.being_coward: bool = False
        coward_timer: Timer = Timer(GHOST_COWARD_TIME)
        self.coward_timer: Timer = coward_timer
        self._coward_switch: int = 0
        self._coward_color: str = "blue"
        self._sprite_id: str = f"{self.name}-{self._direction}"
        self.rect: pygame.Rect = self._create_rect()
        self.rect.center = self._cell_center(None)
        self.sprite: pygame.Surface = SpriteBank.get_sprite("ghost",
                                                            self._sprite_id)
        self._destination: tuple[int, int] = self._cell_center(None)
        self.path: list[Cell] = []

    def pause_timer(self) -> None:
        """Pause the coward timer (the game is paused)."""
        self.coward_timer.pause()

    def resume_timer(self) -> None:
        """Resume the coward timer (the game continues)."""
        self.coward_timer.resume()

    def _set_destination(self) -> None:
        """Make the next cell in the current direction the destination.

        ``cell_x`` / ``cell_y`` move one cell and the pixel center of that cell
        is stored as the destination. An unknown direction is skipped.
        """
        if self._direction not in GHOST_DIRECTIONS:
            print(f"skipping '{self._direction}'")
            return
        col, row = GHOST_DIRECTIONS[self._direction]
        self.cell_y += row
        self.cell_x += col
        centered: tuple[int, int] = self._cell_center(None)
        destx, desty = centered
        self._destination = (destx, desty)

    def measure_spawn(self) -> None:
        """Put the ghost back on its home corner.

        The corner (left or right, top or bottom) comes from GHOSTS. The cell
        is stored in ``start`` and ``rect`` is centered on it.
        """
        coords: tuple[str, str] = GHOSTS[self.name][1]
        _x, _y = coords
        self.cell_x = self.config.width - 1 if not _x == 'left' else 0
        self.cell_y = self.config.height - 1 if not _y == 'top' else 0
        self.start = (self.cell_x, self.cell_y)
        self.rect.center = self._cell_center(None)

    def get_eaten(self, _finder: Pathfinder) -> None:
        """Turn the ghost into eyes and plan the way back home.

        Args:
            _finder: The Pathfinder used to calculate the path from the current
            cell to the home cell.
        """
        self.eaten = True
        self._sprite_id = f"eyes-{self._direction}"
        self.sprite = SpriteBank.get_sprite("ghost", self._sprite_id)
        sx, sy = self.start
        self.path = _finder.build_path(
                           _finder.map.map[self.cell_y][self.cell_x],
                           _finder.map.map[sy][sx])

    def fear_paccie(self) -> None:
        """Make the ghost a coward, so that it can be eaten.

        It is called when Pacman eats a super-pacgum. The coward timer is
        restarted, so that a second super-pacgum gives a full new period, and
        the frightened picture is shown.
        """
        self.being_coward = True
        # start_timer() does nothing when the timer already runs,
        # so reset first: a second super-pacgum gives a full new period
        self.coward_timer.reset()
        self.coward_timer.start_timer()
        self._update_pic()

    def disrespect_paccie(self) -> None:
        """Make the ghost dangerous again.

        It stops being a coward, gets its normal picture back and the coward
        timer is reset.
        """
        self.being_coward = False
        self._update_pic()
        self.coward_timer.reset()

    def _switch_coward_color(self) -> str:
        """Choose the color of the frightened picture.

        Returns:
            An empty string if the ghost is not a coward. Otherwise "blue", but
            in the last third of the coward time every call returns the other
            color ("white" or "blue"), so that the ghost blinks.
        """
        if not self.being_coward:
            return ""
        if self.coward_timer.time_since_start() >= (GHOST_COWARD_TIME / 3) * 2:
            self._coward_switch += 1
            if self._coward_switch % 2 == 1:
                return "white"
            else:
                return "blue"
        return "blue"

    def _update_pic(self) -> None:
        """Choose the picture that fits the state of the ghost.

        An eaten ghost that has reached its home cell becomes a normal ghost
        again. After that the picture is: the eyes if the ghost is eaten, the
        frightened picture if it is a coward, otherwise the colored ghost that
        looks in the current direction.
        """
        start_x, start_y = self.start
        at_home = self.cell_x == start_x and self.cell_y == start_y
        if self.eaten and at_home:
            # an eaten ghost (only eyes) made it back: it is normal again
            self.rect.center = self._cell_center(self.start)
            self.eaten = False
            self.being_coward = False
            self.path = []
        if self.eaten:
            self._sprite_id = f"eyes-{self._direction}"
        else:
            self._sprite_id = (f"{self.name}-{self._direction}"
                               if not self.being_coward
                               else
                               f"frightened-{self._switch_coward_color()}")
        self.sprite = SpriteBank.get_sprite("ghost", self._sprite_id)

    def _create_rect(self) -> pygame.Rect:
        """Find the home corner of the ghost and create its hitbox.

        It sets ``cell_x``, ``cell_y`` and ``start`` from the GHOSTS table.

        Returns:
            A rectangle of 44 x 44 pixels (it is centered on the cell later).
        """
        coords: tuple[str, str] = GHOSTS[self.name][1]
        _x, _y = coords
        self.cell_x = self.config.width - 1 if not _x == 'left' else 0
        self.cell_y = self.config.height - 1 if not _y == 'top' else 0
        self.start = (self.cell_x, self.cell_y)
        return pygame.Rect((self.cell_x, self.cell_y), (44, 44))

    def _pick_random_dest(self) -> None:
        """Walk one cell in a random direction, if no wall blocks it.

        It is used when Pacman is invincible (cheat mode).
        """
        directions: dict[int, str] = {
            0: "up",
            1: "right",
            2: "down",
            3: "left"
        }
        picked: int = random.randrange(0, 4)
        self._direction = directions[picked]
        if not self._bounce(None):
            self._set_destination()

    def _bounce(self, char: Optional[str]) -> bool:
        """Tell whether a wall blocks the current direction of the ghost.

        Args:
            char: Not used. It is only there to match Creature._bounce.

        Returns:
            True if the next cell is outside the grid or there is a wall on
            that
            side of the current cell.
        """
        # def _bounce(self) -> bool:
        dir_update: tuple[int, int] = GHOST_DIRECTIONS[self._direction]
        ux, uy = dir_update
        if self.map.off_grid(self.cell_x + ux, self.cell_y + uy):
            return True
        cell: Cell = self.map.get_cel_by_coords(self.cell_x, self.cell_y)
        if not cell:
            return True
        if self._direction == "up" and cell.n:
            return True
        if self._direction == "right" and cell.e:
            return True
        if self._direction == "down" and cell.s:
            return True
        if self._direction == "left" and cell.w:
            return True
        return False

    # @staticmethod
    # def pick_dir(cell: Cell, next_cell: Cell) -> tuple[int, int]:
    #     def one(v: int) -> int:
    #         if v == 0:
    #             return 0
    #         elif v > 0:
    #             return 1
    #         else:
    #             return -1
    #     curr = cell.grid_coord
    #     target = next_cell.grid_coord
    #     delta_x = target[0] - curr[0]
    #     delta_y = target[1] - curr[1]
    #     if abs(one(delta_x)) == abs(one(delta_y)):
    #         if delta_y != 0:
    #             delta_x = 0
    #         else:
    #             if delta_x == 0:
    #                 delta_x == 1
    #     return (one(delta_x), one(delta_y))
    @staticmethod
    def pick_dir(cell: Cell, next_cell: Cell,
                 fallback: str = "left") -> tuple[int, int]:
        """Return a unit step (dx, dy) leading from cell towards next_cell.

        The result is always one of the four valid directions: (0, -1) up, (1,
        0) right, (0, 1) down, (-1, 0) left. If both cells are the same
        (nothing to move towards), the step of the fallback direction is
        returned instead. If the cells differ in both axes, the vertical step
        wins.

        Args:
            cell: The cell where the ghost is.
            next_cell: The cell to move towards (normally a neighbour).
            fallback: Name of the direction to use when both cells are the
                same.

        Returns:
            The (dx, dy) step.
        """
        def sign(v: int) -> int:
            """Return -1, 0 or 1 depending on the sign of v."""
            if v == 0:
                return 0
            return 1 if v > 0 else -1

        delta_x = next_cell.grid_coord[0] - cell.grid_coord[0]
        delta_y = next_cell.grid_coord[1] - cell.grid_coord[1]

        if delta_x == 0 and delta_y == 0:
            # same cell: there is no direction to pick, keep going as before
            return GHOST_DIRECTIONS.get(fallback, GHOST_DIRECTIONS["left"])
        if delta_y != 0:
            # vertical wins on diagonals, so we never return (1, 1)
            return (0, sign(delta_y))
        return (sign(delta_x), 0)

    def check(self,
              pacman: Pacman,
              finder: Pathfinder,
              extra: str = ""
              ) -> bool:
        """Update the ghost for one frame.

        In this order it: ends the coward state when the timer is over; chooses
        the next step when the destination is reached (a random one if
        ``extra`` is given, otherwise the next cell of the path); handles the
        contact with Pacman; and moves towards the destination, with a speed
        that depends on the state (normal, coward or eaten).

        The contact with Pacman does nothing for an eaten ghost or an
        invincible Pacman. A coward ghost is eaten and gives points to Pacman.
        In any other case Pacman loses a life.

        Args:
            pacman: The player.
            finder: The Pathfinder, used to send an eaten ghost home.
            extra: If it is not empty, the ghost walks at random instead of
            following its path.

        Returns:
            True if the ghost caught Pacman (Pacman lost a life and the level
            has
            to send all the ghosts home), otherwise False.
        """
        directions: dict[tuple[int, int], str] = {
            (0, -1): "up",
            (1, 0): "right",
            (0, 1): "down",
            (-1, 0): "left"
        }

        if (self.being_coward and
                self.coward_timer.time_since_start() >= GHOST_COWARD_TIME):
            self.disrespect_paccie()

        if self._at_destination():
            if extra:
                self._pick_random_dest()
            elif self.path:
                # path[0] is the next cell (the own cell is not in there)
                next_cell = self.path.pop(0)
                picked = self.pick_dir(
                    self.map.map[self.cell_y][self.cell_x],
                    next_cell,
                    self._direction)
                self._direction = directions[picked]
                self._set_destination()
            # always refresh the picture: this is also where an eaten
            # ghost notices it is back home and becomes normal again
            self._update_pic()
        if self.rect.colliderect(pacman.rect):
            if self.eaten:
                # only the eyes are left, they pass through pacman
                pass
            elif self.being_coward:
                pacman.points += self.config.points_per_ghost
                self.get_eaten(finder)
            elif pacman.invincible:
                # cheat mode: ghost touches pacman, nothing happens
                pass
            else:
                pacman.die()
                self.coward_timer.reset()
                self.disrespect_paccie()
                self.measure_spawn()
                self.path = []
                self._destination = self._cell_center(None)
                return True
        cx, cy = self.rect.center
        tx, ty = self._destination

        speed: float = (GHOSTS[self.name][2]
                        if not self.being_coward else SPEEDS["ghost_coward"])
        if self.eaten:
            speed = SPEEDS["ghost_eaten"]
        step_x = max(-speed, min(speed, tx - cx))
        step_y = max(-speed, min(speed, ty - cy))
        self.rect.move_ip(step_x, step_y)
        return False
