

import os
import json
import google.generativeai as genai
from typing import List, Dict
from .schemas import SlideInterpretation

class GeminiAnalyzer:
    """Comunicacion con la API de Gemini"""
    
    def __init__(self):
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            raise ValueError(" GOOGLE_API_KEY no está configurada en .env")
        
        genai.configure(api_key=api_key)
        self.gemini_model = genai.GenerativeModel('gemini-2.5-flash')

    def interpret_slide_text(self, slide_text_content: List[str]) -> dict:
        """Interpreta el texto de UNA diapositiva y devuelve un JSON estructurado"""
        try:
            json_config = genai.GenerationConfig(
                response_mime_type="application/json",
                response_schema=SlideInterpretation
            )
            slide_text = "\n".join(slide_text_content)
            
            prompt = f"""
            Analiza el siguiente texto extraído de una diapositiva y proporciona un análisis estructurado.
            TEXTO: {slide_text if slide_text else "Sin texto directo"}
            TAREAS:
            1. Genera título, resumen, puntos clave y entidades.
            2. Infiere la categoría y el tema principal.
            3. Si el texto menciona un gráfico (ej: "Ver Figura 3"), listalo en 'elementos_visuales'. Si no, deja 'elementos_visuales' como null.
            Genera el análisis completo.
            """
            
            response = self.gemini_model.generate_content(prompt, generation_config=json_config)
            return json.loads(response.text)

        except Exception as e:
            print(f"   ⚠️ Error en Gemini (interpret_slide_text): {e}")
            return self._get_error_interpretation(slide_text_content, str(e))

    def generate_executive_summary(self, slides_data: List[Dict]) -> str:
        """Toma los resúmenes de TODAS las diapositivas y crea un resumen general"""
        try:
            # Prepara el contexto para el resumen final
            all_titles = [s['interpretation'].get('titulo', '') for s in slides_data]
            all_topics = [s['interpretation'].get('tema_principal', '') for s in slides_data]
            summaries = [f"Diapositiva {s['slide_number']}: {s['interpretation'].get('resumen', '')}" 
                         for s in slides_data[:10]] 

            prompt = f"""
            Basándote en los siguientes resúmenes de una presentación de {len(slides_data)} diapositivas,
            crea un resumen ejecutivo general de 4-6 líneas.
            
            TÍTULOS PRINCIPALES: {', '.join(all_titles)}
            TEMAS IDENTIFICADOS: {', '.join(set(all_topics))}
            RESÚMENES DE DIAPOSITIVAS: {chr(10).join(summaries)}

            Proporciona un resumen ejecutivo claro y conciso de 4-6 líneas.
            """
            
            response = self.gemini_model.generate_content(prompt)
            return response.text.strip()
        
        except Exception as e:
            print(f"   ⚠️ Error generando resumen general: {e}")
            return "No se pudo generar el resumen general."

    def _get_error_interpretation(self, text_content: List[str], error_msg: str) -> dict:
        """Devuelve una estructura de error JSON si la API falla"""
        slide_text = "\n".join(text_content)
        return {
            "titulo": "Error en análisis",
            "resumen": "No se pudo procesar la diapositiva",
            "puntos_clave": [slide_text[:100] if slide_text else "Sin texto"],
            "elementos_visuales": [],
            "categoria": "error",
            "tema_principal": "Sin procesar",
            "entidades": [],
            "insights": f"Error: {error_msg}"
        }