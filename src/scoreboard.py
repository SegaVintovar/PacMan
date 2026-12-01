"""The scoreboard screen, with the top 10 highscores."""

# from pydantic import BaseModel, Field, model_validator, ConfigDict
from .constants import WINDOW_SIZE, FONT_PATH, FONT_SIZE
from .constants import PINK, CYAN, MAX_SCORES
import pygame
import json
from typing import Any
from .game_state import GameState
from .config import GameConfig
from .button import Button
from .module import Module


class ScoreBoard(Module):
    """The screen that lists the top MAX_SCORES highscores.

    The scores are read from the highscore file (a JSON list of objects with
    the keys "name" and "score") when the player comes from the menu.

    Attributes:
        scores: The scores that are shown, best first.
        config: The game configuration (name of the highscore file).
        background: The background picture.
        image: The picture of the screen as it is drawn now.
        go_back: The "Back to menu" button.
        font: The font of the texts.
        dest: Top-left position of the scaled canvas on the window.
        scale_factor: Ratio between the real window and WINDOW_SIZE.
    """

    def __init__(self,
                 bg: pygame.Surface,
                 config: GameConfig,
                 dest: tuple[int, int],
                 scale_factor: float
                 ) -> None:
        """Create the scoreboard screen.

        Args:
            bg: The background picture.
            config: The game configuration (name of the highscore file).
            dest: Top-left position of the scaled canvas on the window. It is
            used to convert the position of the mouse.
            scale_factor: Ratio between the real window and WINDOW_SIZE.
        """
        self.scores: list[dict[str, Any]] = []
        self.config = config
        self.background = bg
        self.image = self.background.copy()
        self.go_back: Button = Button(
            "Back to menu",
            (int(WINDOW_SIZE[0] * 0.3), int(WINDOW_SIZE[1] * 0.1)),
            (int(WINDOW_SIZE[0] * 0.01), int(WINDOW_SIZE[1] * 0.05)),
            2,
            pygame.color.Color(CYAN))
        self.font: pygame.font.Font = pygame.font.Font(
            FONT_PATH, FONT_SIZE)
        self.dest = dest
        self.scale_factor = scale_factor

    def process(self,
                events: list[pygame.event.Event],
                game_state: GameState,
                screen: pygame.Surface
                ) -> GameState:
        """Handle the input and draw the scoreboard.

        Esc, Q, Enter and the "Back to menu" button go back to the menu. When
        the player comes from the menu, the scores are loaded from the file and
        drawn first.

        Args:
            events: The pygame events of this frame.
            game_state: The shared GameState.
            screen: The surface to draw on.

        Returns:
            The GameState. ``next_module`` is the menu if the player left.
        """
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or\
                  event.key == pygame.K_q or\
                  event.key == pygame.K_RETURN:
                    game_state.gs_update(2)
                    return game_state
            if event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos
                x = int((x - self.dest[0]) / self.scale_factor)
                y = int((y - self.dest[1]) / self.scale_factor)
                if self.go_back.rect.collidepoint(x, y):
                    game_state.gs_update(2)
                    return game_state
            if event.type == pygame.QUIT:
                game_state.next_module = 0
                game_state.running = False
                return game_state
        if game_state.previous == 2:
            self._upload_scores()
            self._fill_image()
            game_state.gs_update(3)
        self.show_me(screen=screen)
        return game_state

    def _fill_image(self) -> None:
        """Draw the list of scores, or "No scores yet", on the background.

        The result is stored in ``self.image``.
        """
        print("fill image: ", self.scores)
        self.image = self.background.copy()
        if self.scores:
            start_pos = (WINDOW_SIZE[0] * 0.3, WINDOW_SIZE[1] * 0.15)
            for i, score in enumerate(self.scores):
                if i == 10:
                    break
                s = score["score"]
                n = score["name"]
                line = self.font.render(
                    f"{n}: {s}", True, PINK
                    )
                position = (
                    start_pos[0], start_pos[1] + i * WINDOW_SIZE[1] * 0.08)
                self.image.blit(line, position)
        else:
            self.image.blit(
                self.font.render("No scores yet", True, PINK, CYAN),
                dest=(WINDOW_SIZE[0] * 0.3, WINDOW_SIZE[1] * 0.4)
            )
        self.image.blit(self.go_back.image, (0, 0))

    def show_me(self, screen: pygame.Surface) -> None:
        """Draw the image of the scoreboard on a surface.

        Args:
            screen: The surface to draw on.
        """
        screen.blit(self.image, dest=(0, 0))

    def add_score(self, score: dict[str, Any]) -> None:
        """Add a score to the list, keep the best ones and redraw the image.

        The list is sorted from best to worst and cut to MAX_SCORES entries.

        Args:
            score: A dict with the keys "name" and "score".
        """
        self.scores.append(score)
        self.scores.sort(key=lambda s: s["score"], reverse=True)
        self.scores = self.scores[:MAX_SCORES]
        self._fill_image()

    # this one is not working as it should
    def save_scores(self) -> None:
        """Write the scores, best first, to the highscore file as JSON.

        A problem with the file is printed and not raised.
        """
        self.scores.sort(key=lambda x: x["score"], reverse=True)
        try:
            with open(self.config.highscore_filename, mode="w") as file:
                json.dump(self.scores, file, indent=4)
        except Exception as e:
            print("Could not save scores: ", str(e))

    def _upload_scores(self) -> None:
        """Load the scores from the highscore file.

        The best MAX_SCORES entries are kept, best first. If the file cannot be
        read or parsed, the error is printed and the list is empty.
        """
        try:
            with open(self.config.highscore_filename, mode="r") as file:
                scores: list[dict[str, Any]] = json.loads(file.read())
            scores.sort(key=lambda s: s["score"], reverse=True)
        except Exception as e:
            print(
                f"Could not upload scores from\
                      {self.config.highscore_filename} file: {str(e)}")
            scores = []
        else:
            print("Scores were uploaded")
        self.scores = scores[:MAX_SCORES]
