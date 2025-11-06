
import os
from datetime import datetime
import traceback


from .ppt_parser import PPTXParser
from .gemini_analyzer import GeminiAnalyzer
from .schemas import SlideInterpretation

class PPTXExtractor:
    """
    1. Usa PPTXParser para leer el archivo.
    2. Usa GeminiAnalyzer para interpretar cada diapositiva.
    3. Usa GeminiAnalyzer para generar el resumen final.
    """
    
    def __init__(self):
        """Inicializa los servicios que se usarán"""
        self.analyzer = GeminiAnalyzer()
    
    def process_pptx(self, file_path):
        """Procesa un archivo PPTX completo"""

        print(f" Procesando: {os.path.basename(file_path)}")
 
        
        try:
            
            parser = PPTXParser(file_path)
            slides_content = parser.get_slides_data() # Extrae texto de TODAS las slides
            
            results = {
                "filename": os.path.basename(file_path),
                "total_slides": parser.total_slides,
                "processed_date": datetime.now().isoformat(),
                "slides": [] 
            }
            
            # 2. Usar el Analyzer para interpretar las diapositivas
            for slide in slides_content:
                idx = slide['slide_number']
                print(f"\n📄 Interpretando diapositiva {idx}/{parser.total_slides}...")
                
                
                interpretation = self.analyzer.interpret_slide_text(slide['text_content'])
                
                # Combina los datos
                final_slide_data = {
                    "slide_number": idx,
                    "raw_text": slide['text_content'],
                    "interpretation": interpretation,
                    "has_images": slide['has_images'],
                    "image_count": slide['image_count'],
                    "vision_insights": None, 
                    "timestamp": datetime.now().isoformat()
                }
                results["slides"].append(final_slide_data)
                print(f"    Diapositiva {idx} interpretada.")
            
            print(f"\n🤖 Generando resumen general de la presentación...")
            general_summary = self.analyzer.generate_executive_summary(results["slides"])
            results["general_summary"] = general_summary
            
            print(f"\n{'='*60}")
            print(f" Procesamiento (solo-texto) completado exitosamente")
            print(f"{'='*60}\n")
            
            return results
        
        except Exception as e:
            print(f"\n Error fatal en process_pptx: {e}")
            traceback.print_exc()
            # Devuelve un error JSON si falla el procesamiento principal
            return {
                "error": f"Error fatal al procesar el archivo: {e}",
                "filename": os.path.basename(file_path)
            }