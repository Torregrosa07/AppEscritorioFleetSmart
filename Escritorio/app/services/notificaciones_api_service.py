"""
Este servicio se comunica con la API de notificaciones para enviar
push notifications a los conductores cuando se les asigna una ruta
o cuando hay actualizaciones de incidencias.
"""
import requests
from typing import Tuple, Optional
from app.config.config import API_NOTIFICACIONES_URL


class NotificacionesAPIService:

    
    def __init__(self):
        self.base_url = API_NOTIFICACIONES_URL
        self.timeout = 2  # segundos
    
    def _hacer_peticion(self, endpoint: str, datos: dict) -> Tuple[bool, str]:

        url = f"{self.base_url}{endpoint}"
        
        try:
            response = requests.post(
                url,
                json=datos,
                timeout=self.timeout,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                resultado = response.json()
                return True, resultado.get("mensaje", "Notificacion enviada")
            else:
                # Error de la API
                try:
                    error_data = response.json()
                    error_msg = error_data.get("detail", {}).get("mensaje", str(error_data))
                except:
                    error_msg = f"Error HTTP {response.status_code}"
                return False, error_msg
                
        except requests.exceptions.ConnectionError:
            return False, "No se pudo conectar con el servidor de notificaciones"
        except requests.exceptions.Timeout:
            return False, "Tiempo de espera agotado al conectar con la API"
        except Exception as e:
            return False, f"Error al enviar notificacion: {str(e)}"
    
    def notificar_ruta_asignada(self, id_conductor: str, id_ruta: str) -> Tuple[bool, str]:

        datos = {
            "id_conductor": id_conductor,
            "id_ruta": id_ruta
        }
        return self._hacer_peticion("/ruta-asignada", datos)
    
    
    def notificar_incidencia_asignada(self, id_incidencia: str) -> Tuple[bool, str]:

        datos = {
            "id_incidencia": id_incidencia
        }
        return self._hacer_peticion("/incidencia-asignada", datos)


    def notificar_incidencia_nueva(self, id_incidencia: str) -> Tuple[bool, str]:

        datos = {
            "id_incidencia": id_incidencia
        }
        return self._hacer_peticion("/incidencia-nueva", datos)

    
    def notificar_incidencia_actualizada(self, id_incidencia: str) -> Tuple[bool, str]:

        datos = {
            "id_incidencia": id_incidencia
        }
        return self._hacer_peticion("/incidencia-actualizada", datos)


# Instancia global del servicio (singleton)
notificaciones_api = NotificacionesAPIService()
