*This project has been created as part of the 42 curriculum by brogaar and vsudak*

# Pac-Man

## Description

<!-- Goal of the project and a brief overview. -->
This is complete and playable Pac-Man game in Python, using
object-oriented programming, a simple graphical library (pygame), and a modular, reusable architecture.
Key skills have been developed:
- Project and team managment
- System architecture
- Work with graphics

## Instructions
Pacman can be ran with or without configuration file
<!-- Installation, compilation and/or execution (Makefile rules, how to launch: python3 pac-man.py config.json). -->
### Installation
make install
### Execution
make run
or
uv python pac-man.py config.json
### Building a package
To create executable package for linux run these commands
- make install
- make build

## Resources

<!-- Classic references (documentation, articles, tutorials). -->
- [PyGame](https://pygame.org)
- [Pydantic](https://pydantic.dev)
- [MD syntax](https://www.markdownguide.org/basic-syntax/)
- peers

### AI usage
AI was used to generate all pictures, the text for the instruction page, the text for the package instructions and docstrings.

Also it analyzed .git history and generated summury of who has done what, so the project management part of the subject is completed.
<!-- How AI was used: for which tasks and which parts of the project. -->

## Configuration

To run a Pacman with your own custom configutration, you need a JSON file what is passed as an argument to the pacman .py/executable.
<!-- Config file structure, every key, default values, comment syntax, faulty-config handling. -->
### Config file example

    {
        "level": ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10"],
        "lives": "1",
        "pacgum": "35",
        "points_per_pacgum": "10",
        "points_per_super_pacgum": "50",
        "points_per_ghost": "200",
        "width": "15",
        "height": "15",
        "seed": "42",
        "level_max_time": "120"
    }

Wrong config file will lead the game to be loaded with default configuration.

## Highscore

<!-- How the highscore system works and why you implemented it this way. -->
Player earns points during the game. When the game is over, he can save the score. scores are saved in JSON file format in the root folder.

## Maze Generation

<!-- How the assigned A-Maze-ing package is used to generate mazes. -->
The given maze gen was imported and instanciated with a given size and seed. Then we are taking the MazeGen.maze(list[list[int]]) and based on each int value we are initing Cells that are taking their palce on our Map 

## Implementation

<!-- Technical summary of your implementation. -->
Lanuage: Python 3

We used pygame as a graphic library. It helped us with collision detection and input capturing. BFS was used for pathfidning.

## General Software Architecture

<!-- High-level overview: modules, classes, and their relationships. -->
We implemented modular structure of the pacman. Our main class is the App. It consists of Modules and owns the main screen. The App controls which module is active. Every module has a method to process game events. Active module blits their image on the main screen. Modules are Game, Menu, ScoreBoard, Pause, Win_Loose.

## Project Management

<!-- Brief overview of how you managed the project + link to the dedicated project management directory. -->
We started with maze creation and Pacman that respects Walls. We placed this into Game class. Later Valentyn made a structure of the project, worked through the game progression, while Bastiaan was buzy with the movement of pacman, the ghosts' spawnpoints and their movements and the handling of each type of colission.