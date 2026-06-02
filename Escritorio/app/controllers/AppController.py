from PySide6.QtWidgets import QApplication, QMessageBox

from app.controllers.LoginController import LoginController
from app.controllers.MainController import MainWindowController
from app.styles.style_manager import StyleManager
from app.services.settings_service import SettingsService

class AppController:
    def __init__(self):
        self.settings_service = SettingsService()
        
        self.app_state = self.settings_service.app_state
        
        app = QApplication.instance()
        StyleManager.aplicar_tema(app, self.app_state.get("theme", "Oscuro"))

        self.login_window = LoginController()
        self.login_window.login_success.connect(self.abrir_menu_principal)
        self.login_window.show()

        self.main_window = None

    def abrir_menu_principal(self, user_data):
        
        if user_data['rol'] != 'gestor':
            QMessageBox.warning(
                self.login_window,
                "Access Denied",
                "This application is for fleet managers only.\n"
                "Drivers must use the mobile application."
            )
            return
        
        self.app_state["user"] = user_data
        self.login_window.close()
        self.main_window = MainWindowController(self.app_state, self.settings_service)
        
        self.main_window.resize(1280, 800)
        
        screen_geometry = QApplication.primaryScreen().availableGeometry()
        x = (screen_geometry.width() - 1280) // 2
        y = (screen_geometry.height() - 800) // 2
        self.main_window.move(x, y)
        
        self.main_window.show()
