import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch
import json
from inference import get_model, classify_audio

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Audio files directory (customize as needed)
AUDIO_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "uploads")

@app.route('/list-files', methods=['GET'])
def list_files():
    """
    List audio files for dropdown. Supports optional 'q' query param for search, and 'limit' param for max results.
    """
    query = request.args.get('q', '').lower()
    limit = 10  # Always show only first 10 files for dropdown
    try:
        files = [f for f in os.listdir(AUDIO_DIR) if os.path.isfile(os.path.join(AUDIO_DIR, f))]
        if query:
            files = [f for f in files if query in f.lower()]
        files = sorted(files)[:limit]
        return jsonify({'files': files})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Initialize model
device = "cuda" if torch.cuda.is_available() else "cpu"
config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config", "AASIST-L.conf")
with open(config_path, "r") as f_json:
    config = json.loads(f_json.read())
model_config = config["model_config"]
model_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models/weights/AASIST-L.pth")
model = get_model(model_config, device, model_path)

# Ensure upload folder exists
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route('/')
def home():
    return jsonify({"message": "Audio Spoofing Detection API is running"})

@app.route('/analyze', methods=['POST'])
def analyze_audio():
    filepath = None
    cleanup_file = False
    
    # Check if request contains a file upload
    if 'file' in request.files:
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save the uploaded file temporarily
        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)
        cleanup_file = True
    
    # Check if request contains a filename in JSON body
    elif request.is_json:
        data = request.get_json()
        filename = data.get('filename')
        
        if not filename:
            return jsonify({'error': 'No filename provided'}), 400
        
        # Look for the file in the uploads directory
        filepath = os.path.join(AUDIO_DIR, filename)
        
        if not os.path.exists(filepath):
            return jsonify({'error': f'File not found: {filename}'}), 404
    
    else:
        return jsonify({'error': 'No file uploaded or filename provided'}), 400
    
    try:
        # Analyze the audio file
        scores, label = classify_audio(model, filepath, device)
        result = {
            'scores': scores.tolist(),
            'label': int(label),
            'prediction': 'Spoofed' if label == 1 else 'Genuine',
            'filename': os.path.basename(filepath)
        }
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        # Clean up the temporary file only if it was uploaded
        if cleanup_file and filepath and os.path.exists(filepath):
            os.remove(filepath)

if __name__ == '__main__':
    app.run(debug=True, port=5000)