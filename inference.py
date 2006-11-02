import json
import warnings
import os
from importlib import import_module

import numpy as np
import torch
from torch import Tensor
import librosa
from flask import Flask, request, jsonify
from flask_cors import CORS

warnings.filterwarnings("ignore", category=FutureWarning)

app = Flask(__name__)
CORS(app)

# Ensure upload folder exists
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def pad(x, max_len=64600):
    x_len = x.shape[0]
    if x_len >= max_len:
        return x[:max_len]
    # need to pad
    num_repeats = int(max_len / x_len) + 1
    padded_x = np.tile(x, (1, num_repeats))[:, :max_len][0]
    return padded_x

def read_audio(path):
    X, fs = librosa.load(path, sr=16000)
    print(X.shape)
    X_pad = pad(X,64600)
    x_inp = Tensor(X_pad)
    x_inp = x_inp.view(1,-1)
    return x_inp

def get_model(model_config, device, model_path):
    """Define DNN model architecture"""
    module = import_module("models.{}".format(model_config["architecture"]))
    _model = getattr(module, "Model")
    model = _model(model_config).to(device)
    nb_params = sum([param.view(-1).size()[0] for param in model.parameters()])
    print("no. model params:{}".format(nb_params))
    
    model.load_state_dict(
            torch.load(model_path, map_location=device))
    print("Model loaded : {}".format(model_path))
    model.eval()
    return model

def classify_audio(model, path, device):
    x= read_audio(path)
    x = x.to(device)
    with torch.no_grad():
        _, batch_out = model(x) 
        scores = batch_out.data.cpu().numpy().ravel()
    # Model trained with: bonafide=1, spoof=0 (see data_utils.py line 22)
    # scores[0] = Spoof score, scores[1] = Bonafide (Genuine) score
    if scores[1] > scores[0]: 
        label = 1  # Bonafide (Genuine)
        print("Genuine") 
    else: 
        label = 0  # Spoof
        print("Spoofed")
    return scores, label



# Initialize model globally
device = "cuda" if torch.cuda.is_available() else "cpu"
print("Device:", device)
config="config/AASIST-L.conf"
with open(config, "r") as f_json:
    config = json.loads(f_json.read())
model_config = config["model_config"]
model = get_model(model_config, device, config["model_path"])

@app.route('/')
def home():
    return jsonify({"message": "Audio Spoofing Detection API is running"})

@app.route('/list-files')
def list_audio_files():
    flac_dir = "LA_1/LA/ASVspoof2019_LA_eval/flac"
    try:
        files = [f for f in os.listdir(flac_dir) if f.endswith('.flac')]
        return jsonify({
            'files': files,
            'base_path': os.path.abspath(flac_dir)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/analyze', methods=['POST'])
def analyze_audio():
    try:
        data = request.get_json()
        if not data or 'filename' not in data:
            return jsonify({'error': 'No filename provided'}), 400

        filename = data['filename']
        filepath = os.path.join('LA_1/LA/ASVspoof2019_LA_eval/flac', filename)

        if not os.path.exists(filepath):
            return jsonify({'error': 'File not found'}), 404

        try:
            # Analyze the audio file
            scores, label = classify_audio(model, filepath, device)
            result = {
                'scores': scores.tolist(),
                'label': int(label),
                'prediction': 'Genuine' if label == 1 else 'Spoofed',  # label 1=Genuine, 0=Spoofed
                'filename': filename
            }
            return jsonify(result)
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Keep the command-line functionality for direct testing
if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Audio Spoofing Detection')
    parser.add_argument('--mode', choices=['api', 'test'], default='api',
                      help='Run mode: "api" to start the web server, "test" to run a test file')
    parser.add_argument('--file', help='Audio file path for testing')
    parser.add_argument('--port', type=int, default=5000, help='Port for the API server')
    
    args = parser.parse_args()
    
    if args.mode == 'test':
        if not args.file:
            print("Please provide an audio file path for testing")
        else:
            scores, label = classify_audio(model, args.file, device)
            print("Scores:", scores)
            print("Label:", label)
            print("Prediction:", "Genuine" if label == 1 else "Spoofed")
    else:
        app.run(debug=True, port=args.port)




