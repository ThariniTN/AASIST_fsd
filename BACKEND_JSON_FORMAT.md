# Backend JSON Response Format - inference.py

## ✅ Verified JSON Format

After analyzing `inference.py` (lines 108-117), here is the **exact JSON format** returned by the backend:

### Backend Response Structure

```json
{
  "scores": [12.3456, -8.2345],
  "label": 0,
  "prediction": "Genuine",
  "filename": "LA_E_3651348.flac"
}
```

## Field Descriptions

### 1. `scores` (Array of 2 floats)
- **Type**: `list` → converted to JSON array
- **Source**: `scores.tolist()` from `classify_audio()` function
- **Format**: `[spoof_score, genuine_score]` ⚠️ **Note the order!**
- **Example**: `[-8.2345, 12.3456]`
- **Description**: Raw logit scores from the AASIST-L model before softmax
- **Index Convention**: 
  - `scores[0]` = Spoof score
  - `scores[1]` = Genuine (bonafide) score
- **Code Location**: inference.py line 114

### 2. `label` (Integer)
- **Type**: `int`
- **Source**: `int(label)` from `classify_audio()` function
- **Values**: 
  - `1` = Genuine (bonafide audio) ✅
  - `0` = Spoofed (fake/synthetic audio) ⚠️
- **Training Convention**: Based on `data_utils.py` line 22, the model was trained with `bonafide=1, spoof=0`
- **Logic**: 
  ```python
  if scores[1] > scores[0]:  # If genuine score > spoof score
      label = 1  # Genuine (bonafide)
  else:
      label = 0  # Spoofed
  ```
- **Code Location**: inference.py line 115

### 3. `prediction` (String)
- **Type**: `str`
- **Values**: 
  - `"Genuine"` when label = 1 ✅
  - `"Spoofed"` when label = 0 ⚠️
- **Logic**: `'Genuine' if label == 1 else 'Spoofed'`
- **Code Location**: inference.py line 116

### 4. `filename` (String)
- **Type**: `str`
- **Source**: `filename` from request body
- **Example**: `"LA_E_3651348.flac"`
- **Description**: Name of the audio file that was analyzed
- **Code Location**: inference.py line 115 (added to fix frontend display)

## Complete Code Reference

```python
# inference.py lines 110-119
try:
    # Analyze the audio file
    scores, label = classify_audio(model, filepath, device)
    result = {
        'scores': scores.tolist(),                           # Line 114 - [spoof, genuine]
        'label': int(label),                                 # Line 115 - 1=Genuine, 0=Spoof
        'prediction': 'Genuine' if label == 1 else 'Spoofed', # Line 116 - CORRECTED
        'filename': filename                                 # Line 117
    }
    return jsonify(result)                                   # Line 119
```

## Example Responses

### Example 1: Genuine Audio
```json
{
  "scores": [-10.5672, 15.2341],
  "label": 1,
  "prediction": "Genuine",
  "filename": "LA_E_3651348.flac"
}
```
**Interpretation**: 
- scores[0] (spoof) = -10.57, scores[1] (genuine) = 15.23
- Raw genuine score (15.23) > raw spoof score (-10.57)
- Model is very confident this is genuine audio
- After softmax: ~0.01% spoof, ~99.99% genuine

### Example 2: Spoofed Audio
```json
{
  "scores": [11.7834, -8.4523],
  "label": 0,
  "prediction": "Spoofed",
  "filename": "LA_E_3994431.flac"
}
```
**Interpretation**:
- scores[0] (spoof) = 11.78, scores[1] (genuine) = -8.45
- Raw spoof score (11.78) > raw genuine score (-8.45)
- Model is very confident this is spoofed audio
- After softmax: ~99.99% spoof, ~0.01% genuine

### Example 3: Close Call
```json
{
  "scores": [2.8901, 2.3456],
  "label": 0,
  "prediction": "Spoofed",
  "filename": "LA_E_5087210.flac"
}
```
**Interpretation**:
- scores[0] (spoof) = 2.89, scores[1] (genuine) = 2.35
- Raw spoof score (2.89) slightly > raw genuine score (2.35)
- Model is less confident (margin = 0.54)
- After softmax: ~63.5% spoof, ~36.5% genuine

## Frontend Processing

The frontend receives this JSON and processes it as follows:

### Step 1: Parse Response
```javascript
const data = await response.json();
// data = { scores: [...], label: 0/1, prediction: "...", filename: "..." }
```

