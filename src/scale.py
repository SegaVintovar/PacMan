"""Helper that fits the fixed-size game canvas to the real screen."""

from .constants import WINDOW_SIZE


def canvass_dest(
        screen_size: tuple[int, int]
        ) -> tuple[tuple[int, int], tuple[int, int], float]:
    """Compute how the WINDOW_SIZE canvas fits on the real screen.

    The canvas is scaled by one factor (the aspect ratio is kept) so that it
    fits completely. It is centered horizontally and put at the top.

    Args:
        screen_size: Width and height of the real screen, in pixels.

    Returns:
        A tuple (canvas_size, dest, scale_factor): the size of the scaled
        canvas, its top-left position on the screen, and the scale factor.
    """
    width, height = screen_size
    scale_factor = min(
        height / WINDOW_SIZE[1], width / WINDOW_SIZE[0]
        )
    canvas_size = (
        int(WINDOW_SIZE[0] * scale_factor),
        int(WINDOW_SIZE[1] * scale_factor)
        )
    dest = (((width - canvas_size[0]) // 2), 0)
    return (canvas_size, dest, scale_factor)
