# Audio Analysis Report - Frontend Documentation

## ✅ Verification Status

**The analysis report is NOT hardcoded** - All data is fetched from the backend API in real-time.

## Backend API Integration

### API Endpoint
**POST** `http://localhost:5000/analyze`

### Request Format
```json
{
  "filename": "LA_E_3651348.flac"
}
```

### Response Format (from Backend - inference.py)
```json
{
  "scores": [12.3456, -8.2345],  // Raw model output scores [genuine, spoofed]
  "label": 0,                     // 0 = Genuine, 1 = Spoofed
  "prediction": "Genuine",        // Human-readable prediction
  "filename": "LA_E_3651348.flac" // Analyzed file name (added in line 115)
}
```

**Note**: The `filename` field was added to the backend response (inference.py line 115) to ensure the frontend can display which file was analyzed. The frontend also has a fallback mechanism (script.js line 73-75) that uses the selected filename if the backend doesn't include it.

## Analysis Report Display Components

### 1. **File Information Section**
- **Source**: `data.filename` from backend
- **Display**: Blue info box with file icon
- **Purpose**: Shows which audio file was analyzed

### 2. **Prediction Result**
- **Source**: `data.prediction` and `data.label` from backend
- **Display**: 
  - Large centered text with icon
  - ✅ Green checkmark for Genuine (label = 0)
  - ⚠️ Red warning for Spoofed (label = 1)
- **Purpose**: Primary classification result

### 3. **Confidence Level Badge**
- **Source**: Calculated from softmax probabilities
- **Calculation**: 
  ```javascript
  // Convert raw scores to probabilities using softmax
  probabilities = softmax(data.scores)
  maxConfidence = max(probabilities) * 100
  ```
- **Levels**:
  - **Very High Confidence** (≥95%) - Green badge
  - **High Confidence** (≥85%) - Blue badge
  - **Moderate Confidence** (≥70%) - Yellow badge
  - **Low Confidence** (<70%) - Orange badge

### 4. **Confidence Scores (Percentage)**
- **Source**: `data.scores` converted via softmax
- **Display**: 
  - Genuine: Green progress bar
  - Spoofed: Red progress bar
  - Animated transitions for better UX
- **Calculation**:
  ```javascript
  expScores = scores.map(score => Math.exp(score))
  sumExpScores = sum(expScores)
  probabilities = expScores.map(exp => exp / sumExpScores)
  percentages = probabilities.map(prob => prob * 100)
  ```

### 5. **Technical Details Section** ⭐ NEW

#### Raw Model Scores
- **Source**: `data.scores[0]` and `data.scores[1]` from backend
- **Display**: 
  - Raw Genuine Score (green) - Direct model output
  - Raw Spoofed Score (red) - Direct model output
- **Format**: 4 decimal places (e.g., 12.3456)
- **Purpose**: Shows actual model logits before softmax

#### Score Margin
- **Source**: Calculated from raw scores
- **Calculation**: `Math.abs(scores[0] - scores[1])`
- **Display**: Blue box with 4 decimal places
- **Purpose**: Shows confidence margin between classes (higher = more confident)

#### Classification Label
- **Source**: `data.label` from backend
- **Display**: 0 or 1 in monospace font
- **Purpose**: Binary classification output (0=Genuine, 1=Spoofed)

#### Analysis Metadata
- **Timestamp**: Auto-generated on frontend when results are displayed
- **Model Name**: "AASIST-L" (hardcoded, matches backend model)
- **Purpose**: Provides analysis context and traceability

## Industry Standards Implemented

### ✅ Visual Hierarchy
- Most important info (prediction) is largest and centered
- Supporting details are organized in logical sections
- Progressive disclosure of technical details

### ✅ Color Coding
- **Green**: Safe/Genuine/Positive
- **Red**: Danger/Spoofed/Negative
- **Blue**: Neutral/Information
- **Gray**: Metadata/Secondary info

### ✅ Data Transparency
- Shows both processed (%) and raw scores
- Displays confidence levels clearly
- Provides technical details for advanced users

### ✅ User Experience
- Smooth animations (800ms delays, progress bar transitions)
- Loading states with visual feedback
- Error handling with clear notifications
- Keyboard shortcuts (Enter to analyze, Escape to reset)

