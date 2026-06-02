
from PySide6.QtWidgets import QWidget, QTableWidgetItem, QMessageBox, QHeaderView
from PySide6.QtCore import Signal

from app.views.VehiculosWidget_ui import Ui_VehiculosWidget
from app.controllers.VehiculoDialogController import VehiculoDialogController
from app.services.vehiculos_service import VehiculosService
from app.utils.language_utils import LanguageService

class VehiclesController(QWidget, Ui_VehiculosWidget):
    
    # ========== SEÑALES ==========
    vehiculo_creado = Signal(object)
    vehiculo_actualizado = Signal(str)
    vehiculo_eliminado = Signal(str)
    vehiculo_estado_cambiado = Signal(str, str)
    
    def __init__(self, db_connection=None, app_state=None):
        super().__init__()
        self.setupUi(self)
        self.app_state = app_state
        self._idioma = "Español"
        
        self.service = VehiculosService(db_connection)
        self.lista_vehiculos = []
        self.cache_vehiculos = {}
        
        self.configurar_tabla()
        self.cargar_tabla()
        self.conectar_botones()
    
    # =========================================================================
    # HELPER: idioma actual y shorthand de traducción
    # =========================================================================

    def _t(self, key):
        return LanguageService.get_text(key, self._idioma)

    # =========================================================================
    # CONFIGURACIÓN INICIAL
    # =========================================================================
    
    def configurar_tabla(self):
        self.tablaVehiculos.horizontalHeader().setStretchLastSection(False)
        self.tablaVehiculos.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    
    def conectar_botones(self):
        self.btnNuevoVehiculo.clicked.connect(self.crear_vehiculo)
        self.btnBorrar.clicked.connect(self.borrar_vehiculo)
        self.btnEditar.clicked.connect(self.editar_vehiculo)
    
    # =========================================================================
    # TRADUCCIÓN DE INTERFAZ
    # =========================================================================
    
    def actualizar_idioma(self, idioma):
        self._idioma = idioma
        self.label_4.setText(self._t("vehicles"))
        self.btnNuevoVehiculo.setText("+ " + self._t("new"))
        self.btnEditar.setText(self._t("edit"))
        self.btnBorrar.setText(self._t("delete"))
        
        claves_columnas = {
            0: "license_plate",
            1: "brand",
            2: "model",
            3: "status",
            4: "year",
            5: "ITV"
        }
        for col, clave in claves_columnas.items():
            item = self.tablaVehiculos.horizontalHeaderItem(col)
            if item:
                item.setText(self._t(clave))
    
    # =========================================================================
    # GESTIÓN DE TABLA
    # =========================================================================
    
    def cargar_tabla(self):
        self.lista_vehiculos = self.service.obtener_todos()
        self.cache_vehiculos = {v.id_vehiculo: v for v in self.lista_vehiculos}
        self.tablaVehiculos.setRowCount(0)
        for i, vehiculo in enumerate(self.lista_vehiculos):
            self.tablaVehiculos.insertRow(i)
            self.llenar_fila(i, vehiculo)
    
    def llenar_fila(self, fila, vehiculo):
        self.tablaVehiculos.setItem(fila, 0, QTableWidgetItem(vehiculo.matricula))
        self.tablaVehiculos.setItem(fila, 1, QTableWidgetItem(vehiculo.marca))
        self.tablaVehiculos.setItem(fila, 2, QTableWidgetItem(vehiculo.modelo))
        self.tablaVehiculos.setItem(fila, 3, QTableWidgetItem(vehiculo.estado))
        self.tablaVehiculos.setItem(fila, 4, QTableWidgetItem(str(vehiculo.ano)))
        self.tablaVehiculos.setItem(fila, 5, QTableWidgetItem(str(vehiculo.proxima_itv)))
    
    def agregar_a_tabla(self, vehiculo):
        self.lista_vehiculos.append(vehiculo)
        self.cache_vehiculos[vehiculo.id_vehiculo] = vehiculo
        nueva_fila = self.tablaVehiculos.rowCount()
        self.tablaVehiculos.insertRow(nueva_fila)
        self.llenar_fila(nueva_fila, vehiculo)
    
    def actualizar_en_tabla(self, fila, vehiculo):
        self.lista_vehiculos[fila] = vehiculo
        self.cache_vehiculos[vehiculo.id_vehiculo] = vehiculo
        self.llenar_fila(fila, vehiculo)
    
    def eliminar_de_tabla(self, id_vehiculo):
        fila = None
        for i, vehiculo in enumerate(self.lista_vehiculos):
            if vehiculo.id_vehiculo == id_vehiculo:
                fila = i
                break
        if fila is None:
            return
        del self.lista_vehiculos[fila]
        if id_vehiculo in self.cache_vehiculos:
            del self.cache_vehiculos[id_vehiculo]
        self.tablaVehiculos.removeRow(fila)
    
    # =========================================================================
    # OBTENER SELECCIÓN
    # =========================================================================
    
    def obtener_seleccionado(self):
        fila = self.tablaVehiculos.currentRow()
        if fila == -1:
            QMessageBox.warning(self, self._t("warning"), self._t("select_vehicle"))
            return None
        return self.lista_vehiculos[fila]
    
    # =========================================================================
    # CREAR VEHÍCULO
    # =========================================================================
    
    def crear_vehiculo(self):
        dialog = VehiculoDialogController(self)
        if not dialog.exec():
            return
        vehiculo = dialog.datos_vehiculo
        valido, mensaje_error = self.service.validar_vehiculo(vehiculo)
        if not valido:
            QMessageBox.warning(self, self._t("invalid_data"), mensaje_error)
            return
        exito, vehiculo_creado, mensaje = self.service.crear_vehiculo(vehiculo)
        if exito:
            self.agregar_a_tabla(vehiculo_creado)
            self.vehiculo_creado.emit(vehiculo_creado)
            QMessageBox.information(self, self._t("success"), self._t("created_successfully"))
        else:
            QMessageBox.critical(self, self._t("error"), mensaje)
    
    # =========================================================================
    # EDITAR VEHÍCULO
    # =========================================================================
    
    def editar_vehiculo(self):
        vehiculo = self.obtener_seleccionado()
        if not vehiculo:
            return
        fila_actual = self.tablaVehiculos.currentRow()
        estado_anterior = vehiculo.estado
        dialog = VehiculoDialogController(self, vehiculo_a_editar=vehiculo)
        if not dialog.exec():
            return
        vehiculo_editado = dialog.datos_vehiculo
        valido, mensaje_error = self.service.validar_vehiculo(vehiculo_editado)
        if not valido:
            QMessageBox.warning(self, self._t("invalid_data"), mensaje_error)
            return
        exito, mensaje = self.service.actualizar_vehiculo(vehiculo_editado)
        if exito:
            self.actualizar_en_tabla(fila_actual, vehiculo_editado)
            self.vehiculo_actualizado.emit(vehiculo_editado.id_vehiculo)
            if estado_anterior != vehiculo_editado.estado:
                self.vehiculo_estado_cambiado.emit(
                    vehiculo_editado.id_vehiculo, vehiculo_editado.estado
                )
            QMessageBox.information(self, self._t("success"), self._t("updated_successfully"))
        else:
            QMessageBox.critical(self, self._t("error"), mensaje)
    
    # =========================================================================
    # BORRAR VEHÍCULO
    # =========================================================================
    
    def borrar_vehiculo(self):
        vehiculo = self.obtener_seleccionado()
        if not vehiculo:
            return
        respuesta = QMessageBox.question(
            self,
            self._t("confirm"),
            f"{self._t('confirm_delete')}\n\n"
            f"{vehiculo.marca} {vehiculo.modelo} ({vehiculo.matricula})\n\n"
            f"⚠️ {self._t('action_cannot_undo')}",
            QMessageBox.Yes | QMessageBox.No
        )
        if respuesta != QMessageBox.Yes:
            return
        exito, mensaje = self.service.eliminar_vehiculo(vehiculo.id_vehiculo)
        if exito:
            self.eliminar_de_tabla(vehiculo.id_vehiculo)
            self.vehiculo_eliminado.emit(vehiculo.id_vehiculo)
            QMessageBox.information(self, self._t("success"), self._t("deleted_successfully"))
        else:
            QMessageBox.critical(self, self._t("error"), mensaje)
    
    # =========================================================================
    # SINCRONIZACIÓN CON OTRAS VISTAS
    # =========================================================================
    
    def sincronizar_desde_asignacion(self, id_vehiculo, nuevo_estado):
        if id_vehiculo in self.cache_vehiculos:
            vehiculo = self.cache_vehiculos[id_vehiculo]
            if vehiculo.estado != nuevo_estado:
                vehiculo.estado = nuevo_estado
                for i, v in enumerate(self.lista_vehiculos):
                    if v.id_vehiculo == id_vehiculo:
                        self.llenar_fila(i, vehiculo)
                        break
    
    def recargar_vehiculo_especifico(self, id_vehiculo):
        vehiculo_actualizado = self.service.obtener_por_id(id_vehiculo)
        if not vehiculo_actualizado:
            return
        for i, v in enumerate(self.lista_vehiculos):
            if v.id_vehiculo == id_vehiculo:
                self.actualizar_en_tabla(i, vehiculo_actualizado)
                break
