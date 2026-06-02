from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget, QTableWidgetItem, QMessageBox, QHeaderView

from app.views.ConductoresWidget_ui import Ui_ConductoresWidget
from app.controllers.ConductorDialogController import ConductorDialogController
from app.services.conductores_service import ConductoresService
from app.utils.language_utils import LanguageService


class ConductoresController(QWidget, Ui_ConductoresWidget):
    
    # ========== SEÑALES ==========
    conductor_creado = Signal(object)
    conductor_actualizado = Signal(str)
    conductor_eliminado = Signal(str)
    conductor_estado_cambiado = Signal(str, str)
    
    def __init__(self, db_connection=None):
        super().__init__()
        self.setupUi(self)
        self._idioma = "Español"
        
        self.service = ConductoresService(db_connection)
        self.lista_conductores = []
        self.cache_conductores = {}
        
        self.configurar_tabla()
        self.cargar_tabla()
        self.conectar_botones()
    
    # =========================================================================
    # HELPER
    # =========================================================================

    def _t(self, key):
        return LanguageService.get_text(key, self._idioma)

    # =========================================================================
    # CONFIGURACIÓN INICIAL
    # =========================================================================
    
    def configurar_tabla(self):
        self.tablaCondcutores.horizontalHeader().setStretchLastSection(False)
        self.tablaCondcutores.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    
    def conectar_botones(self):
        self.btnNuevoConductor.clicked.connect(self.crear_conductor)
        self.btnBorrar.clicked.connect(self.borrar_conductor)
        self.btnEditar.clicked.connect(self.editar_conductor)

    # =========================================================================
    # TRADUCCION DE INTERFAZ
    # =========================================================================

    def actualizar_idioma(self, idioma):
        self._idioma = idioma
        self.label_4.setText(self._t("drivers"))
        self.btnNuevoConductor.setText("+ " + self._t("new"))
        self.btnEditar.setText(self._t("edit"))
        self.btnBorrar.setText(self._t("delete"))

        claves_columnas = {
            0: "name",
            1: "dni",
            2: "license",
            3: "status",
            4: "email",
            5: "phone"
        }
        for col, clave in claves_columnas.items():
            item = self.tablaCondcutores.horizontalHeaderItem(col)
            if item:
                item.setText(self._t(clave))
    
    # =========================================================================
    # GESTIÓN DE TABLA
    # =========================================================================
    
    def cargar_tabla(self):
        self.lista_conductores = self.service.obtener_todos()
        self.cache_conductores = {c.id_conductor: c for c in self.lista_conductores}
        self.tablaCondcutores.setRowCount(0)
        for i, conductor in enumerate(self.lista_conductores):
            self.tablaCondcutores.insertRow(i)
            self.llenar_fila(i, conductor)
    
    def llenar_fila(self, fila, conductor):
        self.tablaCondcutores.setItem(fila, 0, QTableWidgetItem(conductor.nombre))
        self.tablaCondcutores.setItem(fila, 1, QTableWidgetItem(conductor.dni))
        self.tablaCondcutores.setItem(fila, 2, QTableWidgetItem(conductor.licencia))
        self.tablaCondcutores.setItem(fila, 3, QTableWidgetItem(conductor.estado))
        self.tablaCondcutores.setItem(fila, 4, QTableWidgetItem(conductor.email))
        self.tablaCondcutores.setItem(fila, 5, QTableWidgetItem(conductor.telefono))
    
    def agregar_a_tabla(self, conductor):
        self.lista_conductores.append(conductor)
        self.cache_conductores[conductor.id_conductor] = conductor
        nueva_fila = self.tablaCondcutores.rowCount()
        self.tablaCondcutores.insertRow(nueva_fila)
        self.llenar_fila(nueva_fila, conductor)
    
    def actualizar_en_tabla(self, fila, conductor):
        self.lista_conductores[fila] = conductor
        self.cache_conductores[conductor.id_conductor] = conductor
        self.llenar_fila(fila, conductor)
    
    def eliminar_de_tabla(self, id_conductor):
        fila = None
        for i, conductor in enumerate(self.lista_conductores):
            if conductor.id_conductor == id_conductor:
                fila = i
                break
        if fila is None:
            return
        del self.lista_conductores[fila]
        if id_conductor in self.cache_conductores:
            del self.cache_conductores[id_conductor]
        self.tablaCondcutores.removeRow(fila)
    
    # =========================================================================
    # OBTENER SELECCIÓN
    # =========================================================================
    
    def obtener_seleccionado(self):
        fila = self.tablaCondcutores.currentRow()
        if fila == -1:
            QMessageBox.warning(self, self._t("warning"), self._t("select_driver"))
            return None
        return self.lista_conductores[fila]
    
    # =========================================================================
    # CREAR CONDUCTOR
    # =========================================================================
    
    def crear_conductor(self):
        dialog = ConductorDialogController(self)
        if not dialog.exec():
            return
        conductor = dialog.datos_conductor
        valido, mensaje_error = self.service.validar_conductor(conductor)
        if not valido:
            QMessageBox.warning(self, self._t("invalid_data"), mensaje_error)
            return
        password = self.service.generar_password()
        respuesta = QMessageBox.question(
            self,
            self._t("new_driver"),
            f"{self._t('confirm')}\n\n"
            f"{self._t('name')}: {conductor.nombre}\n"
            f"{self._t('email')}: {conductor.email}\n"
            f"Password: {password}\n\n"
            f"⚠️ " + ("Save this password — it won't be shown again."
                       if self._idioma in ("Inglés", "English")
                       else "Guarda esta contraseña, no se podrá ver después.") +
            f"\n\n{self._t('confirm')}?",
            QMessageBox.Yes | QMessageBox.No
        )
        if respuesta != QMessageBox.Yes:
            return
        exito, conductor_creado, mensaje = self.service.crear_conductor(conductor, password)
        if exito:
            QMessageBox.information(
                self,
                self._t("success"),
                f"{self._t('created_successfully')}\n\n"
                f"{self._t('name')}: {conductor_creado.nombre}\n"
                f"{self._t('email')}: {conductor_creado.email}\n"
                f"Password: {password}"
            )
            self.agregar_a_tabla(conductor_creado)
            self.conductor_creado.emit(conductor_creado)
        else:
            QMessageBox.critical(self, self._t("error"), mensaje)
    
    # =========================================================================
    # EDITAR CONDUCTOR
    # =========================================================================
    
    def editar_conductor(self):
        conductor = self.obtener_seleccionado()
        if not conductor:
            return
        fila_actual = self.tablaCondcutores.currentRow()
        estado_anterior = conductor.estado
        dialog = ConductorDialogController(self, conductor_a_editar=conductor)
        if not dialog.exec():
            return
        conductor_editado = dialog.datos_conductor
        valido, mensaje_error = self.service.validar_conductor(conductor_editado)
        if not valido:
            QMessageBox.warning(self, self._t("invalid_data"), mensaje_error)
            return
        exito, mensaje = self.service.actualizar_conductor(conductor_editado)
        if exito:
            self.actualizar_en_tabla(fila_actual, conductor_editado)
            self.conductor_actualizado.emit(conductor_editado.id_conductor)
            if estado_anterior != conductor_editado.estado:
                self.conductor_estado_cambiado.emit(
                    conductor_editado.id_conductor, conductor_editado.estado
                )
            QMessageBox.information(self, self._t("success"), self._t("updated_successfully"))
        else:
            QMessageBox.critical(self, self._t("error"), mensaje)
    
    # =========================================================================
    # BORRAR CONDUCTOR
    # =========================================================================
    
    def borrar_conductor(self):
        conductor = self.obtener_seleccionado()
        if not conductor:
            return
        respuesta = QMessageBox.question(
            self,
            self._t("confirm"),
            f"{self._t('confirm_delete')}\n\n"
            f"{conductor.nombre} ({conductor.dni})\n\n"
            f"⚠️ {self._t('action_cannot_undo')}",
            QMessageBox.Yes | QMessageBox.No
        )
        if respuesta != QMessageBox.Yes:
            return
        exito, mensaje = self.service.eliminar_conductor(conductor.id_conductor)
        if exito:
            self.eliminar_de_tabla(conductor.id_conductor)
            self.conductor_eliminado.emit(conductor.id_conductor)
            QMessageBox.information(self, self._t("success"), self._t("deleted_successfully"))
        else:
            QMessageBox.critical(self, self._t("error"), mensaje)
    
    # =========================================================================
    # SINCRONIZACIÓN CON OTRAS VISTAS
    # =========================================================================
    
    def sincronizar_desde_asignacion(self, id_conductor, nuevo_estado):
        if id_conductor in self.cache_conductores:
            conductor = self.cache_conductores[id_conductor]
            if conductor.estado != nuevo_estado:
                conductor.estado = nuevo_estado
                for i, c in enumerate(self.lista_conductores):
                    if c.id_conductor == id_conductor:
                        self.llenar_fila(i, conductor)
                        break
    
    def recargar_conductor_especifico(self, id_conductor):
        conductor_actualizado = self.service.obtener_por_id(id_conductor)
        if not conductor_actualizado:
            return
        for i, c in enumerate(self.lista_conductores):
            if c.id_conductor == id_conductor:
                self.actualizar_en_tabla(i, conductor_actualizado)
                break
