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
from .scale import scalef_canvass_dest


class App():
    """
    Handles final output, by knowing current state
    delegates input.
    Members Game, Menu, Pause, WinLoose, Instructions.
    also it owns main_screen(WINDOW)

    """
    def __init__(self, config: GameConfig) -> None:
        self.config = config
        pygame.init()
        info = pygame.display.Info()
        width, height = (info.current_w, info.current_h)
        # opened fullscreen window
        self.main_screen = pygame.display.set_mode(
            (width, height), pygame.FULLSCREEN)
        # figuring out how to fit WINDOW_SIZE modules into the main screen
        self.scale_factor, self.canvas_size, self.dest = scalef_canvass_dest(
            (width, height))
        # self.scale_factor = min(
        #     height / WINDOW_SIZE[1], width / WINDOW_SIZE[0]
        #     )
        # self.canvas_size = (
        #     int(WINDOW_SIZE[0] * self.scale_factor),
        #     int(WINDOW_SIZE[1] * self.scale_factor)
        #     )
        # self.dest = (((width - self.canvas_size[0]) // 2),
        #              0)
        #  ((height - self.canvas_size[1] // 2)))

        self.spriteErrors: list[SpriteLoadingError | NameError] = []
        # self.screen: pygame.Surface = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA).convert_alpha()
        self.screen: pygame.Surface = pygame.Surface(WINDOW_SIZE)
        # self.module_background = make_gradient(WINDOW_SIZE)
        self.module_background = make_gradient(WINDOW_SIZE)
        self.background = make_gradient((width, height), palms=True)
        self.menu_background = make_gradient(
            WINDOW_SIZE, extra=True)
        self._fill_sprite_bank()
        clock = pygame.time.Clock()
        self.clock: pygame.time.Clock = clock
        self.app_state = GameState(2, True)
        # then initializing all modules of the app
        self.game: Game = Game(self.config, self.canvas_size)  # or canvas or scale_factor, not sure yet
        self.menu: Menu = Menu(self.menu_background.copy())
        self.scoreboard: ScoreBoard = ScoreBoard(
            self.module_background.copy(), config)
        self.intructions: Instructions = Instructions(
            self.module_background.copy(),
            config=config)
        self.pause = Pause(self.module_background.copy())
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
        gs: GameState = self.state.process(evns, self.app_state, self.screen)
        for e in evns:
            if e.type == pygame.KEYDOWN and e.key == pygame.K_f:
                pygame.display.toggle_fullscreen()
        if gs.reload:
            self.game = Game(self.config, self.canvas_size)
            self.dict_modules[1] = self.game
            self.app_state = GameState(2, True)
            print("Game reloaded")
            gs = self.app_state
        next_module = gs.next_module
        if next_module == 0:
            return False
        # self.main_screen.fill("black")
        self.main_screen.blit(self.background.copy(), (0, 0))
        # dest = self.dest if gs.next_module == 1 else (
        #     self.dest[0], self.dest[1])
        self.main_screen.blit(
            pygame.transform.scale(self.screen, self.canvas_size), self.dest)
        self.state = self.dict_modules[next_module]
        return True

    def _fill_sprite_bank(self) -> None:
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
