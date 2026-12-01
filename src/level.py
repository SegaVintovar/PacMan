"""One level: the maze, the gums, the ghosts and the timers."""

from .gum import Gum
from .map import Map
import pygame
from .timer import Timer
from .config import GameConfig
from .pacman import Pacman
from .constants import GHOSTS, GHOST_COWARD_TIME
from .ghost import Ghost
import random
from .pathfinder import Pathfinder


class Level():
    """One level of the game.

    Attributes:
        id: Index of the level in the game.
        config: The game configuration.
        name: Name of the level, taken from the config.
        seed: Seed of the maze and of the gum positions.
        coward_timer: Timer of the period in which the ghosts are cowards.
        map: The maze of the level.
        creatures: The four ghosts.
        gums: The gums that are still on the map.
        timer: Timer of the time limit of the level.
        pathfinder: Calculates the paths of the ghosts.
    """

    def __init__(self,
                 id: int,
                 name: str,
                 seed: int,
                 config: GameConfig,
                 ) -> None:
        """Create the maze, the gums and the ghosts of the level.

        Args:
            id: Index of the level in the game.
            name: Name of the level.
            seed: Seed for the maze generator and for the gum positions.
            config: The game configuration.
        """
        self.id = id
        self.config = config
        self.name = name
        self.seed = seed
        self.coward_timer: Timer = Timer(GHOST_COWARD_TIME)
        self.map: Map = Map(self.config, self.seed)
        self.creatures: list[Ghost] = []
        self.gums: list[Gum] = []
        self._gen_gums()
        timer = Timer(config.level_max_time)
        self.timer: Timer = timer
        self._awake_ghosts()
        self.pathfinder: Pathfinder = Pathfinder(self.map)

    def isDone(self, pacman: Pacman) -> bool:
        """Tell whether the level is cleared.

        Args:
            pacman: The player. It is not used.

        Returns:
            True if no gums are left.
        """
        if not self.gums:
            return True
        return False

    def process(self, screen: pygame.Surface, pacman: Pacman) -> bool:
        """Update and draw the level for one frame.

        Args:
            screen: The image of the map to draw the gums and creatures on.
            pacman: The player.

        Returns:
            True if the level is cleared (nothing is drawn then), otherwise
            False.
        """
        if self.isDone(pacman):
            return True
        self.show_gums(screen, pacman)
        self._render_creatures(screen, pacman)
        screen.blit(pacman.sprite, pacman.rect)
        return False

    def _gen_gums(self) -> None:
        """Place the gums on the map.

        First a super-pacgum goes in each of the four corner cells. Then
        ``pacgum`` minus 4 normal pacgums are put on random cells that are not
        fully closed. The random choice uses the seed of the level, so the
        layout can be repeated. There are never more gums than free cells.
        """
        # first place super gums in corner cells
        # then fulfill rest of the grid
        amount = self.config.pacgum
        corner_cells = (
            self.map.map[0][0],
            self.map.map[self.config.height - 1][0],
            self.map.map[0][self.config.width - 1],
            self.map.map[self.config.height - 1][self.config.width - 1]
        )
        for c in corner_cells:
            px, py = c.position
            self.gums.append(
                Gum(
                    (px, py),
                    "super"
                )
            )
            amount -= 1

        free_cells = []
        for row in self.map.map:
            for cell in row:
                if cell.value != 15 and cell not in corner_cells:
                    free_cells.append(cell)
        # we do not place more then we can
        amount = min(amount, len(free_cells))
        # random gen, thanks to Claude
        rng = random.Random(self.seed)
        for cell in rng.sample(free_cells, amount):
            self.gums.append(Gum(cell.position, ""))

    def show_gums(self, screen: pygame.Surface, pacman: Pacman) -> None:
        """Draw the gums and let Pacman eat the ones he stands on.

        A gum is eaten when the center of Pacman is on the center of the gum.
        The score grows by ``points_per_pacgum`` or
        ``points_per_super_pacgum``. A super-pacgum also makes all the ghosts
        cowards and restarts the coward timer.

        Args:
            screen: The image of the map to draw on.
            pacman: The player.
        """
        to_remove = []
        for g in self.gums:
            if pacman.rect.center == g.rect.center:
                pacman.points += (
                    self.config.points_per_pacgum
                    if not g.type else
                    self.config.points_per_super_pacgum
                    )
                if g.type == "super":
                    for ghost in self.creatures:
                        ghost.fear_paccie()
                    # same here: restart, otherwise the second
                    # super-pacgum would use the old start time
                    self.coward_timer.reset()
                    self.coward_timer.start_timer()
                # self.gums.remove(g)
                to_remove.append(g)
            else:
                screen.blit(g.image, dest=g.rect)
        for g in to_remove:
            self.gums.remove(g)

    def _render_creatures(self,
                          screen: pygame.Surface,
                          pacman: Pacman
                          ) -> None:
        """Move and draw the ghosts and Pacman.

        A ghost that has reached its destination gets a new path: back home if
        it is eaten, away from Pacman if it is a coward, a random step if
        Pacman is invincible, otherwise towards Pacman. Then the ghost is
        updated. If it caught Pacman, all the ghosts go back to their corners.
        A ghost whose coward time is over becomes dangerous again. At the end
        Pacman is updated and drawn.

        Args:
            screen: The image of the map to draw on.
            pacman: The player.
        """
        for ghost in self.creatures:
            # ghost is scared or it is chasing
            # if ghost_time_to_find_a_path < pygame.time.get_ticks()
            if ghost._at_destination():
                # decide where to go next, order matters:
                # an eaten ghost goes home even if it is still "scared"
                if ghost.eaten:
                    self.pathfinder.retreat(ghost)
                elif ghost.being_coward:
                    self.pathfinder.run_away(ghost, pacman)
                elif pacman.invincible:
                    ghost._pick_random_dest()
                else:
                    self.pathfinder.follow_pacman(ghost, pacman)
            # make ghost follow the path
            if ghost.check(pacman, self.pathfinder):
                ghost.disrespect_paccie()
                self._reset_ghosts()
            ghost.spawn(screen)
            if (self.coward_timer.time_since_start() >= GHOST_COWARD_TIME
               and ghost.being_coward):
                ghost.disrespect_paccie()
        pacman.check()
        pacman.spawn(screen)

    def _awake_ghosts(self) -> None:
        """Create the four ghosts, one for each entry of GHOSTS."""
        for name in GHOSTS:
            ghost = Ghost(
                name=name,
                map=self.map,
                config=self.config
            )
            self.creatures.append(ghost)

    def _reset_ghosts(self) -> None:
        """Send all the ghosts back to their corners as normal ghosts.

        It is used after Pacman has lost a life.
        """
        for g in self.creatures:
            g.disrespect_paccie()
            g.measure_spawn()
            g.path = []
            g._destination = g._cell_center(None)