### ✅ Accessibility
- High contrast colors
- Clear labels and descriptions
- Icon + text combinations
- Semantic HTML structure

### ✅ Professional Styling
- Clean card-based layout
- Consistent spacing and typography
- Responsive design (works on all screen sizes)
- Modern UI with Tailwind CSS

## Data Flow Diagram

```
┌─────────────┐
│   User      │
│  Selects    │
│   File      │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────┐
│  Frontend (script.js)               │
│  - Sends POST to /analyze           │
│  - Includes filename in JSON body   │
└──────┬──────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────┐
│  Backend (app.py)                   │
│  - Loads audio file                 │
│  - Runs AASIST-L model inference    │
│  - Returns JSON response            │
└──────┬──────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────┐
│  Frontend (displayResults)          │
│  - Parses JSON response             │
│  - Calculates softmax probabilities │
│  - Updates all UI elements          │
│  - Animates score bars              │
└─────────────────────────────────────┘
```

## Backend Response Processing

### Step 1: Receive Data
```javascript
const data = await response.json();
// data = { scores: [12.34, -8.23], label: 0, prediction: "Genuine", filename: "..." }
```

### Step 2: Calculate Probabilities
```javascript
const scores = data.scores;  // [12.34, -8.23]
const expScores = scores.map(score => Math.exp(score));  // [227722.65, 0.00024]
const sumExpScores = expScores.reduce((sum, exp) => sum + exp, 0);  // 227722.65
const probabilities = expScores.map(exp => exp / sumExpScores);  // [0.9999, 0.0001]
const percentages = probabilities.map(prob => prob * 100);  // [99.99, 0.01]
```

### Step 3: Update UI Elements
```javascript
// Primary display
document.getElementById('prediction').textContent = data.prediction;  // "Genuine"
document.getElementById('genuineScore').textContent = "99.99%";
document.getElementById('spoofScore').textContent = "0.01%";

// Technical details
document.getElementById('rawGenuineScore').textContent = "12.3400";
document.getElementById('rawSpoofScore').textContent = "-8.2300";
document.getElementById('scoreMargin').textContent = "20.5700";
document.getElementById('labelValue').textContent = "0";
document.getElementById('analysisTimestamp').textContent = "Jan 26, 2025, 02:47:30 PM";
```

## Testing the Enhanced Display

### Prerequisites
1. Backend server running: `python web/app.py`
2. Audio files in `uploads/` directory
3. Open `frontend/index.html` in browser

### Test Cases

#### Test 1: Genuine Audio
- **File**: LA_E_3651348.flac
- **Expected**:
  - Prediction: "Genuine"
  - Label: 0
  - Green checkmark icon
  - High genuine score (>90%)
  - Raw genuine score > raw spoofed score

#### Test 2: Spoofed Audio
- **File**: LA_E_3994431.flac
- **Expected**:
  - Prediction: "Spoofed"
  - Label: 1
  - Red warning icon
  - High spoofed score (>90%)
  - Raw spoofed score > raw genuine score

#### Test 3: Technical Details
- **Verify**:
  - Raw scores match backend response
  - Score margin = |raw_genuine - raw_spoofed|
  - Timestamp shows current time
  - Model name displays "AASIST-L"

## Error Handling

### File Not Found
```json
Backend: { "error": "File not found: filename.flac" }
Frontend: Shows error notification
```

### Server Error
```json
Backend: { "error": "Error message" }
Frontend: Shows error notification with details
```

### Connection Error
```javascript
Frontend: Catches fetch error and shows "Error connecting to server"
```

## Future Enhancements (Optional)

1. **Export Report**: Add button to download analysis as PDF/JSON
2. **History**: Show previous analysis results
3. **Batch Analysis**: Analyze multiple files at once
4. **Visualization**: Add waveform or spectrogram display
5. **Comparison**: Compare results from multiple files
6. **API Response Time**: Display how long analysis took

## Summary

✅ **All data is fetched from backend** - No hardcoded results  
✅ **Industry-standard display** - Clear hierarchy, color coding, transparency  
✅ **Comprehensive information** - Shows both user-friendly and technical details  
✅ **Professional UX** - Smooth animations, error handling, accessibility  
✅ **Full traceability** - Timestamp, model name, raw scores visible
