# Frontend-Backend API Integration

## Overview
The frontend now properly fetches analysis results from the backend API with full integration.

## Backend API Endpoint

### POST `/analyze`

**Accepts two formats:**

1. **JSON Body (used by frontend)**
```json
{
  "filename": "LA_E_3651348.flac"
}
```

2. **File Upload**
```
Content-Type: multipart/form-data
file: [audio file]
```

**Response Format:**
```json
{
  "scores": [genuine_score, spoofed_score],
  "label": 0 or 1,
  "prediction": "Genuine" or "Spoofed",
  "filename": "LA_E_3651348.flac"
}
```

**Example Response:**
```json
{
  "scores": [12.345, -8.234],
  "label": 0,
  "prediction": "Genuine",
  "filename": "LA_E_3651348.flac"
}
```

## Frontend Display Features

### 1. File Information
- Displays the analyzed filename from backend response
- Blue info box with file icon

### 2. Prediction Display
- Large, centered prediction result
- Color-coded icons:
  - ✅ Green checkmark for Genuine
  - ⚠️ Red warning for Spoofed
- Background changes based on result

### 3. Confidence Level Badge
- **Very High Confidence** (≥95%) - Green badge
- **High Confidence** (≥85%) - Blue badge
- **Moderate Confidence** (≥70%) - Yellow badge
- **Low Confidence** (<70%) - Orange badge

### 4. Confidence Scores
- Softmax probability conversion from raw scores
- Percentage display (0-100%)
- Animated progress bars:
  - Green bar for Genuine score
  - Red bar for Spoofed score
- Smooth animations for better UX

## Data Flow

```
User selects file → Frontend sends filename → Backend analyzes → 
Backend returns JSON → Frontend processes → Display results
```

## Industry Standards Implemented

✅ **Clear Visual Hierarchy**: Important info (prediction) is prominent
✅ **Color Coding**: Intuitive colors (green=safe, red=danger)
✅ **Confidence Indicators**: Users know how reliable the prediction is
✅ **Smooth Animations**: Professional feel with animated transitions
✅ **Error Handling**: Proper error messages for failed requests
✅ **Loading States**: Visual feedback during analysis
✅ **Responsive Design**: Works on all screen sizes
✅ **Accessibility**: High contrast, clear labels, keyboard shortcuts

## Testing

1. Start backend: `python web/app.py`
2. Open frontend: `frontend/index.html`
3. Select an audio file from dropdown
4. Click "Analyze Audio"
5. View results with:
   - Filename display
   - Prediction (Genuine/Spoofed)
   - Confidence level badge
   - Animated confidence scores

## Error Handling

- File not found: Backend returns 404 with error message
- Server error: Backend returns 500 with error details
- Connection error: Frontend shows notification
- No file selected: Frontend shows warning notification
