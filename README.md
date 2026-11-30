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
Pacman can be ran with and without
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
- pygame.org
- pydantic.dev

### AI usage
AI was used to generate all pictures and a text for the instruction page.
Also it analyzed .git history and generated summury of who has done what, so the for project management part of the subject is completed.
<!-- How AI was used: for which tasks and which parts of the project. -->

## Configuration

To run a Pacman with your own custom configutration, you need a JSON file what is passed as an argument to the pacman .py/executable.
<!-- Config file structure, every key, default values, comment syntax, faulty-config handling. -->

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
We started with maze creation and Pacman that respects Walls. We placed this into Game class. Later Valentyn made a structure of the project, worked through the game progression, while Bastiaan was buzy with ...