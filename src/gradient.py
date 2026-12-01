"""Background pictures: a sunset gradient with an optional logo and palms."""

import pygame
# from .constants import WINDOW_SIZE, HEADER_HEIGHT
from .paths import ASSETS_DIR


def _lerp_color(a: tuple[int, int, int], b: tuple[int, int, int],
                t: float) -> tuple[int, int, int]:
    """Blend color a into color b.

    Args:
        a: The (r, g, b) color for t = 0.
        b: The (r, g, b) color for t = 1.
        t: The mix, from 0 (only a) to 1 (only b).

    Returns:
        The mixed (r, g, b) color.
    """
    return (
        int(a[0] + (b[0] - a[0]) * t),
        int(a[1] + (b[1] - a[1]) * t),
        int(a[2] + (b[2] - a[2]) * t),
    )


def _add_palms(surface: pygame.Surface, size: tuple[int, int]) -> None:
    """Draw the three palm trees on a surface.

    Args:
        surface: The surface to draw on.
        size: Size of the surface. The positions of the palms depend on it.

    Raises:
        FileNotFoundError: If a palm picture is missing.
        PermissionError: If a palm picture cannot be read.
    """
    palms = []
    palm_left = (ASSETS_DIR / "palms" / "palm1.png",
                 (-30, size[1] * 0.7))
    palm_mid = (ASSETS_DIR / "palms" / "palm2.png",
                (size[0] * 0.9, size[1] * 0.75))
    palm_right = (ASSETS_DIR / "palms" / "palm3.png",
                  (size[0] * 0.9, size[1] * 0.8))
    palms = [palm_left, palm_mid, palm_right]
    try:
        for p in palms:
            surface.blit(pygame.image.load(p[0]),
                         dest=(p[1]))
    except (FileNotFoundError, PermissionError) as e:
        raise e


def make_gradient(
        size: tuple[int, int], extra: bool = False, palms: bool = False
        ) -> pygame.Surface:
    """Create the sunset background, dark purple on top and pink at the bottom.

    Args:
        size: Width and height of the new surface.
        extra: If True, the FT_PacMan logo is drawn on it (main menu).
        palms: If True, the palm trees are drawn on it.

    Returns:
        The new surface.

    Raises:
        FileNotFoundError: If the logo or a palm picture is missing.
        PermissionError: If the logo or a palm picture cannot be read.
    """
    surface = pygame.Surface(size)
    top = (25, 5, 60)
    bottom = (255, 90, 140)
    for y in range(size[1]):
        color = _lerp_color(top, bottom, y / size[1])
        pygame.draw.line(surface, color, (0, y), (size[0], y))
    if extra:
        logo_path = ASSETS_DIR / "menu" / "FT_PacMan.png"
        try:
            logo = pygame.image.load(logo_path).convert_alpha()
        except (FileNotFoundError, PermissionError) as e:
            raise e
        surface.blit(
            pygame.transform.scale(
                logo,
                (size[0] * 0.4, size[1] * 0.4)
                ),
            (size[0] * 0.3, size[1] * 0.02)
        )
    if palms:
        _add_palms(surface, size)
    return surface
