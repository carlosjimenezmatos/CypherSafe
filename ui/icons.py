from PIL import Image, ImageDraw
import customtkinter as ctk


def get_icon(name, color="#FFFFFF", size=20):

    image = Image.new("RGBA", (48, 48))
    draw = ImageDraw.Draw(image)

    if name == "home":
        draw.line(
            [(5, 23), (24, 6), (43, 23)],
            fill=color, width=4
        )
        draw.line(
            [(11, 20), (11, 42), (37, 42), (37, 20)],
            fill=color, width=4
        )
        draw.rectangle(
            (20, 29, 28, 42),
            outline=color, width=3
        )

    elif name == "add":
        draw.rounded_rectangle(
            (6, 6, 42, 42),
            radius=7, outline=color, width=4
        )
        draw.line(
            (24, 14, 24, 34),
            fill=color, width=4
        )
        draw.line(
            (14, 24, 34, 24),
            fill=color, width=4
        )

    elif name == "categories":
        draw.line(
            [(5, 13), (19, 13), (24, 19),
             (43, 19), (43, 40), (5, 40), (5, 13)],
            fill=color, width=4
        )

    elif name == "settings":
        draw.ellipse(
            (9, 9, 39, 39),
            outline=color, width=4
        )
        draw.ellipse(
            (18, 18, 30, 30),
            outline=color, width=4
        )

        for x1, y1, x2, y2 in [
            (24, 2, 24, 9),
            (24, 39, 24, 46),
            (2, 24, 9, 24),
            (39, 24, 46, 24),
            (8, 8, 14, 14),
            (34, 34, 40, 40),
            (8, 40, 14, 34),
            (34, 14, 40, 8)
        ]:
            draw.line(
                (x1, y1, x2, y2),
                fill=color, width=4
            )

    elif name == "logout":
        draw.line(
            [(21, 6), (6, 6), (6, 42), (21, 42)],
            fill=color, width=4
        )
        draw.line(
            (17, 24, 42, 24),
            fill=color, width=4
        )
        draw.line(
            [(32, 14), (42, 24), (32, 34)],
            fill=color, width=4
        )

    elif name == "search":
        draw.ellipse(
            (5, 5, 31, 31),
            outline=color, width=4
        )
        draw.line(
            (28, 28, 43, 43),
            fill=color, width=4
        )

    elif name == "lock":
        draw.arc(
            (12, 3, 36, 30),
            start=180, end=360,
            fill=color, width=5
        )
        draw.rounded_rectangle(
            (7, 20, 41, 45),
            radius=4, fill=color
        )
        draw.ellipse(
            (21, 27, 27, 33),
            fill="#07543F"
        )
        draw.rectangle(
            (23, 31, 25, 38),
            fill="#07543F"
        )

    return ctk.CTkImage(
        light_image=image,
        dark_image=image,
        size=(size, size)
    )