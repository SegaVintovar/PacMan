"""The win/lose screen: name entry and saving of the score."""

from .module import Module
import pygame
from .game_state import GameState
from .constants import FONT_PATH, FONT_SIZE, WINDOW_SIZE, HEADER_HEIGHT, PINK
import json
from .config import GameConfig
from typing import Any


class ScoreValidationError(Exception):
    """Raised when the highscore file contains invalid data.

    Attributes:
        message: The description of the problem.
    """

    def __init__(self, message: str) -> None:
        """Create the error.

        Args:
            message: The description of the problem.
        """
        self.message = message
        super().__init__(self.message)


# enter your name to add the score with a name to the scoreslist
# how to pass score from here to the
class WinLoose(Module):
    """The screen at the end of a game, where the player saves the score.

    It is also used by "Save the score" in the pause menu. It shows the result
    and lets the player type a name (at most 10 characters: letters, digits and
    spaces). Enter saves the name and the score in the highscore file (the best
    10 are kept) and goes back to the menu. Esc goes back to the menu without
    saving.

    Attributes:
        background: The background picture.
        config: The game configuration (name of the highscore file).
        image: The picture of the screen as it is drawn now.
        name: The name that the player has typed so far.
        font: The font of the normal texts.
        hfont: The bigger font of the header and the name.
        score: Not used at the moment (the score comes in the GameState).
    """

    def __init__(self, bg: pygame.Surface, config: GameConfig) -> None:
        """Create the screen.

        Args:
            bg: The background picture.
            config: The game configuration (name of the highscore file).
        """
        self.background = bg
        self.config = config
        self.image: pygame.Surface = self.background.copy()
        self.name: str = ""
        self.font: pygame.font.Font = pygame.font.Font(FONT_PATH, FONT_SIZE)
        self.hfont: pygame.font.Font = pygame.font.Font(
            FONT_PATH, FONT_SIZE * 2)
        # self.background.blit(
        #     self.font.render(
        #         f"Enter your name: {self.player_name}", True, PINK),
        #     dest=(WINDOW_SIZE[0] * 0.3, WINDOW_SIZE[1] * 0.4)
        # )
        self.score: int = 0
        # self.buttons: Button = []
        # self.image: pygame.Surface = pygame.Surface(
        #     (WINDOW_SIZE[0],
        #      WINDOW_SIZE[1] + HEADER_HEIGHT * 2)
        # )

    # here we need to handle keyboard input
    # start with "" or player name
    # then track all the stuff that came it
    def process(self,
                events: list[pygame.event.Event],
                gs: GameState,
                screen: pygame.Surface) -> GameState:
        """Handle the typing and draw the screen.

        The header depends on the situation: "Congratulations!" after a win,
        "You lost." after a lost game and "Save your current result here" when
        the player comes from the pause menu. The score is read from
        ``gs.extra``.

        Args:
            events: The pygame events of this frame.
            gs: The shared GameState.
            screen: The surface to draw on.

        Returns:
            The GameState. ``next_module`` is the menu after Enter or Esc.
        """
        score = gs.extra
        win = gs.win
        if win:
            header = "Congratulations!"
        else:
            if gs.previous == 1:
                header = "You lost."
            else:
                header = "Save your current result here"
        for event in events:
            if event.type == pygame.KEYDOWN:
                # chars, enter, backspace, delete
                if event.key == pygame.K_ESCAPE:
                    gs.gs_update(2)
                    return gs
                ch: str = event.unicode
                if (ch.isalnum() or ch == " ") and len(self.name) < 10:
                    self.name += ch
                if event.key == pygame.K_RETURN:
                    self._save_score(gs.extra, self.name)
                    self.name = ""
                    gs.gs_update(2)
                    return gs
                if event.key == pygame.K_BACKSPACE:
                    self.name = self.name[:-1]
            if event.type == pygame.QUIT:
                gs.quit()
                return gs
        # name = name if not char else char
        self._update_image(header, score)
        screen.blit(self.image, dest=(0, 0))
        return gs

    def _update_image(self, header: str, score: int) -> None:
        """Draw the header, the typed name and the score on the background.

        The result is stored in ``self.image``.

        Args:
            header: The big title of the screen.
            score: The score to show.
        """
        img_cpy = self.background.copy()
        self.image = img_cpy
        # header
        h = (self.hfont.render(header, True, PINK),
             (WINDOW_SIZE[0] * 0.45, HEADER_HEIGHT))
        # message
        msg = (self.font.render("Now you can save your score", True, PINK),
               (WINDOW_SIZE[0] * 0.35, HEADER_HEIGHT * 3))
        # "Your name: "
        ur_name = (self.font.render("Name: ", True, PINK),
                   (WINDOW_SIZE[0] * 0.1, WINDOW_SIZE[1] // 2))
        # entered text
        ch = (self.hfont.render(self.name, True, PINK),
              (WINDOW_SIZE[0] * 0.4, WINDOW_SIZE[1] // 2))
        # score
        s = (self.font.render(("Your score: " + str(score)), True, "white"),
             (WINDOW_SIZE[0] * 0.4, WINDOW_SIZE[1] * 0.75))
        self.image.blit(h[0], dest=h[1])
        self.image.blit(msg[0], msg[1])
        self.image.blit(ur_name[0], ur_name[1])
        self.image.blit(ch[0], ch[1])
        self.image.blit(s[0], s[1])

    def _upload_scores(self) -> list[dict[str, Any]]:
        """Load the highscores from the file.

        Problems with the file are printed and not raised.

        Returns:
            The scores, best first. The list is empty if the file is missing or
            cannot be read.
        """
        try:
            with open(self.config.highscore_filename, mode="r") as file:
                scores: list[dict[str, Any]] = json.load(file)
                self.validate_scores(scores)
        except (FileNotFoundError, json.JSONDecodeError):
            print("Could not open scores. Continuing with empty score list")
            scores = []
        except ScoreValidationError as e:
            print(str(e))

        if scores:
            scores.sort(key=lambda s: s["score"], reverse=True)
        print("Scores: ", scores)
        return scores

    def validate_scores(self, scores: list[dict[str, int]]) -> None:
        """Check that every entry of the scores has a "score" key.

        The first entry without that key is removed from the list.

        Args:
            scores: The scores that were read from the file.

        Raises:
            ScoreValidationError: If an entry has no "score" key.
        """
        for score in scores:
            if "score" not in score.keys():
                scores.remove(score)
                keys: list[str] = list(score.keys())
                raise ScoreValidationError(f"Invalid key in scores: {keys[0]}")

    def _save_score(self, score: int, name: str) -> None:
        """Add a score to the highscore file and keep the best 10.

        Args:
            score: The score to save.
            name: The name of the player. If it is empty, "Player" is used.
        """
        scores = self._upload_scores()
        scores = [] if not scores else scores
        name = "Player" if not name else name
        scores.append({"score": score, "name": name})
        scores.sort(key=lambda s: s["score"], reverse=True)
        try:
            with open(self.config.highscore_filename, "w") as file:
                json.dump(scores[:10], file, indent=4)
        except Exception as e:
            print("Could not save scores: ", str(e))
