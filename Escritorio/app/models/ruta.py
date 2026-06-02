from dataclasses import dataclass, asdict, field
from typing import Optional, List

@dataclass
class Ruta:

    nombre: str
    origen: str          
    destino: str         
    fecha: str         
    hora_inicio_prevista: str 
    hora_fin_prevista: str    
    id_gestor: str      
    estado: str = "Pendiente"

    # Lista de paradas intermedias: [{'direccion': '...', 'coords': [lat, lon], 'orden': 1}]
    paradas: List[dict] = field(default_factory=list) 
    
    id_ruta: Optional[str] = None

    def to_dict(self):
        
        data = asdict(self)
        if 'id_ruta' in data:
            del data['id_ruta']
        return data

    @staticmethod
    def from_dict(id_firebase: str, data: dict):
        
        return Ruta(
            id_ruta=id_firebase,
            nombre=data.get("nombre", "Ruta sin nombre"),
            origen=data.get("origen", ""),
            destino=data.get("destino", ""),
            fecha=data.get("fecha", ""),
            hora_inicio_prevista=data.get("hora_inicio_prevista", "00:00"),
            hora_fin_prevista=data.get("hora_fin_prevista", "00:00"),
            id_gestor=data.get("id_gestor", ""),
            estado=data.get("estado", "Pendiente"),
            paradas=data.get("paradas", [])
        )