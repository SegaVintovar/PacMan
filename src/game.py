from .config import GameConfig
from .pacman import Pacman
import pygame
from .constants import (WINDOW_SIZE, HEADER_HEIGHT,
                        FONT_SIZE, FONT_PATH, CYAN)
from .paths import ASSETS_DIR
from .level import Level
from .game_state import GameState
import random
from .module import Module


class Header():
    def __init__(self, config: GameConfig, size: tuple[int, int]) -> None:
        self.config: GameConfig = config
        self.width = config.width
        self.screen_size = size
        self.image: pygame.Surface = pygame.Surface(
            (WINDOW_SIZE[0], HEADER_HEIGHT))
        self.font: pygame.font.Font = pygame.font.Font(
            FONT_PATH, FONT_SIZE)

    def _current_score_n_lvl(self, current_level: int, score: int) -> None:
        self.image.fill("black")
        self.image.blit(
            self.font.render(
                f"Score: {score}", True, (0, 0, 255)),
            dest=(10, 30)
        )
        self.image.blit(
            self.font.render(
                "Packy by vsudak and brogaar", True, (255, 0, 0)
            ),
            dest=(int((WINDOW_SIZE[0] / 2) - FONT_SIZE * 7), 30)
        )
        self.image.blit(
            self.font.render(
                f"Level: {current_level}", True, (0, 255, 0)
            ),
            dest=(int((WINDOW_SIZE[0]) - FONT_SIZE * 6), 30)
        )

    def show_me(self,
                screen: pygame.Surface,
                current_lvl: int,
                score: int
                ) -> None:
        self._current_score_n_lvl(current_lvl, score)
        screen.blit(self.image, dest=(0, 0))


