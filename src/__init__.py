"""The Pac-Man game package.

Re-exports the main building blocks (Menu, Map, Pacman, GameConfig, Cell, Game)
and the MazeGenerator of the assigned A-Maze-ing package, so that they can be
imported directly from ``src``.
"""

from maze_gen.mazegenerator import MazeGenerator

from .cell import Cell
from .map import Map
from .pacman import Pacman
from .config import GameConfig
from .game import Game
from .menu import Menu

[Menu, Map, Pacman, GameConfig, MazeGenerator, Cell, Game]
