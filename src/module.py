"""Abstract base class of the screens of the app."""

from .game_state import GameState
from abc import ABC, abstractmethod
from pygame.event import Event
from pygame import Surface


class Module(ABC):
    """Abstract base class of every screen (game, menu, scoreboard, ...).

    The App calls ``process()`` of the active module every frame.
    """

    def __init__(self) -> None:
        """Create the module. The base class has nothing to set up."""
        pass

    # what if i ll put all data into the GameState
    @abstractmethod
    def process(self,
                events: list[Event],
                game_state: GameState,
                screen: Surface
                ) -> GameState:
        """Handle the events and draw the module.

        Args:
            events: The pygame events of this frame.
            game_state: The shared GameState. The module changes it to ask for
            another module.
            screen: The surface to draw on.

        Returns:
            The GameState.
        """
        pass
