"""The map of a level, built from the maze of the A-Maze-ing generator."""


from .cell import Cell
from .config import GameConfig
from maze_gen.mazegenerator import MazeGenerator
from .constants import GHOST_DIRECTIONS, TILE
import pygame


class Map:
    """The maze of one level.

    It asks the MazeGenerator of the assigned A-Maze-ing package for a maze,
    turns every number of it into a Cell and draws all the cells on one image.

    Attributes:
        config: The game configuration.
        width: Width of the maze, in cells.
        height: Height of the maze, in cells.
        seed: Seed given to the maze generator.
        map: The cells, as a list of rows. Use ``map[y][x]``.
        map_image: The picture of the whole maze.
        tiles: Not used at the moment.
    """

    def __init__(self, config: GameConfig, seed: int) -> None:
        """Generate the maze and draw it.

        Args:
            config: The game configuration (size of the maze).
            seed: Seed for the maze generator. A seed that is 0 or less gives a
            random maze.
        """
        # error handling now or do try init Map
        self.config = config
        # self.pacgum: int = int(self.config.pacgum)
        self.width: int = int(self.config.width)
        self.height: int = int(self.config.height)
        self.seed: int = seed
        self._grid: list[list[int]] = []
        self.map: list[list[Cell]] = self._create_map()
        self.map_image: pygame.Surface = self._build_image()
        self.tiles: list[pygame.Surface] = []

    def _create_map(self) -> list[list[Cell]]:
        """Generate the maze and turn it into cells.

        Every number of the generated maze is a bitmask of the walls (bit 0 =
        north, bit 1 = east, bit 2 = south, bit 3 = west; a set bit is a wall).

        Returns:
            The cells, as a list of rows. Use ``result[y][x]``.
        """
        maze_gen: MazeGenerator = MazeGenerator(
            size=(self.width, self.height),
            seed=self.seed
        )
        self._grid = maze_gen.maze
        iMap = []
        for y, row in enumerate(self._grid):
            tmp = []
            for x, c in enumerate(row):
                tmp.append(Cell(
                 bool(c & 1),            	 # North
                 bool((c >> 1) & 1),      	 # East
                 bool((c >> 2) & 1),     	 # South
                 bool((c >> 3) & 1),     	 # West
                 ((x * TILE), (y * TILE)),   # position px
                 c,                       	 # value
                 (x, y),                     # position in the grid
                ))
            iMap.append(tmp)
        return iMap

    def _build_image(self) -> pygame.Surface:
        """Draw all the cells on one big surface.

        Returns:
            A surface of (width * TILE) x (height * TILE) pixels.
        """
        screen = pygame.Surface(size=(
            (self.width * TILE), (self.height * TILE)))
        for row in self.map:
            for c in row:
                screen.blit(c.surface, dest=c.position)
        return screen

    # can be used to build an image with .png pictures
    # def _build_image(self) -> pygame.Surface:
    #     tiles = []
    #     for i in range(16):
    #         try:
    #             image = pygame.image.load(
    #                 f"src/assets/cells/tile_{i}.png").convert()
    #         except Exception as e:
    #             raise e
    #         tiles.append(image)
    #     screen = pygame.Surface(size=(
    #         (self.width * TILE), (self.height * TILE)))
    #     for row in self.map:
    #         for c in row:
    #             screen.blit(tiles[c.value], c.position)
    #     return screen

    # def isCell(self, coord: tuple[])

    def get_cel_by_coords(self, x: int, y: int) -> Cell:
        """Return the cell at a position of the grid.

        Args:
            x: The column.
            y: The row.

        Returns:
            The cell, or the cell at (0, 0) if the position is outside the
            grid.
        """
        if not self.off_grid(x, y):
            return self.map[y][x]
        else:
            return self.map[0][0]

    def off_grid(self, x: int, y: int) -> bool:
        """Tell whether a position is outside the grid.

        Args:
            x: The column.
            y: The row.

        Returns:
            True if the position is outside the grid.
        """
        return x < 0 or x >= self.width or y < 0 or y >= self.height

    def is_walled(self, x: int, y: int, direction: str) -> bool:
        """Return a wall flag of the cell that is one step away in a direction.

        The cell next to (x, y) in the given direction is looked up and the
        wall on its side of that direction is returned (``n`` for "up", ``e``
        for "right", ``s`` for "down", ``w`` for "left"). The method is not
        used at the moment.

        Args:
            x: The column.
            y: The row.
            direction: "up", "right", "down" or "left".

        Returns:
            The wall flag of that cell. True is also returned if the position
            or
            the neighbour is outside the grid, or if the direction is unknown.
        """
        if not self.off_grid(x, y):
            if direction in GHOST_DIRECTIONS.keys():
                to_x, to_y = GHOST_DIRECTIONS[direction]
                if not self.off_grid(x + to_x, y + to_y):
                    cell: Cell = self.get_cel_by_coords(x + to_x, y + to_y)
                    match direction:
                        case "up":
                            return cell.n
                        case "right":
                            return cell.e
                        case "down":
                            return cell.s
                        case "left":
                            return cell.w
        return True
