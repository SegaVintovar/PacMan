class GameState():
    def __init__(self,
                 next_module: int,
                 running: bool,
                 win: bool = False) -> None:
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
                #   busted: bool = False,
                #   wasted: bool = False,
                #   lvl_completed: bool = False
                  ) -> None:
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
        self.running = False
        self.next_module = 0

    def go_to_game(self) -> None:
        self.previous = self.next_module
        self.next_module = 1
        if not self.running:
            self.running = True
    # def __repr__(self) -> tuple[int, bool, str]:
    #     return (self.next_module, self.running, self.extra)
