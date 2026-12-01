"""The game screen: the header and footer (HUD) and the Game module."""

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
    """The bar at the top of the game screen.

    It shows the score, the names of the authors and the level number.

    Attributes:
        config: The game configuration.
        width: Width of the maze, in cells.
        screen_size: Size of the canvas the game is drawn on.
        image: The surface of the bar.
        font: The font of the texts.
    """

    def __init__(self, config: GameConfig, size: tuple[int, int]) -> None:
        """Create the header bar.

        Args:
            config: The game configuration.
            size: Size of the canvas the game is drawn on.
        """
        self.config: GameConfig = config
        self.width = config.width
        self.screen_size = size
        self.image: pygame.Surface = pygame.Surface(
            (WINDOW_SIZE[0], HEADER_HEIGHT))
        self.font: pygame.font.Font = pygame.font.Font(
            FONT_PATH, FONT_SIZE)

    def _current_score_n_lvl(self, current_level: int, score: int) -> None:
        """Draw the score, the title and the level number on the bar.

        Args:
            current_level: The level number to show.
            score: The score to show.
        """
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
        """Draw the header at the top of the screen.

        Args:
            screen: The surface to draw on.
            current_lvl: The level number to show.
            score: The score to show.
        """
        self._current_score_n_lvl(current_lvl, score)
        screen.blit(self.image, dest=(0, 0))


class Footer():
    """The bar at the bottom of the game screen.

    It shows the lives that are left, the remaining time and, in cheat mode,
    the word "Invincible".

    Attributes:
        config: The game configuration.
        width: Width of the maze, in cells.
        screen_size: Size of the canvas the game is drawn on.
        image: The surface of the bar.
        font: The font of the texts.
    """

    def __init__(self, config: GameConfig, size: tuple[int, int]) -> None:
        """Create the footer bar.

        Args:
            config: The game configuration.
            size: Size of the canvas the game is drawn on.
        """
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
        """Draw the lives, the remaining time and the invincibility label.

        Args:
            time: Seconds that are left in the level. If it is negative, only
            the lives are drawn.
            lives: Lives that are left.
            invincible: True if the cheat mode "invincible" is on.
        """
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
        """Redraw the footer and put it at the bottom of the screen.

        Args:
            screen: The surface to draw on.
            time: Seconds that are left in the level.
            pacman: The player (provides the lives and the invincible flag).
        """
        self.image.fill("black")
        self._current_lives_n_timer(time, pacman.lives, pacman.invincible)
        screen.blit(self.image, (0, (WINDOW_SIZE[1] - HEADER_HEIGHT)))


# class Banner():
#     @staticmethod
#     def show_me()

