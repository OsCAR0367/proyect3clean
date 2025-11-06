import os
import logging
from flask import Flask, request, render_template, jsonify
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from extrac.pptextractor import PPTXExtractor


load_dotenv()
logging.basicConfig(level=logging.INFO)


app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024  # 30MB Max
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


try:
    extractor = PPTXExtractor()
    logging.info(" PPTXExtractor inicializado correctamente.")
except Exception as e:
    logging.error(f" FATAL: No se pudo inicializar PPTXExtractor. Revisa tus API Keys. Error: {e}")
    extractor = None

#Inicio
@app.route('/')
def index():
    """Muestra la página principal (index.html)"""
    return render_template('index.html')


#Subir Archivos pptx
@app.route('/upload', methods=['POST'])
def upload_file():
    """Maneja la subida del archivo y devuelve el JSON"""
    if extractor is None:
        return jsonify({"success": False, "error": "El servidor no está configurado correctamente (Error de API Key)."}), 500

    if 'file' not in request.files:
        return jsonify({"success": False, "error": "No se envió ningún archivo."}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"success": False, "error": "Se envió un archivo sin nombre."}), 400

    if file:
        filename = secure_filename(file.filename)
        # Solo permitir .pptx
        if not filename.lower().endswith('.pptx'):
            return jsonify({"success": False, "error": "Formato de archivo no válido. Solo se acepta .pptx"}), 400

        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        try:
            file.save(file_path)
            logging.info(f"Archivo guardado en: {file_path}")

 
            results = extractor.process_pptx(file_path)

            return jsonify({"success": True, "data": results})

        except Exception as e:
            logging.error(f"Error durante el procesamiento: {e}", exc_info=True)
            return jsonify({"success": False, "error": f"Error interno del servidor: {e}"}), 500
        
        finally:
            if os.path.exists(file_path):
                os.remove(file_path)


if __name__ == '__main__':
    print("🚀 Servidor Flask iniciado. Abre http://127.0.0.1:5000 en tu navegador.")
    app.run(debug=True, port=5000)