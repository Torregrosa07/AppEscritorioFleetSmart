from PySide6.QtWidgets import QApplication, QDialog, QMessageBox
from app.views.SettingsDialog_ui import Ui_SettingsDialog
from app.styles.style_manager import StyleManager
from app.utils.language_utils import LanguageService
from geopy.geocoders import Nominatim

class SettingsController(QDialog, Ui_SettingsDialog):
    def __init__(self, parent=None, app_state=None):
        super().__init__(parent)
        self.setupUi(self)
        self.app_state = app_state
        self.nuevos_datos = None

        # Inicializar geolocalizador
        self.geolocator = Nominatim(user_agent="fleetsmart_app")

        # Cargar valores actuales
        if self.app_state:
            self.cargar_datos_actuales()

        # Traducir el propio diálogo al idioma actual
        self._traducir_dialogo()

        self.btnGuardar.clicked.connect(self.guardar_cambios)
        self.btnCancelar.clicked.connect(self.reject)

    def _traducir_dialogo(self):
        """Traduce las etiquetas y botones del diálogo al idioma del app_state."""
        idioma = self.app_state.get("language", "Español") if self.app_state else "Español"
        t = lambda key: LanguageService.get_text(key, idioma)

        self.setWindowTitle("FleetSmart – " + t("settings"))
        self.lblTema.setText(t("theme") + ":")
        self.lblIdioma.setText(t("language") + ":")
        self.lblDireccion.setText(t("company_address") + ":")
        self.btnGuardar.setText(t("save"))
        self.btnCancelar.setText(t("cancel"))

        # Traducir opciones del combo de tema
        # Índice 0 = Claro/Light, índice 1 = Oscuro/Dark
        self.cbTema.setItemText(0, t("light"))
        self.cbTema.setItemText(1, t("dark"))

        # Traducir opciones del combo de idioma
        # Índice 0 = Español/Spanish, índice 1 = Inglés/English
        self.cbIdioma.setItemText(0, t("spanish"))
        self.cbIdioma.setItemText(1, t("english"))

    def cargar_datos_actuales(self):
        """Selecciona en los combos los valores guardados en app_state."""
        idioma = self.app_state.get("language", "Español")

        # --- Tema ---
        tema = self.app_state.get("theme", "Oscuro")
        # Buscamos por valor interno (siempre en español, que es como lo guardamos)
        idx_tema = 0 if tema in ("Claro", "Light") else 1
        self.cbTema.setCurrentIndex(idx_tema)

        # --- Idioma ---
        idx_idioma = 0 if idioma in ("Español", "Spanish") else 1
        self.cbIdioma.setCurrentIndex(idx_idioma)

        # --- Dirección ---
        direccion = self.app_state.get("empresa_direccion", "")
        self.leDireccion.setText(direccion)

    def guardar_cambios(self):
        idioma_actual = self.app_state.get("language", "Español") if self.app_state else "Español"
        t = lambda key: LanguageService.get_text(key, idioma_actual)

        # Leer tema: guardamos siempre en español internamente para que
        # StyleManager (que espera "Claro"/"Oscuro") funcione sin cambios.
        idx_tema = self.cbTema.currentIndex()
        nuevo_tema = "Claro" if idx_tema == 0 else "Oscuro"
        app = QApplication.instance()
        StyleManager.aplicar_tema(app, nuevo_tema)

        # Leer idioma: guardamos siempre en español internamente
        idx_idioma = self.cbIdioma.currentIndex()
        nuevo_idioma = "Español" if idx_idioma == 0 else "Inglés"

        # Geocodificar dirección
        direccion = self.leDireccion.text().strip()
        coords = None
        if direccion:
            try:
                location = self.geolocator.geocode(direccion)
                if location:
                    coords = [location.latitude, location.longitude]
                else:
                    QMessageBox.warning(
                        self,
                        t("warning"),
                        t("address_not_found") if "address_not_found" in {} else
                        ("Address not found on the map."
                         if nuevo_idioma == "Inglés"
                         else "No pudimos localizar esa dirección en el mapa.")
                    )
                    return
            except Exception as e:
                print(f"Error geocoding: {e}")

        self.nuevos_datos = {
            "theme": nuevo_tema,
            "language": nuevo_idioma,
            "empresa_direccion": direccion,
            "empresa_coords": coords
        }

        self.accept()
