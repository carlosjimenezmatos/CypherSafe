
import sys
import ctypes
import customtkinter as ctk

from tkinter import messagebox
from PIL import ImageTk

from auth import AuthManager
from ui import theme
from ui.icons import create_app_icon
from ui.login import LoginScreen
from ui.setup import SetupScreen
from ui.dashboard import DashboardScreen


class CypherSafeApp(ctk.CTk):

    def __init__(self):

        theme.configure_theme()

        if sys.platform == "win32":

            try:

                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                    "CypherSafe.PasswordManager.1.0"
                )

            except (AttributeError, OSError):

                pass

        super().__init__()

        self.title(
            "CypherSafe - Password Manager"
        )

        self.geometry(
            f"{theme.WINDOW_WIDTH}x{theme.WINDOW_HEIGHT}"
        )

        self.minsize(1050, 740)

        self.configure(
            fg_color=theme.WHITE
        )

        self.app_icon = ImageTk.PhotoImage(
            create_app_icon(),
            master=self
        )

        self.iconphoto(
            True,
            self.app_icon
        )

        self.auth = AuthManager()
        self.current_screen = None

        self.protocol(
            "WM_DELETE_WINDOW",
            self.close_application
        )

        self.show_login()

    def clear_screen(self):

        if self.current_screen is not None:

            self.current_screen.destroy()
            self.current_screen = None

    def show_login(self):

        self.auth.logout()
        self.clear_screen()

        self.current_screen = LoginScreen(
            self,
            self.auth,
            self.show_dashboard,
            self.show_registration
        )

        self.current_screen.pack(
            fill="both",
            expand=True
        )

    def show_registration(self):

        self.auth.logout()
        self.clear_screen()

        self.current_screen = SetupScreen(
            self,
            self.auth,
            self.registration_complete,
            self.show_login
        )

        self.current_screen.pack(
            fill="both",
            expand=True
        )

    def registration_complete(self):

        messagebox.showinfo(
            "Account created",
            "Your account has been created successfully. "
            "You can now log in.",
            parent=self
        )

        self.show_login()

    def show_dashboard(self):

        if not self.auth.is_authenticated():

            self.show_login()
            return

        self.clear_screen()

        self.current_screen = DashboardScreen(
            self,
            self.auth,
            self.show_login
        )

        self.current_screen.pack(
            fill="both",
            expand=True
        )

    def close_application(self):

        self.auth.logout()
        self.destroy()


if __name__ == "__main__":

    app = CypherSafeApp()
    app.mainloop()
