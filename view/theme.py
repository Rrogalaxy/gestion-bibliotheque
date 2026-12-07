"""Design tokens extracted from the Figma file « Maquette – Gestion de bibliothèque »."""

import tkinter.font as tkfont

import customtkinter as ctk

# ── Couleurs (variables Figma color/*) ────────────────────────────────────────
BG = "#f5efe3"  # color/bg
SURFACE = "#fbf8f1"  # color/surface
ALT = "#efe7d6"  # color/alt
BORDER = "#ddd2ba"  # color/border
TEXT = "#2b2a24"  # color/text
TEXT2 = "#6e6857"  # color/text2
WHITE = "#ffffff"  # color/white

GREEN = "#3f6b4e"  # color/green
GREEN_DARK = "#2c4f39"  # color/greendark
GREEN_LIGHT = "#dce8dc"  # color/greenlight
AMBER = "#9a6a12"  # color/amber
AMBER_LIGHT = "#f6e8c8"  # color/amberlight
RED = "#b4472f"  # color/red
RED_LIGHT = "#f6ddd5"  # color/redlight

PLACEHOLDER = "#c9b79c"  # image de remplacement (couvertures)

# États « hover » (non définis dans Figma, dérivés des couleurs ci-dessus)
GREEN_HOVER = "#345a42"
RED_HOVER = "#9b3b27"
RED_LIGHT_HOVER = "#efcbbf"

# ── Polices : Inter (texte) + Lora (titres) ──────────────────────────────────
_SANS = "Inter"
_SERIF = "Lora"


def init_fonts():
    """À appeler une fois la fenêtre racine créée : choisit une police de repli si besoin."""
    global _SANS, _SERIF
    families = set(tkfont.families())
    for candidate in ("Inter", "Segoe UI", "Helvetica Neue", "Helvetica"):
        if candidate in families:
            _SANS = candidate
            break
    for candidate in ("Lora", "Georgia", "Times New Roman", "Times"):
        if candidate in families:
            _SERIF = candidate
            break


def font(size=14, weight="normal"):
    return ctk.CTkFont(family=_SANS, size=size, weight=weight)


def serif(size=30, weight="bold"):
    return ctk.CTkFont(family=_SERIF, size=size, weight=weight)
