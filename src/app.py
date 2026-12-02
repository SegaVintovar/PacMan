"""The App: the top-level object that owns the window and all the screens.

It creates the screens (game, menu, scoreboard, instructions, pause and
win/lose) and switches between them, based on the GameState that the active
screen returns.
"""

import pygame
import os
from .config import GameConfig
from .constants import (WINDOW_SIZE,
                        GHOSTS,)
from .paths import ASSETS_DIR
from .game import Game
from .menu import Menu
from .scoreboard import ScoreBoard
from .gradient import make_gradient
from .game_state import GameState
from .module import Module
from .instructions import Instructions
from .pause import Pause
from .spriteBank import SpriteBank, SpriteLoadingError
from .win_loose import WinLoose
from typing import Any
from pathlib import Path
from .scale import canvass_dest
from sys import exit


class App():
    """Own the window and switch between the screens of the game.

    The App opens the fullscreen window, loads the sprites into the SpriteBank
    and creates one instance of every Module. Every frame it gives the pygame
    events to the active module, reads the GameState that comes back and
    decides which module is active next.

    Attributes:
        config: The validated game configuration.
        main_screen: The real (fullscreen) window surface.
        screen: The WINDOW_SIZE surface that the modules draw on. It is scaled
        onto main_screen.
        canvas_size: Size of the scaled drawing area on the real window.
        dest: Top-left position of the scaled drawing area on the window.
        scale_factor: Ratio between the real window and WINDOW_SIZE.
        clock: The pygame clock used by the main loop to limit the FPS.
        app_state: The GameState shared by all the modules.
        spriteErrors: Errors collected while loading the sprites.
        game: The Game module.
        menu: The Menu module.
        scoreboard: The ScoreBoard module.
        intructions: The Instructions module (the name is spelled like this).
        pause: The Pause module.
        win_loose: The WinLoose module.
        dict_modules: Module instances by their id (0 = exit, 1 = game,
        2 = menu, 3 = scoreboard, 4 = instructions, 5 = pause,
        6 = win/lose screen).
        state: The module that is active now.
    """

    def __init__(self, config: GameConfig) -> None:
        """Initialise pygame, open the window and create all the modules.

        The window is opened fullscreen with the size of the current display
        and the game starts in the main menu.

        Args:
            config: The validated game configuration, shared with the modules.

        Raises:
            FileNotFoundError: If a required asset (sprite, font or image) is
            missing.
        """
        self.config = config
        pygame.init()
        info = pygame.display.Info()
        width, height = (info.current_w, info.current_h)
        # opened fullscreen window
        self.main_screen = pygame.display.set_mode(
            (width, height), pygame.FULLSCREEN)
        self.canvas_size, self.dest, self.scale_factor = canvass_dest(
            (width, height))

        self.spriteErrors: list[SpriteLoadingError | NameError] = []
        self.screen: pygame.Surface = pygame.Surface(WINDOW_SIZE)
        self.module_background = make_gradient(WINDOW_SIZE)
        self.background = make_gradient((width, height), palms=True)
        self.menu_background = make_gradient(
            WINDOW_SIZE, extra=True)
        self._fill_sprite_bank()
        clock = pygame.time.Clock()
        self.clock: pygame.time.Clock = clock
        self.app_state = GameState(2, True)
        # then initializing all modules of the app
        self.game: Game = Game(
            self.config, self.canvas_size, self.scale_factor)
        self.menu: Menu = Menu(
            self.menu_background.copy(), self.dest, self.scale_factor)
        self.scoreboard: ScoreBoard = ScoreBoard(
            self.module_background.copy(),
            config,
            self.dest,
            self.scale_factor)
        self.intructions: Instructions = Instructions(
            self.module_background.copy(),
            config,
            self.dest,
            self.scale_factor)
        self.pause = Pause(
            self.module_background.copy(), self.dest, self.scale_factor)
        self.win_loose = WinLoose(self.module_background.copy(), config)
        self.dict_modules: dict[int, Any[Module]] = {
            1: self.game,
            2: self.menu,
            3: self.scoreboard,
            4: self.intructions,
            5: self.pause,
            6: self.win_loose,
            0: None
        }
        self.state: Module = self.dict_modules[self.app_state.next_module]

    # if  state returns some value we are checking it and making some decisions
    # if 1 then self.game
    # if 2 then self.menu
    # if 3 then self.scoreboard
    # if 4 then self.instructions
    # if 5 then self.pause
    # if 6 then self.win_loose
    # if 0 then exit()
    # for the Module.process() we need:
    #       1. events
    #       2. gamestate
    #       3. main_screen
    def process(self, evns: list[pygame.event.Event]) -> bool:
        """Run one frame: give the events to the active module and draw.

        The active module processes the events and returns the shared
        GameState. Then:

        - if a reload was requested (a finished game went back to the menu), a
          fresh Game is created;
        - if the game asked for a banner (busted, wasted or mission passed), it
          is shown for two seconds;
        - otherwise the surface of the module is scaled onto the window.

        The module of the next frame is taken from ``next_module`` of the state
        (0 means exit).

        Args:
            evns: The pygame events of this frame.

        Returns:
            True while the game has to keep running, False when the player
            asked
            to exit.
        """
        gs: GameState = self.state.process(evns, self.app_state, self.screen)

        if gs.reload:
            try:
                self.game = Game(
                    self.config,
                    self.canvas_size,
                    self.scale_factor
                    )
            except Exception as e:
                print(
                    f"could not reload the game: {str(e)}. \
                        Quitting the program")
                exit(1)
            self.dict_modules[1] = self.game
            self.app_state = GameState(2, True)
            print("Game reloaded")
            gs = self.app_state
        self.main_screen.blit(self.background.copy(), (0, 0))
        if gs.busted:
            self.dict_modules[1].busted(self.main_screen)
            gs.busted = False
        elif gs.wasted:
            self.dict_modules[1].wasted(self.main_screen)
            gs.wasted = False
        elif gs.lvl_completed:
            self.dict_modules[1].lvl_complete(self.main_screen)
            gs.lvl_completed = False
        else:
            self.main_screen.blit(
                pygame.transform.scale(
                    self.screen, self.canvas_size), self.dest)
        next_module = gs.next_module
        if next_module == 0:
            return False

        self.state = self.dict_modules[next_module]
        return True

    def _fill_sprite_bank(self) -> None:
        """Load every picture of assets/sprites into the SpriteBank.

        The file name decides where a sprite is stored. For example
        ``pacman_A_wide.png`` becomes ``("pacman", "A-wide")``,
        ``pacman_death_03.png`` becomes ``("pacman", "death-03")``,
        ``ghost_red_left.png`` becomes ``("ghost", "Blinky-left")`` (the color
        is translated to the ghost name with GHOSTS), ``ghost_eyes_up.png``
        becomes ``("ghost", "eyes-up")`` and ``fruit_cherry.png`` becomes
        ``("fruit", "cherry")``.

        A file with a wrong name or type is reported and skipped. The
        SpriteLoadingErrors are also collected in ``self.spriteErrors``.

        Raises:
            FileNotFoundError: If the sprites folder is missing.
        """
        _sprites: Path = ASSETS_DIR / "sprites"
        _files: list[str] = [f for f in os.listdir(_sprites)]
        name: str = ""
        _key: str = ""
        for _f in _files:
            try:
                if not _f.islower() and '_' not in _f and ' ' in _f:
                    raise SpriteLoadingError(
                        "Sprite name is not snake_case", Path(_f))
                _surf: pygame.Surface = pygame.image.load(
                    f"{_sprites}/{_f}").convert_alpha()
                if not _surf:
                    raise SpriteLoadingError(
                        f"Sprite '{_f}' not found", Path(_f))
                pieces: tuple[str, str] = os.path.splitext(_f)
                if not pieces[-1] == ".png":
                    raise SpriteLoadingError(
                        "Sprites should be a .png file", Path(_f))
                comp: list[str] = _f.split('_')
                if "pacman" in comp:
                    _key = "".join(
                        [c for c in comp
                         if 'W' in c or 'A' in c or 'S' in c or 'D' in c])
                    if _key in ("W", "A", "S", "D"):
                        name = os.path.splitext(f"{_key}-{comp[-1]}")[0]
                        SpriteBank.store(comp[0], name, _surf)
                    elif _key in "death":
                        _death: str = "".join(
                            [c for c in comp if c == "death"])
                        name = os.path.splitext(f"{_death}-{comp[-1]}")[0]
                        SpriteBank.store(comp[0], name, _surf)
                    else:
                        raise NameError("Pacman name must have W | A | S | D")
                elif "ghost" in comp:
                    _direction: str = os.path.splitext(comp[-1])[0]
                    if comp[1] == "eyes":
                        SpriteBank.store(comp[0], f"eyes-{_direction}", _surf)
                    elif comp[1] == "frightened":
                        SpriteBank.store(
                            comp[0], f"frightened-{_direction}", _surf)
                    else:
                        name = "".join(
                            [_name for _name in GHOSTS
                             if GHOSTS[_name][0] == comp[1]])
                        if not name:
                            raise SpriteLoadingError(
                                f"invalid ghost color '{comp[1]}'", Path(_f))
                        SpriteBank.store(comp[0], f"{name}-{_direction}",
                                         _surf)
                elif "fruit" in comp:
                    fruit: str = "".join(os.path.splitext(comp[-1])[0])
                    SpriteBank.store(comp[0], fruit, _surf)
                else:
                    txt = " ".join(comp)
                    raise NameError(f"Wrong sprite name {txt}")
            except NameError as err:
                print("Something went wrong with loading the sprites: ", err)
            except SpriteLoadingError as err:
                print("failed loading in the sprites: ", err)
                self.spriteErrors.append(err)
