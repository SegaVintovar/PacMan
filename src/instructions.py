"""The instructions screen: rules and controls that can be scrolled."""

from .config import GameConfig
import pygame
from .constants import (
    WINDOW_SIZE, FONT_PATH, FONT_SIZE, CYAN, GHOST_COWARD_TIME)
from .game_state import GameState
from .button import Button
from .module import Module


class Instructions(Module):
    """The "Instructions" screen.

    It shows the goal, the controls, the rules, the scoring and the cheat keys.
    The numbers in the text (lives, time limit, points) come from the config,
    so they always match the settings. The text can be scrolled.

    Attributes:
        background: The background picture.
        image: The surface with the rendered text.
        font: The font of the text.
        config: The game configuration.
        go_back: The "Back to menu" button.
        scroll_pos: Vertical offset of the text, in pixels.
        dest: Top-left position of the scaled canvas on the window.
        scale_factor: Ratio between the real window and WINDOW_SIZE.
    """

    def __init__(self,
                 bg: pygame.Surface,
                 config: GameConfig,
                 dest: tuple[int, int],
                 scale_factor: float
                 ) -> None:
        """Create the screen and render the text.

        Args:
            bg: The background picture.
            config: The game configuration.
            dest: Top-left position of the scaled canvas on the window. It is
            used to convert the position of the mouse.
            scale_factor: Ratio between the real window and WINDOW_SIZE.
        """
        self.background = bg
        self.image: pygame.Surface = bg.copy()
        self.font = pygame.font.Font(FONT_PATH, FONT_SIZE - 5)
        self.config = config
        self.go_back: Button = Button(
            "Back to menu",
            (int(WINDOW_SIZE[0] * 0.3), int(WINDOW_SIZE[1] * 0.1)),
            (int(WINDOW_SIZE[0] * 0.01), int(WINDOW_SIZE[1] * 0.05)),
            2,
            pygame.color.Color(CYAN))
        self.scroll_pos = 0
        self.dest = dest
        self.scale_factor = scale_factor
        self._prep_rules()

    def _prep_rules(self) -> None:
        """Render the lines of the instructions on one tall surface.

        The result is stored in ``self.image``.
        """
        cfg = self.config
        sep = " <<----------->> "
        rules = [
            sep,
            "Goal",
            "",
            "Eat every pacgum in the maze to clear the level.",
            f"Clear all {len(cfg.level)} levels to win the game.",
            sep,
            "Controls",
            "",
            "Move: W / A / S / D",
            "Pause: Space, Q or Esc",
            "Menus: W / S to move, Enter to select",
            "This screen: W / S or mouse wheel to scroll, Enter to leave",
            "Name entry: type, Enter to save, Backspace to erase,",
            "Esc to skip saving",
            sep,
            "Rules",
            "",
            "You move through corridors only. Walls block you.",
            "You start each level in the middle of the maze.",
            f"You have {cfg.lives} lives.",
            "A ghost touching you costs one life,",
            "then you respawn in the middle.",
            f"Each level has a time limit of {cfg.level_max_time} seconds.",
            "When the time runs out, the game is over.",
            "The timer stops while the game is paused.",
            "Your score and remaining lives carry over between levels.",
            sep,
            "Items and scoring",
            "",
            f"Pacgum (small dot): +{cfg.points_per_pacgum} points",
            "Super-pacgum (big dot in each corner):",
            f"+{cfg.points_per_super_pacgum} points, and the ghosts become",
            f"edible for {GHOST_COWARD_TIME} seconds (they blink at the end).",
            f"Edible ghost: +{cfg.points_per_ghost} points.",
            "Your score never decreases.",
            sep,
            "Ghosts",
            "",
            "4 ghosts start in the 4 corners of the maze.",
            "Normally they chase you.",
            "While edible, they run away from you.",
            "An eaten ghost turns into eyes, runs back to its corner",
            "and then starts chasing you again.",
            sep,
            "Highscores",
            "",
            "After a win or a loss, enter your name",
            "(max 10 characters: letters, digits and spaces).",
            "The top 10 scores are shown in the Scoreboard.",
            "The pause menu has \"Save the score\" to save your",
            "current score without finishing the game.",
            sep,
            "Cheat mode is always on (for reviewers, works during the game)",
            "",
            "1: one extra life",
            "2: invincibility on / off (ghosts wander around)",
            "3: skip the current level",
        ]
        start_pos = (WINDOW_SIZE[0] * 0.25, WINDOW_SIZE[1] * 0.05)
        step = (FONT_SIZE - 15) * 2
        self.image = pygame.Surface(
            (WINDOW_SIZE[0], (len(rules) + 2) * step), pygame.SRCALPHA
            ).convert_alpha()
        for i, rule in enumerate(rules):
            position = (start_pos[0], start_pos[1] + i * step)
            self.image.blit(
                self.font.render(rule, True, "white"),
                dest=(position)
            )
        # self.image = self.background.copy()

    # need to change return type to GameState
    def process(self,
                events: list[pygame.event.Event],
                game_state: GameState,
                screen: pygame.Surface
                ) -> GameState:
        """Handle the input and draw the screen.

        Q, Esc and Enter go back to the menu. W / Up and S / Down and the mouse
        wheel scroll the text. A click on "Back to menu" goes back to the menu.

        Args:
            events: The pygame events of this frame.
            game_state: The shared GameState.
            screen: The surface to draw on.

        Returns:
            The GameState. ``next_module`` is the menu if the player left.
        """
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q or\
                      event.key == pygame.K_ESCAPE or\
                        event.key == pygame.K_RETURN:
                    game_state.gs_update(2)
                    return game_state
                if event.key == pygame.K_w or \
                        event.key == pygame.K_UP:
                    self.scroll_pos += 10
                elif event.key == pygame.K_s or \
                        event.key == pygame.K_DOWN:
                    self.scroll_pos -= 10
            if event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos
                x = int((x - self.dest[0]) / self.scale_factor)
                y = int((y - self.dest[1]) / self.scale_factor)
                if self.go_back.rect.collidepoint(x, y):
                    game_state.gs_update(2)
            if event.type == pygame.MOUSEWHEEL:
                self.scroll_pos += event.y * 10
                # if self.scroll_pos < 0:
                #     self.scroll_pos = 0
            if event.type == pygame.QUIT:
                game_state.quit()
                return game_state
        self._show_me(screen=screen)
        return game_state

    def _show_me(self, screen: pygame.Surface) -> None:
        """Draw the background, the scrolled text and the back button.

        Args:
            screen: The surface to draw on.
        """
        # self._prep_rules()
        screen.blit(self.background, (0, 0))
        screen.blit(self.image, dest=(0, self.scroll_pos))
        screen.blit(self.go_back.image, (0, 0))
