from .constants import WINDOW_SIZE


def canvass_dest(
        screen_size: tuple[int, int]
        ) -> tuple[tuple[int, int], tuple[int, int], float]:
    """
   Taking current screen size and returns scale factor,
   canvas_size and destination to blit the WINDOW we were working with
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
