"""ANSI terminal color helpers used to render drone movement output."""

from typing import Dict, Optional, Tuple


class Colors:
    """Look up table of named colors and helper to colorize text.

    Attributes:
        colors: Mapping of lowercase color names to their ``(r, g, b)``
            values.
    """

    def __init__(self) -> None:
        """Build the mapping of supported color names to RGB tuples."""
        self.colors: Dict[str, Tuple[int, int, int]] = {
            "black": (80, 80, 80),
            "white": (255, 255, 255),
            "red": (255, 0, 0),
            "green": (0, 128, 0),
            "lime": (0, 255, 0),
            "blue": (0, 0, 255),
            "navy": (0, 0, 128),
            "cyan": (0, 255, 255),
            "teal": (0, 128, 128),
            "magenta": (255, 0, 255),
            "fuchsia": (255, 0, 255),
            "purple": (128, 0, 128),
            "violet": (238, 130, 238),
            "indigo": (75, 0, 130),
            "pink": (255, 192, 203),
            "hotpink": (255, 105, 180),
            "deeppink": (255, 20, 147),
            "crimson": (220, 20, 60),
            "maroon": (128, 0, 0),
            "darkred": (139, 0, 0),
            "brown": (165, 42, 42),
            "saddlebrown": (139, 69, 19),
            "chocolate": (210, 105, 30),
            "peru": (205, 133, 63),
            "tan": (210, 180, 140),
            "orange": (255, 165, 0),
            "darkorange": (255, 140, 0),
            "coral": (255, 127, 80),
            "tomato": (255, 99, 71),
            "gold": (255, 215, 0),
            "yellow": (255, 255, 0),
            "khaki": (240, 230, 140),
            "olive": (128, 128, 0),
            "olivedrab": (107, 142, 35),
            "yellowgreen": (154, 205, 50),
            "lawngreen": (124, 252, 0),
            "chartreuse": (127, 255, 0),
            "springgreen": (0, 255, 127),
            "forestgreen": (34, 139, 34),
            "darkgreen": (0, 100, 0),
            "lightgreen": (144, 238, 144),
            "turquoise": (64, 224, 208),
            "darkturquoise": (0, 206, 209),
            "skyblue": (135, 206, 235),
            "deepskyblue": (0, 191, 255),
            "dodgerblue": (30, 144, 255),
            "royalblue": (65, 105, 225),
            "steelblue": (70, 130, 180),
            "slateblue": (106, 90, 205),
            "mediumpurple": (147, 112, 219),
            "plum": (221, 160, 221),
            "orchid": (218, 112, 214),
            "lavender": (230, 230, 250),
            "beige": (245, 245, 220),
            "ivory": (255, 255, 240),
            "wheat": (245, 222, 179),
            "silver": (192, 192, 192),
            "gray": (128, 128, 128),
            "darkgray": (169, 169, 169),
            "lightgray": (211, 211, 211),
        }

    def _color_text(self, text: str, color: Optional[str]) -> str:
        """Wrap ``text`` in ANSI escape codes for the given color.

        Args:
            text: The text to colorize.
            color: Name of the color to use (case-insensitive). Falls
                back to white if ``None``, empty, or not recognized.

        Returns:
            The text wrapped in ANSI 24-bit color escape codes.
        """
        r, g, b = self.colors.get((color or "").lower(), (255, 255, 255))
        return f"\033[38;2;{r};{g};{b}m{text}\033[0m"
