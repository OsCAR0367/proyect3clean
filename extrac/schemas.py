
from pydantic import BaseModel
from typing import List, Optional

class SlideInterpretation(BaseModel):
    """Define la estructura JSON para la respuesta de Gemini"""
    titulo: str
    resumen: str
    puntos_clave: List[str]
    elementos_visuales: Optional[List[str]] 
    categoria: str
    tema_principal: str
    entidades: List[str]
    insights: str