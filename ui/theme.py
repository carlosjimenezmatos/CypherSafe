
import customtkinter as ctk


# Application colours
PRIMARY = "#07543F"
WHITE = "#FFFFFF"
LIGHT_GREY = "#E5E7EB"
DARK_GREEN = "#172B26"

# Supporting colours
PRIMARY_HOVER = "#064332"
LIGHT_GREEN = "#F0F7F4"
MUTED_TEXT = "#6B7280"
ERROR = "#DC2626"
ERROR_HOVER = "#B91C1C"
SUCCESS = "#07543F"

# Application settings
APP_NAME = "CypherSafe"
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 760
CORNER_RADIUS = 8

FONT_FAMILY = "Inter"


def configure_theme():
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("green")


def heading_font():
    return ctk.CTkFont(
        family=FONT_FAMILY,
        size=28,
        weight="bold"
    )


def subheading_font():
    return ctk.CTkFont(
        family=FONT_FAMILY,
        size=20,
        weight="bold"
    )


def description_font():
    return ctk.CTkFont(
        family=FONT_FAMILY,
        size=16
    )


def label_font():
    return ctk.CTkFont(
        family=FONT_FAMILY,
        size=14
    )


def input_font():
    return ctk.CTkFont(
        family=FONT_FAMILY,
        size=14
    )


def button_font():
    return ctk.CTkFont(
        family=FONT_FAMILY,
        size=16,
        weight="bold"
    )


def small_font():
    return ctk.CTkFont(
        family=FONT_FAMILY,
        size=12
    )


def create_button(parent, text, command=None, **kwargs):

    options = {
        "fg_color": PRIMARY,
        "hover_color": PRIMARY_HOVER,
        "text_color": WHITE,
        "font": button_font(),
        "corner_radius": CORNER_RADIUS,
        "height": 44
    }

    options.update(kwargs)

    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        **options
    )


def create_entry(parent, placeholder="", **kwargs):

    options = {
        "placeholder_text": placeholder,
        "fg_color": WHITE,
        "border_color": LIGHT_GREY,
        "border_width": 1,
        "text_color": DARK_GREEN,
        "placeholder_text_color": MUTED_TEXT,
        "font": input_font(),
        "corner_radius": CORNER_RADIUS,
        "height": 44
    }

    options.update(kwargs)

    return ctk.CTkEntry(parent, **options)
