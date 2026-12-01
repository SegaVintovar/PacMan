"""GameState: the message that the App and the modules pass to each other."""


class GameState():
    """The shared state that tells the App what to do next.

    Every Module receives the same GameState in ``process()`` and changes it to
    ask for another module. The module ids are: 0 = exit, 1 = game, 2 = menu, 3
    = scoreboard, 4 = instructions, 5 = pause and 6 = win/lose screen.

    Attributes:
        next_module: Id of the module to show next.
        previous: Id of the module that was active before.
        running: False when the game has to stop.
        extra: Data for the next module (the score for the win/lose screen).
        win: True if the game was won.
        reload: True if the App has to create a fresh Game.
        player_name: The name entered by the player.
        wasted: True if the "wasted" banner has to be shown.
        busted: True if the "busted" banner has to be shown.
        lvl_completed: True if the "mission passed" banner has to be shown.
    """

    def __init__(self,
                 next_module: int,
                 running: bool,
                 win: bool = False) -> None:
        """Create the state.

        Args:
            next_module: Id of the module to show first.
            running: True if the game is running.
            win: True if the game was won.
        """
        # for now extra is a string, but it maybe changed
        self.next_module = next_module
        self.previous: int = 0
        self.running = running
        self.extra: int = 0
        self.win = win
        self.reload = False
        self.player_name: str = ""
        self.wasted = False
        self.busted = False
        self.lvl_completed = False

    def gs_update(self,
                  next_module: int,
                  extra: int = 0,
                  win: bool = False
                  ) -> None:
        """Ask the App to switch to another module.

        The module that was next until now is remembered as ``previous``. Going
        from the pause screen (5) or the win/lose screen (6) to the menu (2)
        means that the game is over, so ``reload`` is set and the App creates a
        new Game. Asking for module 0 stops the game.

        Args:
            next_module: Id of the module to go to.
            extra: Data for the next module, for example the score. If it is 0
            the old value is kept.
            win: True if the game was won.
        """
        if next_module == 0:
            self.running = False
        # cond when we need to init the game again
        # and game state as well
        if next_module == 2 and (self.next_module == 5 or
                                 self.next_module == 6):
            print("Reload the game!")
            self.reload = True
        self.previous = self.next_module
        self.next_module = next_module
        self.win = win
        if extra:
            self.extra = extra
        # self.wasted = wasted
        # self.busted = busted
        # self.lvl_completed = lvl_completed

    def quit(self) -> None:
        """Ask the App to exit."""
        self.running = False
        self.next_module = 0

    def go_to_game(self) -> None:
        """Ask the App to go to the game module (id 1).

        The state is also marked as running.
        """
        self.previous = self.next_module
        self.next_module = 1
        if not self.running:
            self.running = True
    # def __repr__(self) -> tuple[int, bool, str]:
    #     return (self.next_module, self.running, self.extra)
