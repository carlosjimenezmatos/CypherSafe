
import customtkinter as ctk

from ui import theme
from ui.icons import get_icon
from categories import categorise_website


class AccountDialog(ctk.CTkToplevel):

    def __init__(
        self,
        parent,
        vault,
        on_save,
        entry=None
    ):

        super().__init__(parent)

        self.vault = vault
        self.on_save = on_save
        self.entry = entry

        self.title(
            "Edit Password" if entry
            else "Add Password"
        )

        self.geometry("480x570")
        self.resizable(False, False)
        self.configure(fg_color=theme.WHITE)

        self.transient(parent.winfo_toplevel())

        self.build_interface()

        theme.center_window(
            self,
            parent.winfo_toplevel()
        )

        self.grab_set()
        self.website.focus_set()

    def build_interface(self):

        form = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        form.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=25
        )

        header = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            pady=(0, 4)
        )

        ctk.CTkLabel(
            header,
            text="",
            image=get_icon(
                "edit" if self.entry else "add",
                color=theme.PRIMARY,
                size=30
            )
        ).pack(
            side="left",
            padx=(0, 12)
        )

        ctk.CTkLabel(
            header,
            text="Edit Password" if self.entry
            else "Add Password",
            font=theme.heading_font(),
            text_color=theme.DARK_GREEN
        ).pack(side="left")

        ctk.CTkLabel(
            form,
            text="Update your saved credentials."
            if self.entry
            else "Store a new credential in your secure vault.",
            font=theme.small_font(),
            text_color=theme.MUTED_TEXT
        ).pack(
            anchor="w",
            pady=(0, 18)
        )

        self.website = self.create_field(
            form,
            "Website",
            "e.g. instagram.com"
        )

        self.username = self.create_field(
            form,
            "Username or email",
            "Enter username or email"
        )

        ctk.CTkLabel(
            form,
            text="Password",
            font=theme.label_font(),
            text_color=theme.DARK_GREEN
        ).pack(anchor="w")

        self.password_field = theme.PasswordField(
            form,
            placeholder=(
                "Enter new password"
                if self.entry
                else "Enter password"
            )
        )

        self.password_field.pack(
            fill="x",
            pady=(4, 10)
        )

        if self.entry:

            ctk.CTkLabel(
                form,
                text="Leave blank to keep the existing password.",
                font=theme.small_font(),
                text_color=theme.MUTED_TEXT
            ).pack(
                anchor="w",
                pady=(0, 8)
            )

        category_box = ctk.CTkFrame(
            form,
            fg_color=theme.LIGHT_GREEN,
            corner_radius=8
        )

        category_box.pack(
            fill="x",
            pady=(5, 8)
        )

        ctk.CTkLabel(
            category_box,
            text="",
            image=get_icon(
                "categories",
                color=theme.PRIMARY,
                size=20
            )
        ).pack(
            side="left",
            padx=(12, 8),
            pady=10
        )

        self.category_label = ctk.CTkLabel(
            category_box,
            text="Category: Other",
            font=theme.label_font(),
            text_color=theme.PRIMARY
        )

        self.category_label.pack(
            side="left",
            pady=10
        )

        self.website.bind(
            "<KeyRelease>",
            self.update_category
        )

        self.message = ctk.CTkLabel(
            form,
            text="",
            text_color=theme.ERROR,
            font=theme.small_font(),
            wraplength=400
        )

        self.message.pack(fill="x")

        if self.entry:

            self.website.insert(
                0,
                self.entry["website"]
            )

            self.username.insert(
                0,
                self.entry["username"]
            )

            self.update_category()

        theme.create_button(
            form,
            text="Save Changes" if self.entry
            else "Save Password",
            command=self.save
        ).pack(
            fill="x",
            pady=(8, 5)
        )

        theme.create_link(
            form,
            text="Cancel",
            command=self.destroy
        ).pack(fill="x")

        self.password_field.entry.bind(
            "<Return>",
            lambda event: self.save()
        )

    def create_field(
        self,
        parent,
        label,
        placeholder
    ):

        ctk.CTkLabel(
            parent,
            text=label,
            font=theme.label_font(),
            text_color=theme.DARK_GREEN
        ).pack(anchor="w")

        entry = theme.create_entry(
            parent,
            placeholder=placeholder
        )

        entry.pack(
            fill="x",
            pady=(4, 12)
        )

        return entry

    def update_category(self, event=None):

        category = categorise_website(
            self.website.get()
        )

        self.category_label.configure(
            text=f"Category: {category}"
        )

    def save(self):

        website = self.website.get()
        username = self.username.get()
        password = self.password_field.get()

        try:

            if self.entry:

                updated = self.vault.update_password(
                    self.entry["id"],
                    website,
                    username,
                    password or None
                )

                if not updated:

                    raise ValueError("Entry not found.")

            else:

                self.vault.add_password(
                    website,
                    username,
                    password
                )

            self.password_field.clear()

            self.destroy()
            self.on_save()

        except (ValueError, PermissionError) as error:

            self.message.configure(
                text=str(error)
            )
