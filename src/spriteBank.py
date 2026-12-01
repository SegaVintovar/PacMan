"""Storage of all the loaded sprites."""


from pathlib import Path
import pygame


class SpriteLoadingError(Exception):
    """Raised when a sprite file has a wrong name or type.

    Attributes:
        message: The description of the problem.
        content: The path of the file that caused it.
    """

    def __init__(self, msg: str, file: Path):
        """Create the error.

        Args:
            msg: The description of the problem.
            file: The path of the sprite file.
        """
        self.message = msg
        self.content = file
        super().__init__(self.message)


class SpriteBank:
    """Shared storage of the sprites, by category and key.

    The categories are for example "pacman", "ghost" and "fruit". The data
    lives in a class attribute, so every part of the program sees the same
    sprites and no instance is needed.
    """

    _content: dict[str, dict[str, pygame.Surface]] = {}

    def __len__(self) -> int:
        """Return the number of categories."""
        return len(self._content)

    def __contains__(self, key: str) -> bool:
        """Tell whether a category exists.

        Args:
            key: The name of the category.

        Returns:
            True if the category exists.
        """
        return key in self._content

    @classmethod
    def get_sprites(self, category: str) -> dict[str, pygame.Surface]:
        """Return all the sprites of a category.

        Args:
            category: The name of the category.

        Returns:
            A dict from the key of a sprite to its surface.

        Raises:
            KeyError: If the category does not exist.
        """
        return self._content[category]

    @classmethod
    def get_sprite(self, category: str, key: str) -> pygame.Surface:
        """Return one sprite.

        Args:
            category: The name of the category.
            key: The key of the sprite in that category.

        Returns:
            The surface of the sprite.

        Raises:
            KeyError: If the category or the key does not exist.
        """
        return self._content[category][key]

    @classmethod
    def store(self, category: str, key: str, content: pygame.Surface) -> bool:
        """Store a sprite. An existing sprite with the same key is replaced.

        Args:
            category: The name of the category (it is created if needed).
            key: The key of the sprite in that category.
            content: The surface of the sprite.

        Returns:
            True if the key is new, False if an old sprite was replaced.
        """
        self._content.setdefault(category, {})
        is_new: bool = key not in self._content[category]
        self._content[category][key] = content
        return is_new

    @classmethod
    def delete(self, key: str) -> bool:
        """Remove a whole category with all its sprites.

        Args:
            key: The name of the category.

        Returns:
            True if the category existed.
        """
        return self._content.pop(key, None) is not None
