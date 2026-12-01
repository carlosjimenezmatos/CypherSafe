
from PIL import Image, ImageDraw
import customtkinter as ctk


def draw_icon(name, color="#FFFFFF"):

    image = Image.new("RGBA", (96, 96))
    draw = ImageDraw.Draw(image)

    if name == "home":
        draw.line(
            [(10, 46), (48, 12), (86, 46)],
            fill=color, width=7
        )
        draw.line(
            [(22, 40), (22, 84), (74, 84), (74, 40)],
            fill=color, width=7
        )
        draw.rectangle(
            (40, 58, 56, 84),
            outline=color, width=5
        )

    elif name == "add":
        draw.rounded_rectangle(
            (12, 12, 84, 84),
            radius=14, outline=color, width=7
        )
        draw.line((48, 28, 48, 68), fill=color, width=7)
        draw.line((28, 48, 68, 48), fill=color, width=7)

    elif name == "categories":
        draw.line(
            [(10, 26), (38, 26), (48, 38),
             (86, 38), (86, 80), (10, 80), (10, 26)],
            fill=color, width=7
        )

    elif name == "settings":
        draw.ellipse(
            (18, 18, 78, 78),
            outline=color, width=7
        )
        draw.ellipse(
            (36, 36, 60, 60),
            outline=color, width=6
        )

        for points in [
            (48, 4, 48, 18),
            (48, 78, 48, 92),
            (4, 48, 18, 48),
            (78, 48, 92, 48),
            (16, 16, 28, 28),
            (68, 68, 80, 80),
            (16, 80, 28, 68),
            (68, 28, 80, 16)
        ]:
            draw.line(points, fill=color, width=7)

    elif name == "logout":
        draw.line(
            [(42, 12), (12, 12), (12, 84), (42, 84)],
            fill=color, width=7
        )
        draw.line((34, 48, 84, 48), fill=color, width=7)
        draw.line(
            [(64, 28), (84, 48), (64, 68)],
            fill=color, width=7
        )

    elif name == "search":
        draw.ellipse(
            (10, 10, 62, 62),
            outline=color, width=7
        )
        draw.line((56, 56, 86, 86), fill=color, width=7)

    elif name == "lock":
        draw.arc(
            (24, 6, 72, 60),
            start=180,
            end=360,
            fill=color,
            width=9
        )
        draw.rounded_rectangle(
            (14, 40, 82, 90),
            radius=8,
            fill=color
        )

        keyhole = (
            "#07543F"
            if color.upper() == "#FFFFFF"
            else "#FFFFFF"
        )

        draw.ellipse((42, 52, 54, 64), fill=keyhole)
        draw.rectangle((46, 60, 50, 76), fill=keyhole)

    elif name in ("eye", "eye-off"):

        draw.arc(
            (8, 18, 88, 78),
            start=190,
            end=350,
            fill=color,
            width=6
        )

        draw.arc(
            (8, 18, 88, 78),
            start=10,
            end=170,
            fill=color,
            width=6
        )

        draw.ellipse(
            (36, 36, 60, 60),
            outline=color,
            width=6
        )

        if name == "eye-off":
            draw.line(
                (12, 12, 84, 84),
                fill=color,
                width=7
            )

    elif name == "edit":
        draw.line(
            [(18, 78), (28, 52), (70, 10),
             (86, 26), (44, 68), (18, 78)],
            fill=color,
            width=6
        )

    elif name == "delete":
        draw.line((14, 24, 82, 24), fill=color, width=7)
        draw.line((34, 12, 62, 12), fill=color, width=7)
        draw.rounded_rectangle(
            (22, 24, 74, 86),
            radius=6,
            outline=color,
            width=6
        )
        draw.line((40, 38, 40, 72), fill=color, width=5)
        draw.line((56, 38, 56, 72), fill=color, width=5)

    return image


def get_icon(name, color="#FFFFFF", size=20):

    image = draw_icon(name, color)

    return ctk.CTkImage(
        light_image=image,
        dark_image=image,
        size=(size, size)
    )


def create_app_icon():

    image = Image.new("RGBA", (256, 256))
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle(
        (8, 8, 248, 248),
        radius=48,
        fill="#07543F"
    )

    lock = draw_icon("lock", "#FFFFFF")
    lock = lock.resize(
        (150, 150),
        Image.Resampling.LANCZOS
    )

    image.alpha_composite(lock, (53, 53))

    return image
