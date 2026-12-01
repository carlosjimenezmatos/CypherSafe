
import customtkinter as ctk

from ui import theme
from categories import categorise_website


class AccountDialog(ctk.CTkToplevel):

    def __init__(self, parent, vault, on_save, entry=None):

        super().__init__(parent)

        self.vault = vault
        self.on_save = on_save
        self.entry = entry
        self.password_visible = False

        self.title(
            "Edit Password" if entry else "Add Password"
        )

        self.geometry("460x560")
        self.resizable(False, False)
        self.configure(fg_color=theme.WHITE)

        self.transient(parent.winfo_toplevel())
        self.grab_set()

        self.build_interface()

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

        ctk.CTkLabel(
            form,
            text="Edit Password" if self.entry
            else "Add Password",
            font=theme.heading_font(),
            text_color=theme.DARK_GREEN
        ).pack(anchor="w", pady=(0, 20))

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

        self.password = self.create_field(
            form,
            "Password",
            "",
            secret=True
        )

        ctk.CTkCheckBox(
            form,
            text="Show password",
            text_color=theme.DARK_GREEN,
            fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
            command=self.toggle_password
        ).pack(anchor="w", pady=(0, 12))

        self.category_label = ctk.CTkLabel(
            form,
            text="Category: Other",
            font=theme.label_font(),
            text_color=theme.PRIMARY
        )

        self.category_label.pack(anchor="w")

        self.website.bind(
            "<KeyRelease>",
            self.update_category
        )

        self.message = ctk.CTkLabel(
            form,
            text="",
            text_color=theme.ERROR,
            font=theme.small_font(),
            wraplength=390
        )

        self.message.pack(fill="x", pady=5)

        if self.entry:

            self.website.insert(
                0, self.entry["website"]
            )

            self.username.insert(
                0, self.entry["username"]
            )

            ctk.CTkLabel(
                form,
                text="Leave password blank to keep "
                     "the existing password.",
                font=theme.small_font(),
                text_color=theme.MUTED_TEXT
            ).pack(anchor="w")

            self.update_category()

        theme.create_button(
            form,
            text="Save Changes" if self.entry
            else "Save Password",
            command=self.save
        ).pack(fill="x", pady=(10, 8))

        ctk.CTkButton(
            form,
            text="Cancel",
            fg_color="transparent",
            hover_color=theme.LIGHT_GREY,
            text_color=theme.DARK_GREEN,
            command=self.destroy
        ).pack(fill="x")

    def create_field(
        self,
        parent,
        label,
        placeholder,
        secret=False
    ):

        ctk.CTkLabel(
            parent,
            text=label,
            font=theme.label_font(),
            text_color=theme.DARK_GREEN
        ).pack(anchor="w")

        entry = theme.create_entry(
            parent,
            placeholder=placeholder,
            show="*" if secret else ""
        )

        entry.pack(fill="x", pady=(4, 12))

        return entry

    def toggle_password(self):

        self.password_visible = not self.password_visible

        self.password.configure(
            show="" if self.password_visible else "*"
        )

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
        password = self.password.get()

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

            self.password.delete(0, "end")
            self.destroy()
            self.on_save()

        except (ValueError, PermissionError) as error:

            self.message.configure(text=str(error))
