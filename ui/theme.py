
import math
import tkinter as tk
import customtkinter as ctk

from ui.icons import get_icon


# Application colours

PRIMARY = "#07543F"
WHITE = "#FFFFFF"
LIGHT_GREY = "#E5E7EB"
DARK_GREEN = "#172B26"

PRIMARY_HOVER = "#064332"
LIGHT_GREEN = "#F0F7F4"
MUTED_TEXT = "#6B7280"
ERROR = "#DC2626"
ERROR_HOVER = "#B91C1C"
SUCCESS = "#07543F"

WAVE_LIGHT = "#E0EFE8"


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


def create_link(parent, text, command):

    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        fg_color="transparent",
        hover_color=LIGHT_GREEN,
        text_color=PRIMARY,
        font=label_font(),
        height=36
    )


def create_logo(parent, size=64):

    return ctk.CTkLabel(
        parent,
        text="",
        image=get_icon(
            "lock",
            color=PRIMARY,
            size=size
        )
    )


def create_background(parent):

    canvas = tk.Canvas(
        parent,
        bg=WHITE,
        highlightthickness=0,
        borderwidth=0
    )

    canvas.place(
        relwidth=1,
        relheight=1
    )

    def draw_background(event):

        canvas.delete("all")

        width = event.width
        height = event.height

        layers = [
            (0.82, 0.065, 0.4, WAVE_LIGHT),
            (0.91, 0.055, 0.1, PRIMARY)
        ]

        for baseline, amplitude, phase, color in layers:

            points = []

            for x in range(0, width + 1, 4):

                y = height * (
                    baseline
                    - amplitude * math.sin(
                        (x / max(width, 1))
                        * math.pi * 3
                        + phase
                    )
                )

                points.extend([x, y])

            points.extend([
                width, y,
                width, height,
                0, height
            ])

            canvas.create_polygon(
                points,
                fill=color,
                outline=""
            )

    canvas.bind("<Configure>", draw_background)

    return canvas


class PasswordField(ctk.CTkFrame):

    def __init__(self, parent, placeholder=""):

        super().__init__(
            parent,
            fg_color="transparent"
        )

        self.visible = False

        self.entry = create_entry(
            self,
            placeholder=placeholder,
            show="*"
        )

        self.entry.pack(
            side="left",
            fill="x",
            expand=True
        )

        self.toggle = ctk.CTkButton(
            self,
            text="",
            image=get_icon(
                "eye",
                color=PRIMARY,
                size=21
            ),
            width=46,
            height=44,
            fg_color=LIGHT_GREEN,
            hover_color=LIGHT_GREY,
            corner_radius=8,
            command=self.toggle_visibility
        )

        self.toggle.pack(
            side="right",
            padx=(6, 0)
        )

    def toggle_visibility(self):

        self.visible = not self.visible

        self.entry.configure(
            show="" if self.visible else "*"
        )

        self.toggle.configure(
            image=get_icon(
                "eye-off" if self.visible else "eye",
                color=PRIMARY,
                size=21
            )
        )

    def get(self):

        return self.entry.get()

    def clear(self):

        self.entry.delete(0, "end")

        if self.visible:
            self.toggle_visibility()

    def focus_entry(self):

        self.entry.focus_set()


def center_window(window, parent):

    window.update_idletasks()
    parent.update_idletasks()

    width = window.winfo_width()
    height = window.winfo_height()

    x = parent.winfo_rootx() + (
        parent.winfo_width() - width
    ) // 2

    y = parent.winfo_rooty() + (
        parent.winfo_height() - height
    ) // 2

    window.geometry(
        f"+{max(0, x)}+{max(0, y)}"
    )