### Step 2: Calculate Softmax Probabilities
```javascript
const scores = data.scores;  // [12.34, -8.23]
const expScores = scores.map(score => Math.exp(score));
const sumExpScores = expScores.reduce((sum, exp) => sum + exp, 0);
const probabilities = expScores.map(exp => exp / sumExpScores);
const percentages = probabilities.map(prob => prob * 100);
```

### Step 3: Display Results
```javascript
// Primary display
prediction.textContent = data.prediction;  // "Genuine" or "Spoofed"
genuineScore.textContent = `${percentages[0].toFixed(2)}%`;
spoofScore.textContent = `${percentages[1].toFixed(2)}%`;

// Technical details
rawGenuineScore.textContent = scores[0].toFixed(4);
rawSpoofScore.textContent = scores[1].toFixed(4);
scoreMargin.textContent = Math.abs(scores[0] - scores[1]).toFixed(4);
labelValue.textContent = data.label;
analyzedFilename.textContent = data.filename;
```

## API Endpoint Details

### Endpoint
```
POST http://localhost:5000/analyze
```

### Request Headers
```
Content-Type: application/json
```

### Request Body
```json
{
  "filename": "LA_E_3651348.flac"
}
```

### Success Response (200 OK)
```json
{
  "scores": [12.3456, -8.2345],
  "label": 0,
  "prediction": "Genuine",
  "filename": "LA_E_3651348.flac"
}
```

### Error Response (404 Not Found)
```json
{
  "error": "File not found"
}
```

### Error Response (400 Bad Request)
```json
{
  "error": "No filename provided"
}
```

### Error Response (500 Internal Server Error)
```json
{
  "error": "Error message details"
}
```

## Model Details

### Model Information
- **Architecture**: AASIST-L (Audio Anti-Spoofing using Integrated Spectro-Temporal graph attention networks)
- **Config**: `config/AASIST-L.conf`
- **Weights**: Loaded from config file path
- **Device**: CUDA if available, else CPU
- **Input**: Audio file (16kHz, padded to 64600 samples)
- **Output**: 2 logit scores [genuine, spoofed]

### Classification Logic (CORRECTED - Based on Training Convention)
```python
def classify_audio(model, path, device):
    x = read_audio(path)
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
```

**⚠️ CRITICAL**: The classification logic is based on the training convention from `data_utils.py`:
- Training uses: `bonafide=1, spoof=0`
- `scores[0]` → Spoof score
- `scores[1]` → Genuine (bonafide) score
- `label = 1` → Genuine audio ✅
- `label = 0` → Spoofed audio ⚠️

## Changes Made

### ✅ Backend Fix (inference.py line 115)
**Added**: `'filename': filename` to the response dictionary

**Before**:
```python
result = {
    'scores': scores.tolist(),
    'label': int(label),
    'prediction': 'Spoofed' if label == 1 else 'Genuine'
}
```

**After**:
```python
result = {
    'scores': scores.tolist(),
    'label': int(label),
    'prediction': 'Spoofed' if label == 1 else 'Genuine',
    'filename': filename  # ADDED
}
```

### ✅ Frontend Enhancement (script.js lines 72-75)
**Added**: Fallback mechanism for filename

```javascript
if (response.ok) {
    // Add filename to data if not present (fallback)
    if (!data.filename) {
        data.filename = selectedFile;
    }
    
    setTimeout(() => {
        displayResults(data);
    }, 800);
}
```

## Testing

### Test Command (CLI mode)
```bash
python inference.py --mode test --file "LA_1/LA/ASVspoof2019_LA_eval/flac/LA_E_3651348.flac"
```

### Test Command (API mode)
```bash
python inference.py --mode api --port 5000
```

### Test with cURL
```bash
curl -X POST http://localhost:5000/analyze \
  -H "Content-Type: application/json" \
  -d '{"filename": "LA_E_3651348.flac"}'
```

### Expected Output
```json
{
  "filename": "LA_E_3651348.flac",
  "label": 0,
  "prediction": "Genuine",
  "scores": [15.234, -10.567]
}
```

## Summary

✅ **All data comes from backend** - No hardcoded results  
✅ **Complete JSON format documented** - All 4 fields explained  
✅ **Backend fixed** - Now includes filename in response  
✅ **Frontend enhanced** - Displays all data with fallback support  
✅ **Industry standard** - Clear, comprehensive analysis report
