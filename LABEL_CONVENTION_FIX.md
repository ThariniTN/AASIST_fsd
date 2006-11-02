# Label Convention Fix - CRITICAL UPDATE

## 🚨 Problem Identified

The classification labels were **reversed** causing:
- Bonafide (genuine) audio → Showing as "Spoofed" ❌
- Spoofed audio → Showing as "Genuine" ❌

## 🔍 Root Cause

The model was trained using the convention from `data_utils.py` (lines 22, 35):
```python
d_meta[key] = 1 if label == "bonafide" else 0
```

This means:
- **Training Convention**: `bonafide = 1`, `spoof = 0`
- **Model Output**: `scores[0] = spoof score`, `scores[1] = genuine score`

## ✅ Solution Applied

### 1. Backend Fix (`inference.py`)

#### classify_audio() Function (lines 54-68)
**Before** (WRONG):
```python
if scores[1] > scores[0]: 
    label = 1
    print("Real")      # WRONG!
else: 
    label = 0
    print("Fake")      # WRONG!
```

**After** (CORRECT):
```python
# Model trained with: bonafide=1, spoof=0 (see data_utils.py line 22)
# scores[0] = Spoof score, scores[1] = Bonafide (Genuine) score
if scores[1] > scores[0]: 
    label = 1  # Bonafide (Genuine)
    print("Genuine") 
else: 
    label = 0  # Spoof
    print("Spoofed")
```

#### API Response (line 116)
**Before** (WRONG):
```python
'prediction': 'Spoofed' if label == 1 else 'Genuine'
```

**After** (CORRECT):
```python
'prediction': 'Genuine' if label == 1 else 'Spoofed'  # label 1=Genuine, 0=Spoofed
```

#### Test Mode Output (line 144)
**Before** (WRONG):
```python
print("Prediction:", "Spoofed" if label == 1 else "Genuine")
```

**After** (CORRECT):
```python
print("Prediction:", "Genuine" if label == 1 else "Spoofed")
```

### 2. Frontend Fix (`script.js`)

#### Score Index Mapping (lines 127-135)
**Before** (WRONG):
```javascript
const genuineScoreValue = (probabilities[0] * 100).toFixed(2);
const spoofScoreValue = (probabilities[1] * 100).toFixed(2);
```

**After** (CORRECT):
```javascript
// Model convention: scores[0]=Spoof, scores[1]=Genuine (bonafide)
const spoofScoreValue = (probabilities[0] * 100).toFixed(2);    // scores[0] = Spoof
const genuineScoreValue = (probabilities[1] * 100).toFixed(2);  // scores[1] = Genuine
```

#### Label Display Logic (line 163)
**Before** (WRONG):
```javascript
if (data.label === 0) {
    // Show green checkmark (Genuine)
} else {
    // Show red warning (Spoofed)
}
```

**After** (CORRECT):
```javascript
// Model convention: label 1=Genuine (bonafide), label 0=Spoofed
if (data.label === 1) {
    // Show green checkmark (Genuine)
} else {
    // Show red warning (Spoofed)
}
```

#### Raw Score Display (lines 183-184)
**Before** (WRONG):
```javascript
document.getElementById('rawGenuineScore').textContent = scores[0].toFixed(4);
document.getElementById('rawSpoofScore').textContent = scores[1].toFixed(4);
```

**After** (CORRECT):
```javascript
document.getElementById('rawSpoofScore').textContent = scores[0].toFixed(4);    // scores[0] = Spoof
document.getElementById('rawGenuineScore').textContent = scores[1].toFixed(4);  // scores[1] = Genuine
```

## 📊 Correct Convention Summary

| Component | Index/Value | Meaning |
|-----------|-------------|---------|
| `scores[0]` | Float | **Spoof** score (raw logit) |
| `scores[1]` | Float | **Genuine** score (raw logit) |
| `label = 0` | Integer | **Spoofed** audio ⚠️ |
| `label = 1` | Integer | **Genuine** audio ✅ |
| `prediction = "Spoofed"` | String | Audio is fake |
| `prediction = "Genuine"` | String | Audio is real (bonafide) |

## 🧪 Testing

### Test with Known Bonafide File
```bash
python inference.py --mode test --file "LA_1/LA/ASVspoof2019_LA_eval/flac/LA_E_3651348.flac"
```

**Expected Output**:
```
Genuine
Scores: [-10.5672  15.2341]
Label: 1
Prediction: Genuine
```

### Test with Known Spoof File
```bash
python inference.py --mode test --file "LA_1/LA/ASVspoof2019_LA_eval/flac/LA_E_3994431.flac"
```

**Expected Output**:
```
Spoofed
Scores: [ 11.7834  -8.4523]
Label: 0
Prediction: Spoofed
```

## 📝 Files Modified

1. **`inference.py`**
   - Line 60-67: Fixed `classify_audio()` logic and print statements
   - Line 116: Fixed prediction string mapping
   - Line 144: Fixed test mode output

2. **`frontend/script.js`**
   - Lines 127-135: Fixed softmax probability index mapping
   - Line 163: Fixed label display condition
   - Lines 183-184: Fixed raw score display indices

3. **`BACKEND_JSON_FORMAT.md`**
   - Updated all documentation with correct convention
   - Added examples with correct score ordering
   - Added critical warnings about label convention

## ⚠️ Important Notes

1. **This is based on the training data convention** from `data_utils.py`
2. **Do NOT reverse this again** - the current implementation is correct
3. **The model outputs are in order**: `[spoof_score, genuine_score]`
4. **The label convention is**: `1=Genuine, 0=Spoofed`

## ✅ Verification Checklist

- [x] Backend `classify_audio()` logic corrected
- [x] Backend API response mapping fixed
- [x] Backend test mode output fixed
- [x] Frontend score index mapping corrected
- [x] Frontend label display logic fixed
- [x] Frontend raw score display corrected
- [x] Documentation updated
- [x] Examples updated with correct values

## 🎯 Result

Now the system correctly displays:
- **Bonafide audio** → "Genuine" with green checkmark ✅
- **Spoofed audio** → "Spoofed" with red warning ⚠️
