from .constants import WINDOW_SIZE


def scalef_canvass_dest(
        screen_size: tuple[int, int]
        ) -> tuple[float, tuple[int, int], tuple[int, int]]:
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
    return (scale_factor, canvas_size, dest)
