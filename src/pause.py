"""The pause menu."""

from .module import Module
from .game_state import GameState
from .button import Button
from .constants import WINDOW_SIZE, PINK
import pygame


class Pause(Module):
    """The pause menu.

    It has four buttons: Continue, Save the score, Back to menu and Exit. W and
    S select a button, Enter chooses it and Q or Esc goes back to the menu. The
    mouse works as well.

    Attributes:
        background: The background picture.
        selected_button: Index of the selected button (used modulo the number
        of buttons).
        image: The picture of the menu as it is drawn now.
        buttons: The buttons of the menu.
        dest: Top-left position of the scaled canvas on the window.
        scale_factor: Ratio between the real window and WINDOW_SIZE.
    """

    def __init__(self,
                 bg: pygame.Surface, dest: tuple[int, int], scale_factor: float
                 ) -> None:
        """Create the pause menu and its buttons.

        Args:
            bg: The background picture.
            dest: Top-left position of the scaled canvas on the window. It is
            used to convert the position of the mouse.
            scale_factor: Ratio between the real window and WINDOW_SIZE.
        """
        self.background = bg
        self.selected_button: int = 0
        self.image: pygame.Surface
        self.buttons: list[Button] = []
        self._create_buttons()
        self.dest = dest
        self.scale_factor = scale_factor

    def process(self,
                events: list[pygame.event.Event],
                gs: GameState,
                screen: pygame.Surface) -> GameState:
        """Handle the input and draw the pause menu.

        Args:
            events: The pygame events of this frame.
            gs: The shared GameState.
            screen: The surface to draw on.

        Returns:
            The GameState. ``next_module`` is changed when a button was chosen,
            or when the player pressed Q or Esc, or closed the window.
        """
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos
                x = int((x - self.dest[0]) / self.scale_factor)
                y = int((y - self.dest[1]) / self.scale_factor)
                for b in self.buttons:
                    if b.rect.collidepoint(x, y):
                        print("Mouse button", b.text, x, y)
                        if b.text == "Exit":
                            gs.gs_update(0)
                        elif b.text == "Continue":
                            gs.gs_update(1)
                        elif b.text == "Save the score":
                            gs.gs_update(6)
                        elif b.text == "Back to menu":
                            gs.gs_update(2)
                        return gs
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w:
                    self.selected_button -= 1
                if event.key == pygame.K_s:
                    self.selected_button += 1
                if event.key == pygame.K_q or event.key == pygame.K_ESCAPE:
                    gs.gs_update(2)
                    return gs
                if event.key == pygame.K_RETURN:
                    selected_button = self.buttons[
                        self.selected_button % len(self.buttons)
                    ]
                    gs.gs_update(selected_button.go_to_module)
                    return gs
            if event.type == pygame.QUIT:
                gs.quit()
                return gs
        self._show_pause_menu(screen)
        return gs

    def _create_buttons(self) -> None:
        """Create the four buttons, one under the other.

        They lead to the game (1), the win/lose screen (6) to save the score,
        the menu (2) and exit (0).
        """
        size: tuple[int, int] = (
            int(WINDOW_SIZE[0] * 0.4), int(WINDOW_SIZE[1] * 0.05)
            )
        buttons = [
            ("Continue", 1),
            ("Save the score", 6),
            ("Back to menu", 2),
            ("Exit", 0)
            ]
        start_position = (size[0] * 0.7, int(WINDOW_SIZE[1] * 0.4))
        step = int(WINDOW_SIZE[1] * 0.1)
        for i, b in enumerate(buttons):
            self.buttons.append(
                Button(
                    b[0],
                    size,
                    (int(start_position[0]), start_position[1] + i * step),
                    b[1]
                    )
            )

    def _render_menu(self) -> None:
        """Draw the menu with the selected button highlighted.

        The selected button gets a pink frame and a cyan label. The result is
        stored in ``self.image``.
        """
        selected = self.selected_button % len(self.buttons)
        base = self.background.copy()
        for i, btn in enumerate(self.buttons):
            btn.update_button_image(selected=(i == selected))
            img = btn.image.copy()
            if i == selected:
                frame = img.get_rect()
                pygame.draw.rect(img, PINK, frame, width=4)
            base.blit(img, btn.rect)
        self.image = base

    def _show_pause_menu(self, screen: pygame.Surface) -> None:
        """Draw the menu and the buttons on the screen.

        Args:
            screen: The surface to draw on.
        """
        self._render_menu()
        screen.blit(self.image, dest=(0, 0))
        for b in self.buttons:
            screen.blit(b.image, dest=b.rect)
