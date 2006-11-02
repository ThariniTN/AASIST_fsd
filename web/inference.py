import json
import warnings
from importlib import import_module
import os

import numpy as np
import torch
from torch import Tensor
import librosa
warnings.filterwarnings("ignore", category=FutureWarning)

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
    # Add parent directory to Python path for importing models
    import sys
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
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
    x = read_audio(path)
    x = x.to(device)
    with torch.no_grad():
        _, batch_out = model(x) 
        scores = batch_out.data.cpu().numpy().ravel()
    if scores[1]>scores[0]: 
        label=1 
    else: 
        label=0
    return scores, label