class Game(Module):
    """The game itself: the levels, the player and the cheat keys.

    Game is a Module. At the start it builds all the levels and one Pacman. The
    score and the lives of Pacman are kept from level to level. Every frame it
    handles the keyboard, updates the current level and checks if the level was
    cleared, the time is up or all lives are lost.

    Keys: W / A / S / D move Pacman, Space / Q / Esc pause the game. Cheat
    keys: 1 gives one extra life, 2 switches invincibility on or off and 3
    skips the current level.

    Attributes:
        config: The game configuration.
        levels: All the levels of the game.
        current_lvl_id: Index of the current level in ``levels``.
        current_lvl: The level that is played now.
        pacman: The player.
        canvas_size: Size of the scaled drawing area.
        header: The bar at the top of the screen.
        footer: The bar at the bottom of the screen.
        paused: True while the game is paused.
        wasted_surface: Picture shown when the time is up.
        wasted_pos: Position of that picture.
        busted_surf: Picture shown when all lives are lost.
        busted_pos: Position of that picture.
        mission_passed: Picture shown when a level is cleared.
        mis_pas_pos: Position of that picture.
    """

    def __init__(
            self, config: GameConfig, canvas_size: tuple[int, int],
            scale_factor: float
            ) -> None:
        """Create all the levels, the player and the HUD.

        Args:
            config: The game configuration.
            canvas_size: Size of the scaled drawing area on the window.
            scale_factor: Ratio between the real window and WINDOW_SIZE. It is
            used to place the banner pictures.

        Raises:
            FileNotFoundError: If one of the banner pictures is missing.
            PermissionError: If one of the banner pictures cannot be read.
        """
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
        """Run one frame of the game.

        It starts the level timer when the player comes from the menu, resumes
        the timers after a pause, handles the key presses (moving, pause and
        cheat keys), updates and draws the current level and then checks:

        - all gums eaten: the next level starts, or the game is won after the
          last level;
        - time is up ("wasted"): the game is lost;
        - no lives left ("busted"): the game is lost.

        Args:
            events: The pygame events of this frame.
            game_state: The shared GameState. It is changed to ask for another
            module (the pause menu or the win/lose screen) or for a banner.
            screen: The surface to draw the HUD and the map on.

        Returns:
            The same GameState object, possibly updated.
        """
        if game_state.previous == 2:
            self.current_lvl.timer.start_timer()

        if self.paused:
            self.current_lvl.timer.resume()
            self.current_lvl.coward_timer.resume()
            for ghost in self.current_lvl.creatures:
                ghost.coward_timer.resume()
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
                    self.current_lvl.coward_timer.pause()
                    for ghost in self.current_lvl.creatures:
                        ghost.coward_timer.pause()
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
        """Load the three banner pictures and compute where to draw them.

        BUSTED_hires.png, WASTED_hires.png and mission_passed.png are scaled to
        85 % of the window width (the aspect ratio is kept).

        Args:
            scale_factor: Ratio between the real window and WINDOW_SIZE.

        Returns:
            Three tuples (surface, position), in the order busted, wasted and
            mission passed.

        Raises:
            FileNotFoundError: If a picture is missing.
            PermissionError: If a picture cannot be read.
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
        """Go to the next level number and show the "mission passed" banner.

        It adds 1 to ``current_lvl_id``, draws the banner, refreshes the
        display and waits for two seconds.

        Args:
            screen: The real window surface to draw the banner on.
        """
        self.current_lvl_id += 1
        screen.blit(self.mission_passed,
                    dest=self.mis_pas_pos)
        pygame.display.update()
        pygame.time.delay(2000)

    def busted(
            self, screen: pygame.Surface
            ) -> None:
        """Show the "busted" banner for two seconds.

        The player lost all the lives.

        Args:
            screen: The real window surface to draw the banner on.
        """
        screen.blit(
            self.busted_surf,
            dest=self.busted_pos)
        pygame.display.update()
        pygame.time.delay(2000)

    def wasted(
            self, screen: pygame.Surface
            ) -> None:
        """Show the "wasted" banner (the time is up) for two seconds.

        Args:
            screen: The real window surface to draw the banner on.
        """
        screen.blit(
            self.wasted_surface,
            dest=self.wasted_pos)

        pygame.display.update()
        pygame.time.delay(2000)

    def _display(
            self, map_image: pygame.Surface, screen: pygame.Surface
            ) -> None:
        """Draw the header, the footer and the map on the screen.

        The map is scaled to the space between the header and the footer. The
        remaining time is ``level_max_time`` minus the seconds that have
        passed.

        Args:
            map_image: The map of the level with the gums and creatures on it.
            screen: The surface to draw on.
        """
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
        """Create all the levels named in the config.

        The first level uses the seed of the config. For the other levels the
        seed is ``int(random.random())``, which is always 0, and the maze
        generator treats a seed of 0 as "no seed", so these mazes are random.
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
        """Start the level with the index ``current_lvl_id``.

        It makes that level the current one, restarts its timer and puts Pacman
        on the spawn cell of the new map.
        """
        self.current_lvl = self.levels[self.current_lvl_id]
        self.current_lvl.timer.start_time = pygame.time.get_ticks()
        self.pacman.map = self.current_lvl.map
        self.pacman.go_to_next_level(self.current_lvl.map)

    def packie_still_alive(self) -> bool:
        """Tell whether the player still has lives.

        Returns:
            True if Pacman has at least one life left.
        """
        if self.pacman.lives > 0:
            return True
        return False
