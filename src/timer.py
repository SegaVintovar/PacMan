"""A timer based on pygame ticks, used for the level time and ghost fear."""

import pygame


class Timer():
    """A timer that can be paused and resumed.

    It stores the moment it was started and a limit in seconds. The time of a
    pause is not counted if ``resume()`` is used. Every level has one for its
    time limit, and one is used for the period in which the ghosts are cowards.

    Attributes:
        level_max_time: The limit, in seconds.
        start_time: Ticks (milliseconds) at the moment of the start.
        paused_time: Ticks at the moment of the last pause.
        working: True while the timer runs.
    """

    def __init__(self, level_max_time: int) -> None:
        """Create a timer that is not started.

        Args:
            level_max_time: The limit, in seconds.
        """
        self.level_max_time = level_max_time
        self.start_time: int = 0
        # when we started a pause
        self.paused_time: int = 0
        self.working: bool = False

    def start_timer(self) -> None:
        """Start the timer. Nothing happens if it is already running."""
        if not self.working:
            self.working = True
            self.start_time = pygame.time.get_ticks()

    def time_since_start(self) -> int:
        """Return the time since the start.

        Returns:
            The whole seconds since the start. A pause that was resumed is not
            counted.
        """
        return int((pygame.time.get_ticks() - self.start_time) / 1000)

    def pause(self) -> None:
        """Pause the timer and remember the moment of the pause."""
        self.working = False
        self.paused_time = pygame.time.get_ticks()

    def resume(self) -> None:
        """Resume the timer after a pause.

        The start time is moved by the length of the pause, so that the pause
        is not counted.
        """
        self.working = True
        now = pygame.time.get_ticks()
        self.start_time += now - self.paused_time

    def isBurned(self) -> bool:
        """Tell whether the time limit is over.

        Returns:
            True if ``level_max_time`` seconds have passed since the start.
        """
        end = self.start_time + self.level_max_time * 1000
        answer: bool = end <= pygame.time.get_ticks()
        # print("burned: ", answer)
        return answer

    def reset(self) -> None:
        """Stop the timer and clear the start time."""
        self.working = False
        self.start_time = 0
