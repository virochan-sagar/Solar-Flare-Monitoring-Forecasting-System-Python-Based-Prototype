
import sys

import matplotlib as mpl

# ------------------------------------------------------------------
# COLOR PALETTE (Neutral Obsidian / Carbon Dark — Low Eye Strain)
# ------------------------------------------------------------------
BG = "#09090B"             # True neutral obsidian
SIDEBAR = "#0E0E11"        # Dark carbon rail
SURFACE = "#141418"        # Elevated card surface
SURFACE_ALT = "#1B1B20"    # Secondary row / input surface
SURFACE_HOVER = "#24242B"  # Hover state
BORDER = "#24242B"         # Subtle hairline border
BORDER_ACTIVE = "#383842"  # Active / focused border

TEXT = "#E4E4E7"           # Soft off-white (low glare)
TEXT_SECONDARY = "#9CA3AF" # Calm neutral gray
TEXT_MUTED = "#6B7280"     # Muted gray

# Monochrome SpaceX primary accent + soft desaturated telemetry tones
ACCENT = "#D4D4D8"         # Crisp silver-white for UI controls & primary line
ACCENT_HOVER = "#F4F4F5"
ACCENT_SOFT = "#202026"    # Subtle neutral pill fill

TELEMETRY = "#A1C4D4"      # Soft desaturated steel-ice for chart curves
VIOLET = "#A799C7"         # Muted lavender-gray

SUCCESS = "#5BB98C"        # Soft sage green (no neon glare)
SUCCESS_HOVER = "#4AA378"
SUCCESS_BG = "#14201B"

WARNING = "#D49B4B"        # Soft warm amber
WARNING_BG = "#211B12"

DANGER = "#D96B6B"         # Soft coral red (easy on eyes)
DANGER_HOVER = "#C25959"
DANGER_BG = "#231517"

# ------------------------------------------------------------------
# 4-POINT SPACING GRID & RADII
# ------------------------------------------------------------------
SPACE_1 = 4
SPACE_2 = 8
SPACE_3 = 12
SPACE_4 = 16
SPACE_5 = 20
SPACE_6 = 24
SPACE_8 = 32

RADIUS_CARD = 16
RADIUS_INNER = 12
RADIUS_PILL = 20

# ------------------------------------------------------------------
# TYPOGRAPHY (Apple San Francisco on macOS)
# ------------------------------------------------------------------
IS_MAC = sys.platform == "darwin"
FONT_FAMILY = ".AppleSystemUIFont" if IS_MAC else "Helvetica Neue"
MONO_FAMILY = "SF Mono" if IS_MAC else "Consolas"


def sf_font(size: int, weight: str = "normal", mono: bool = False) -> tuple:
    """Return a Tkinter/CustomTkinter font tuple using Apple SF on macOS."""
    family = MONO_FAMILY if mono else FONT_FAMILY
    if weight == "normal":
        return (family, size)
    return (family, size, weight)


def configure_matplotlib_theme():
    """Apply calm neutral dark telemetry styling globally to Matplotlib."""
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": [
            "SF Pro Display",
            "SF Pro Text",
            "Helvetica Neue",
            "Arial",
            "DejaVu Sans",
        ],
        "axes.edgecolor": BORDER,
        "axes.facecolor": SURFACE,
        "figure.facecolor": SURFACE,
        "text.color": TEXT,
        "axes.labelcolor": TEXT_SECONDARY,
        "xtick.color": TEXT_SECONDARY,
        "ytick.color": TEXT_SECONDARY,
        "grid.color": "#222228",
        "grid.alpha": 0.7,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })
