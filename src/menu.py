"""The main menu."""

from .constants import WINDOW_SIZE, PINK
import pygame
from .button import Button
from .game_state import GameState
from .module import Module


class Menu(Module):
    """The main menu with the buttons Start, ScoreBoard, Instructions and Exit.

    W and S select a button, Enter chooses it and Q or Esc exits. The mouse
    works as well.

    Attributes:
        background: The background picture.
        image: The picture of the menu as it is drawn now.
        buttons: The buttons of the menu.
        dest: Top-left position of the scaled canvas on the window.
        scale_factor: Ratio between the real window and WINDOW_SIZE.
        seleceted_button: Index of the selected button. It is used modulo
        the number of buttons, so the selection wraps around.
    """

    def __init__(self,
                 bg: pygame.Surface,
                 dest: tuple[int, int],
                 scale_factor: float) -> None:
        """Create the menu and its buttons.

        Args:
            bg: The background picture.
            dest: Top-left position of the scaled canvas on the window. It is
            used to convert the position of the mouse.
            scale_factor: Ratio between the real window and WINDOW_SIZE.
        """
        self.background = bg
        self.image: pygame.Surface = self.background.copy()
        self.buttons: list[Button] = []
        # self.game = game
        self.dest = dest
        self.scale_factor = scale_factor
        self._create_buttons()
        self.seleceted_button: int = 0
        self._render_menu()

    def _create_buttons(self) -> None:
        """Create the four buttons, one under the other.

        They lead to the game (1), the scoreboard (3), the instructions (4) and
        exit (0).
        """
        size: tuple[int, int] = (
            int(WINDOW_SIZE[0] * 0.4), int(WINDOW_SIZE[1] * 0.05)
            )
        start_position = (int(WINDOW_SIZE[0] * 0.3), int(WINDOW_SIZE[1] * 0.4))
        step = int(WINDOW_SIZE[1] * 0.1)
        start = ("Start", 1)
        score_board = ("ScoreBoard", 3)
        instructions = ("Instructions", 4)
        quit = ("Exit", 0)
        buttons = [start, score_board, instructions, quit]
        for i, b in enumerate(buttons):
            position = (start_position[0], (start_position[1] + i * step))
            self.buttons.append(Button(b[0], size, position, b[1]))

    def _render_menu(self) -> None:
        """Draw the menu with the selected button highlighted.

        The selected button gets a pink frame and a cyan label. The result is
        stored in ``self.image``.
        """
        selected = self.seleceted_button % len(self.buttons)
        base = self.background.copy()
        for i, btn in enumerate(self.buttons):
            btn.update_button_image(selected=(i == selected))
            img = btn.image.copy()
            if i == selected:
                frame = img.get_rect()
                pygame.draw.rect(img, PINK, frame, width=4)
            base.blit(img, btn.rect)
        self.image = base

    # now i want every module.process() return GameState
    def process(
            self,
            ents: list[pygame.event.Event],
            game_state: GameState,
            screen: pygame.Surface
            ) -> GameState:
        """Handle the input and draw the menu.

        Args:
            ents: The pygame events of this frame.
            game_state: The shared GameState.
            screen: The surface to draw on.

        Returns:
            The GameState. ``next_module`` is changed when a button was chosen
            or
            the player quit.
        """
        for event in ents:
            # mouse events handling
            if event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos
                x = int((x - self.dest[0]) / self.scale_factor)
                y = int((y - self.dest[1]) / self.scale_factor)
                for b in self.buttons:
                    if b.rect.collidepoint(x, y):
                        print("Mouse button", b.text, x, y)
                        game_state.gs_update(b.go_to_module)
                        return game_state
            # keyboard events handling
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w:
                    self.seleceted_button -= 1
                elif event.key == pygame.K_s:
                    self.seleceted_button += 1
                if event.key == pygame.K_q or event.key == pygame.K_ESCAPE:
                    game_state.quit()
                    return game_state
                    # return (0, None)
                if event.key == pygame.K_RETURN:
                    print("return")
                    seleceted_button = self.buttons[
                        self.seleceted_button % len(self.buttons)
                    ]
                    game_state.gs_update(seleceted_button.go_to_module)
                    return game_state
            if event.type == pygame.QUIT:
                game_state.quit()
                return game_state
        self._render_menu()
        screen.blit(self.image, dest=(0, 0))
        return game_state