class Footer():
    def __init__(self, config: GameConfig, size: tuple[int, int]) -> None:
        self.config: GameConfig = config
        self.width: int = config.width
        self.screen_size = size
        self.image: pygame.Surface = pygame.Surface(
            (WINDOW_SIZE[0], HEADER_HEIGHT))
        self.font: pygame.font.Font = pygame.font.Font(
            FONT_PATH, FONT_SIZE)

    # what if here we will take a time to display as an argument
    def _current_lives_n_timer(
            self, time: int, lives: int, invincible: bool
            ) -> None:
        self.image.blit(
            self.font.render(f"Lives left: {lives}", True, (255, 0, 0)
                             ),
            dest=(10, 30)
        )
        if time < 0:
            return
        self.image.blit(
            self.font.render(
                f"Time left: {time}",
                True, (255, 0, 0)
                ),
            dest=(int(WINDOW_SIZE[0]) - 300, 30)
        )
        if invincible:
            self.image.blit(
                self.font.render(
                    "Invincible",
                    True, CYAN
                ),
                dest=((WINDOW_SIZE[0]//2 - FONT_SIZE * 5), 30)
            )

    def show_me(self,
                screen: pygame.Surface, time: int, pacman: Pacman) -> None:
        self.image.fill("black")
        self._current_lives_n_timer(time, pacman.lives, pacman.invincible)
        screen.blit(self.image, (0, (WINDOW_SIZE[1] - HEADER_HEIGHT)))


# class Banner():
#     @staticmethod
#     def show_me()

class Game(Module):
    def __init__(
            self, config: GameConfig, canvas_size: tuple[int, int],
            scale_factor: float
            ) -> None:
        self.config = config
        self.levels: list[Level] = []
        self.current_lvl_id: int = 0
        self._prepare_levels()
        self.current_lvl: Level = self.levels[self.current_lvl_id]
        self.pacman: Pacman = Pacman(self.current_lvl.map, config)
        self.canvas_size = canvas_size
        header = Header(self.config, self.canvas_size)
        self.header: Header = header
        footer = Footer(self.config, self.canvas_size)
        self.footer: Footer = footer
        self.paused: bool = False
        # self.wasted: bool = False
        busted, wasted, misson_passed = self._gen_wasted_busted_miss_pass(
            scale_factor)
        self.wasted_surface: pygame.Surface = wasted[0]
        self.wasted_pos: tuple[int, int] = wasted[1]
        self.busted_surf: pygame.Surface = busted[0]
        self.busted_pos: tuple[int, int] = busted[1]
        self.mission_passed: pygame.Surface = misson_passed[0]
        self.mis_pas_pos: tuple[int, int] = misson_passed[1]
        # self.banner_timer: Timer = Timer(2)
        # self.current_banner: pygame.Surface | None = None

    def process(self,
                events: list[pygame.event.Event],
                game_state: GameState,
                screen: pygame.Surface
                ) -> GameState:
        if game_state.previous == 2:
            self.current_lvl.timer.start_timer()

        if self.paused:
            self.current_lvl.timer.resume()
            for ghost in self.current_lvl.creatures:
                ghost.pussy_timer.resume()
            self.paused = False

        for event in events:
            if event.type == pygame.KEYDOWN:  # or event.type == pygame.KEYUP
                # this can make our packy to crash
                ch: str = event.unicode
                if (ch in "wasd" and len(ch) == 1
                   or ch in "WASD" and len(ch) == 1):
                    self.pacman.update_direction(ch.upper())
                elif ch == "1":
                    self.pacman.lives += 1
                elif ch == "2":
                    self.pacman.invincible = not self.pacman.invincible
                    for ghost in self.current_lvl.creatures:
                        ghost.path = []
                elif ch == "3":
                    self.current_lvl_id += 1
                    if self.current_lvl_id >= len(self.levels):
                        game_state.gs_update(6, self.pacman.points, True)
                        return game_state
                    self.current_lvl = self.levels[self.current_lvl_id]
                    self.start_current_lvl()
                elif (event.key == pygame.K_SPACE or
                        event.key == pygame.K_q or
                        event.key == pygame.K_ESCAPE):
                    self.current_lvl.timer.pause()
                    for ghost in self.current_lvl.creatures:
                        ghost.pussy_timer.pause()
                    self.paused = True
                    game_state.gs_update(5, self.pacman.points)
                    return game_state
            if event.type == pygame.MOUSEBUTTONDOWN:
                print(event.pos)
            if event.type == pygame.QUIT:
                game_state.quit()
                return game_state
        map_image = self.current_lvl.map.map_image.copy()
        # if we finished current level
        if self.current_lvl.process(map_image, self.pacman) is True:

            if self.current_lvl_id == len(self.config.level):
                # here we finally won
                game_state.gs_update(6, self.pacman.points, True)
                return game_state
            game_state.lvl_completed = True
            self.start_current_lvl()
            return game_state
        if self.current_lvl.timer.isBurned():
            # wasted
            game_state.wasted = True
            game_state.gs_update(6, self.pacman.points, False)
            return game_state
        elif not self.packie_still_alive():
            # busted
            game_state.gs_update(6, self.pacman.points, False)
            game_state.busted = True
            return game_state
        self._display(map_image, screen)
        return game_state

    def _gen_wasted_busted_miss_pass(
            self, scale_factor: float
            ) -> tuple[
                tuple[pygame.Surface, tuple[int, int]],
                tuple[pygame.Surface, tuple[int, int]],
                tuple[pygame.Surface, tuple[int, int]]]:
        """
        return three tuples, each one has two members,
        one is busted/wasted/mission+passed surface
        and another is its position.
        if loading fails, it raises Exception
        [busted, wasted, mission_passed]
        """

        try:
            original = pygame.image.load(
                ASSETS_DIR / "BUSTED_hires.png")
        except (PermissionError, FileNotFoundError) as e:
            raise e
        orig_w, orig_h = original.get_size()
        new_w = int(WINDOW_SIZE[0] * 0.85)
        new_h = int(orig_h * new_w / orig_w)
        busted_surf: pygame.Surface = pygame.transform.smoothscale(
            original, (new_w, new_h))
        busted_pos: tuple[int, int] = (
            # (WINDOW_SIZE[0] - new_w) // 2,
            int((WINDOW_SIZE[0] - new_w) * scale_factor * 4),
            int((WINDOW_SIZE[1] - new_h) // 2 * scale_factor),
            )

        try:
            original = pygame.image.load(
                ASSETS_DIR / "WASTED_hires.png")
        except (PermissionError, FileNotFoundError) as e:
            raise e
        orig_w, orig_h = original.get_size()
        new_w = int(WINDOW_SIZE[0] * 0.85)
        new_h = int(orig_h * new_w / orig_w)
        wasted_surf: pygame.Surface = pygame.transform.smoothscale(
            original, (new_w, new_h))
        wasted_pos: tuple[int, int] = (
            int((WINDOW_SIZE[0] - new_w) * scale_factor * 4),
            int((WINDOW_SIZE[1] - new_h) // 2 * scale_factor),
            )

        try:
            original = pygame.image.load(
                ASSETS_DIR / "mission_passed.png")
        except (PermissionError, FileNotFoundError) as e:
            raise e
        orig_w, orig_h = original.get_size()
        new_w = int(WINDOW_SIZE[0] * 0.85)
        new_h = int(orig_h * new_w / orig_w)
        mission_passed_surf: pygame.Surface = pygame.transform.smoothscale(
            original, (new_w, new_h))
        mission_passed_pos: tuple[int, int] = (
            int((WINDOW_SIZE[0] - new_w) * scale_factor * 4),
            int((WINDOW_SIZE[1] - new_h) // 2 * scale_factor),
            )

        return (
            (busted_surf, busted_pos),
            (wasted_surf, wasted_pos),
            (mission_passed_surf, mission_passed_pos)
        )

    def lvl_complete(
            self, screen: pygame.Surface
            ) -> None:
        """
        Mission Complete
        """
        self.current_lvl_id += 1
        screen.blit(self.mission_passed,
                    dest=self.mis_pas_pos)
        pygame.display.update()
        pygame.time.delay(2000)

    def busted(
            self, screen: pygame.Surface
            ) -> None:
        screen.blit(
            self.busted_surf,
            dest=self.busted_pos)
        pygame.display.update()
        pygame.time.delay(2000)
        # game_state.gs_update(6, self.pacman.points, False)
        # game_state.busted = True
        # return game_state

    def wasted(
            self, screen: pygame.Surface
            ) -> None:
        screen.blit(
            self.wasted_surface,
            dest=self.wasted_pos)
        
        pygame.display.update()
        pygame.time.delay(2000)
        
        # return game_state

    def _display(
            self, map_image: pygame.Surface, screen: pygame.Surface
            ) -> None:
        scaled_map = pygame.transform.scale(
            map_image,
            (WINDOW_SIZE[0], WINDOW_SIZE[1] - HEADER_HEIGHT * 2)
            )
        self.header.show_me(screen, (self.current_lvl_id + 1),
                            self.pacman.points)
        time = (self.config.level_max_time -
                self.current_lvl.timer.time_since_start())
        self.footer.show_me(screen, time, self.pacman)
        screen.blit(scaled_map, dest=(0, HEADER_HEIGHT))

    def _prepare_levels(self) -> None:
        """"
        First lvl seed comes form the subject, rest random.
        """
        rnd = random.Random()
        int(rnd.random())
        for i in range(len(self.config.level)):
            # seed = self.config.seed if i == 0 else random.randrange(2**31)
            seed = self.config.seed if i == 0 else int(rnd.random())
            self.levels.append(Level(
                i,
                self.config.level[i],
                seed,
                self.config
            ))
        print(f"Game: {len(self.config.level)} levels prepared")

    def start_current_lvl(self) -> None:
        self.current_lvl = self.levels[self.current_lvl_id]
        self.current_lvl.timer.start_time = pygame.time.get_ticks()
        self.pacman.map = self.current_lvl.map
        self.pacman.go_to_next_level(self.current_lvl.map)

    def packie_still_alive(self) -> bool:
        if self.pacman.lives > 0:
            return True
        return False
