"""Game configuration: reading the JSON file, validation and defaults."""

from pydantic import BaseModel, Field, model_validator
from typing import Any
import json
from .paths import PROJECT_DIR
from pathlib import Path


class GameConfig(BaseModel):
    """The game settings, read from a JSON file that may contain comments.

    It is a pydantic model: every field has a default value and a constraint
    (for example ``lives`` has to be greater than 0). Unknown keys are ignored.
    If the file is missing or is not valid JSON, the default values are used.
    If a value breaks a constraint, pydantic raises a ValidationError, and the
    caller (pac-man.py) then falls back to ``GameConfig()`` with the defaults.

    Attributes:
        highscore_filename: Path of the JSON file with the highscores
        (default: scores.json in the project root).
        level: Names of the levels (at least 10, no duplicates).
        lives: Lives at the start of the game (greater than 0).
        pacgum: Number of gums per level, the 4 super-pacgums included
        (greater than 4, smaller than width * height).
        points_per_pacgum: Score for a pacgum (0 or more).
        points_per_super_pacgum: Score for a super-pacgum (0 or more).
        points_per_ghost: Score for an edible ghost (0 or more).
        width: Width of the maze, in cells (6 to 42).
        height: Height of the maze, in cells (6 to 42).
        seed: Seed of the maze of the first level (greater than 0).
        level_max_time: Time limit of a level, in seconds (greater than 0).
    """

    highscore_filename: Path = Field(default=PROJECT_DIR / "scores.json")
    level: list[str] = Field(
        min_length=10,
        default=["1", "2", "3", "4", "5", "6", "7", "8", "9", "10"]
        )
    lives: int = Field(gt=0, default=3)
    pacgum: int = Field(gt=4, default=42)
    points_per_pacgum: int = Field(ge=0, default=10)
    points_per_super_pacgum: int = Field(ge=0, default=50)
    points_per_ghost: int = Field(ge=0, default=200)
    width: int = Field(gt=5, le=42, default=15)
    height: int = Field(gt=5, le=42, default=15)
    seed: int = Field(gt=0, default=42)
    level_max_time: int = Field(
        gt=0,
        description="Max time per level, in seconds",
        default=90
        )
    # BaseModel attribute
    model_config = {"extra": "ignore"}

    def __init__(self, config_file_path: str | None = None) -> None:
        """Read the config file, if one is given, and validate the values.

        Args:
            config_file_path: Path of the ``.json`` config file. If it is None,
            or the file cannot be read or parsed, the default values are
            used.

        Raises:
            pydantic.ValidationError: If a value has the wrong type or is out
                of
            its allowed range.
        """
        if config_file_path:
            data = self._read_file(Path(config_file_path))
            super().__init__(**data)
        else:
            super().__init__()

    @staticmethod
    def _read_file(config_file_path: Path) -> Any:
        """Read a JSON file that may contain comments.

        Lines that start with ``#`` or ``//`` and ``/* ... */`` blocks are
        removed before the text is parsed. Errors (file cannot be read, invalid
        JSON, the top level is not an object) are printed, and an empty dict is
        returned, so that the default values are used.

        Args:
            config_file_path: Path of the config file.

        Returns:
            The parsed JSON object, or an empty dict if anything went wrong.
        """
        data = ""
        multiline_comment = False
        try:
            with open(config_file_path, "r") as file:
                data_lines = file.read().splitlines(keepends=True)
        except Exception as e:
            print(f"Could not read config file: {str(e)}")
            data_lines = []
        for line in data_lines:
            line = line.strip()
            if not multiline_comment:
                if (line.startswith("#") or line.startswith("//") or
                   (line.startswith("/*") and "*/" in line)):
                    continue
                elif line.startswith("/*") and "*/" not in line:
                    # then we are looking for endwith("*/")
                    multiline_comment = True
                    continue
                else:
                    data += line + "\n"
            else:
                if line.endswith("*/"):
                    multiline_comment = False
        try:
            json_data = json.loads(data)
        except (OSError, ValueError) as e:
            print("\nJSON file load error:", str(e))
            print("\nFalling back to the default values")
            json_data = {}

        if not isinstance(json_data, dict):
            print("Config error: the file must contain a JSON object { ... }")
            print("Using default configuration")
            json_data = {}
        return json_data

    @model_validator(mode="after")
    def _check_config(self) -> "GameConfig":
        """Check the rules that involve more than one field.

        It is a pydantic validator that runs after the checks of the single
        fields.

        Returns:
            The config itself, when it is valid.

        Raises:
            ValueError: If the level names contain duplicates, if there are no
            levels, or if pacgum is not smaller than width * height.
        """
        if len(set(self.level)) != len(self.level):
            raise ValueError("level contains duplicates")
        if not self.level:
            raise ValueError("there has to be at least one level")
        if self.pacgum >= self.width * self.height:
            raise ValueError(
                "pacgum count cannot exceed the number of grid cells")
        return self
