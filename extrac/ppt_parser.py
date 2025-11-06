from pptx import Presentation

class PPTXParser:
    """Se especializa en abrir y extraer datos de un archivo .pptx"""
    
    def __init__(self, file_path):
        try:
            self.prs = Presentation(file_path)
            self.total_slides = len(self.prs.slides)
            print(f" Archivo PPTX abierto. Total de diapositivas: {self.total_slides}")
        except Exception as e:
            print(f" Error fatal al abrir el PPTX: {e}")
            raise

    def get_slides_data(self) -> list:
        """Extrae el texto y metadatos de  las diapositivas"""

        all_slides_data = []
        for idx, slide in enumerate(self.prs.slides, 1):
            text_content = self._extract_text_from_slide(slide)
            images = self._extract_images_from_slide(slide)
            
            slide_data = {
                "slide_number": idx,
                "text_content": text_content,
                "image_count": len(images),
                "has_images": len(images) > 0
            }
            all_slides_data.append(slide_data)
        
        return all_slides_data

    def _extract_text_from_slide(self, slide) -> list:
        """Extrae todo el texto de una diapositiva (formas y tablas)"""
        text_content = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                text_content.append(shape.text.strip())
            
            if hasattr(shape, "table"):
                for row in shape.table.rows:
                    row_text = [cell.text.strip() for cell in row.cells if cell.text]
                    if row_text:
                        text_content.append(" | ".join(row_text))
        return text_content

    def _extract_images_from_slide(self, slide) -> list:
        """Extrae metadatos de imágenes (solo para conteo)"""
        images = []
        for shape in slide.shapes:
            if shape.shape_type == 13: # Tipo 13 es Picture
                try:
                    images.append({'format': shape.image.ext})
                except Exception as e:
                    print(f"   ⚠️ Error extrayendo metadatos de imagen: {e}")
        return images