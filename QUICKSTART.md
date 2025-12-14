# Quick Start Guide

Get your Karaoke Scoring Backend up and running in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- Flask (web framework)
- librosa (audio processing)
- numpy, scipy (scientific computing)
- matplotlib (visualizations)
- flask-cors (cross-origin requests)

## Step 2: Start the Backend Server

```bash
python backend.py
```

You should see:
```
============================================================
KARAOKE SCORING BACKEND API
============================================================
Upload folder: ./uploads
Results folder: ./results
Allowed formats: wav, mp3, ogg, flac, m4a
Max file size: 50MB
============================================================

Starting server...
API Endpoints:
  GET  /health              - Health check
  POST /analyze             - Full analysis with visualization
  POST /analyze/quick       - Quick analysis without visualization
============================================================
 * Running on http://0.0.0.0:5000
```

The API is now running on `http://localhost:5000`!

## Step 3: Test the API

### Option A: Use the Web Interface (Easiest)

1. Open `example_web_client.html` in your web browser
2. Select your audio files (original song and your karaoke recording)
3. Click "Full Analysis" or "Quick Analysis"
4. View your results!

### Option B: Use the Python Client

```bash
python example_client.py
```

Make sure to update the file paths in `example_client.py` first:
```python
original_file = "./audio/pia/[og] night changes.wav"  # Your original song
karaoke_file = "./audio/pia/[pia] night changes.wav"  # Your recording
```

### Option C: Use cURL

```bash
curl -X POST http://localhost:5000/analyze \
  -F "original_audio=@path/to/original.wav" \
  -F "user_audio=@path/to/karaoke.wav"
```

## What You'll Get

### Scores
- **Overall Score**: 0-100 rating of your performance
- **Pitch Accuracy**: Percentage of notes within ±0.5 semitones
- **Correlation**: How well you follow the melody (0-1)
- **Average Error**: How sharp or flat you tend to sing

### AI Interpretation
- Performance level (Novice to Expert)
- Detailed feedback on your singing
- Personalized suggestions for improvement
- Strengths and weaknesses analysis

### Visualization (Full Analysis Only)
Beautiful charts showing:
- Pitch comparison over time
- Where you sang sharp or flat
- Aligned pitch comparison

## Example API Response

```json
{
  "success": true,
  "scores": {
    "overall_score": 82.3,
    "accuracy_percent": 78.5,
    "correlation": 0.85
  },
  "interpretation": {
    "performance_level": "Advanced",
    "overall_assessment": "Great job! You're hitting most notes accurately...",
    "feedback": [...],
    "suggestions": [...]
  },
  "visualization": "base64_encoded_image..."
}
```

## Troubleshooting

### "Connection refused" error
- Make sure the backend server is running (`python backend.py`)
- Check that port 5000 is not blocked by firewall

### "File format not supported"
- Supported formats: WAV, MP3, OGG, FLAC, M4A
- Try converting your file to WAV format

### "Analysis failed"
- Make sure both files contain vocal audio
- Check that files are not corrupted
- Ensure files are under 50MB

### CORS errors (web client)
- The backend has CORS enabled by default
- If issues persist, check browser console for details

## Next Steps

1. **Read the full API documentation**: See `README_API.md`
2. **Integrate with your app**: Use the provided examples as templates
3. **Customize the scoring**: Modify weights in `generate_ai_interpretation()`
4. **Add authentication**: Implement API keys or OAuth if needed
5. **Deploy to production**: Use Gunicorn + Nginx for production deployment

## File Structure

```
final/
├── backend.py                 # Main Flask API server
├── karaoke.py                 # Core karaoke scoring logic
├── requirements.txt           # Python dependencies
├── example_client.py          # Python client example
├── example_web_client.html    # Web interface example
├── README_API.md              # Full API documentation
├── QUICKSTART.md              # This file
├── uploads/                   # Temporary upload folder (created automatically)
├── results/                   # Results storage (created automatically)
└── output/                    # Client output folder (created by example_client.py)
```

## Support

For detailed API documentation, see `README_API.md`

For issues or questions, open an issue on GitHub or contact the development team.

Happy singing! 🎤
