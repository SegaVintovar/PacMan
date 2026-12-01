"""Entry point of the Pac-Man game.

Run it with ``python3 pac-man.py config.json``. The script validates the
command line, builds the GameConfig (falling back to the default values when
the file is unusable), creates the App and runs the main loop until the player
quits.
"""

from src.app import App
import pygame
import sys
from src.config import GameConfig
from src.constants import FPS


def main() -> None:
    """Validate the arguments, create the App and run the game loop.

    Exactly one argument is expected: the path of a ``.json`` config file. If
    it is missing, has the wrong extension or cannot be validated, the reason
    is printed and the game starts with the default GameConfig. If the App
    cannot be created (for example a missing asset), the error is printed and
    the program exits with status 1.

    Once per frame the loop gives the pygame events to App.process(), limits
    the speed to FPS and refreshes the display. It stops when process() returns
    False, and pygame is shut down.
    """
    try:
        if len(sys.argv) != 2:
            raise Exception(
                "The game has to be launched as: \
                    $python pac-man.py config.json" +
                "\n Probably the argument is missing")
        if not sys.argv[1].endswith(".json"):
            raise Exception("The config file has to be .json format")
        config = GameConfig(sys.argv[1])
        print(f"{sys.argv[1]} is validated!")
    except Exception as e:
        print("Could not validate given config file", str(e))
        print("Launching the game with default config")
        config = GameConfig()
    try:
        mygame = App(config)
    except FileNotFoundError as e:
        print("Instantiation of the App failed due to missing file\n", str(e))
        sys.exit(1)
    except Exception as e:
        print("Could not init the App", repr(e))
        sys.exit(1)
    running: bool = True
    while running:
        running = mygame.process(pygame.event.get())
        mygame.clock.tick(FPS)
        pygame.display.update()
    pygame.quit()


if __name__ == "__main__":
    main()
