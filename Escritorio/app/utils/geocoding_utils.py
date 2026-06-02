from PySide6.QtCore import QThread, Signal
from geopy.geocoders import Nominatim
from geopy.location import Location
from typing import Optional, Tuple


class GeocodingThread(QThread):

    finished = Signal(object, str)  # (ubicacion, tipo)
    
    def __init__(self, direccion: str, tipo: str):
        super().__init__()
        self.direccion = direccion
        self.tipo = tipo
        self.geolocalizador = Nominatim(user_agent="tfg_fleetsmart_v1")
    
    def run(self):
        try:
            ubicacion = self.geolocalizador.geocode(self.direccion)
            self.finished.emit(ubicacion, self.tipo)
        except Exception as e:
            print(f"Error geocodificando '{self.direccion}': {e}")
            self.finished.emit(None, self.tipo)


class GeocodingUtils:


    def __init__(self, user_agent: str = "tfg_fleetsmart_v1"):
        self.geolocalizador = Nominatim(user_agent=user_agent)
        self.active_thread: Optional[GeocodingThread] = None

    def geocode_sync(self, direccion: str) -> Optional[Location]:

        try:
            return self.geolocalizador.geocode(direccion)
        except Exception as e:
            print(f"Error geocodificando '{direccion}': {e}")
            return None
    

    
    def geocode_async(self, direccion: str, tipo: str, callback) -> GeocodingThread:
      
        # Cancelar thread anterior si existe
        if self.active_thread and self.active_thread.isRunning():
            self.active_thread.terminate()
            self.active_thread.wait()
        
        # Crear y ejecutar nuevo thread
        self.active_thread = GeocodingThread(direccion, tipo)
        self.active_thread.finished.connect(callback)
        self.active_thread.start()
        
        return self.active_thread
    
    def cancel_active(self):
        
        if self.active_thread and self.active_thread.isRunning():
            self.active_thread.terminate()
            self.active_thread.wait()
            self.active_thread = None
    
    # =========================================================================
    # MÉTODOS DE CONVERSIÓN
    # =========================================================================
    
    @staticmethod
    def extract_coords(location: Optional[Location]) -> Optional[Tuple[float, float]]:

        if location is None:
            return None
        return (location.latitude, location.longitude)
    
    @staticmethod
    def coords_to_list(location: Optional[Location]) -> Optional[list]:

        if location is None:
            return None
        return [location.latitude, location.longitude]
    
    @staticmethod
    def format_address(location: Optional[Location]) -> str:

        if location is None:
            return ""
        return location.address if hasattr(location, 'address') else str(location)