# ⚡ Quick Start Guide

Get your AI-powered Karaoke Scoring System running in 5 minutes!

---

## 🎯 What You're Getting

- **Dual Scoring Modes**: Relative (octave-flexible) or Absolute (pitch-perfect)
- **Audio Preprocessing**: Vocal separation + noise reduction built-in
- **Performance Optimized**: 2.5x faster with quick mode (~2 minutes vs 5)
- **AI-Powered**: Optional Google Gemini integration
- **Modern UI**: React frontend with mode selection

---

## Step 1: Install Dependencies

```bash
cd D:\GitHub\python\4103\final-project\final
pip install -r requirements.txt
```

**This installs:**
- Flask 3.0.0 (web framework)
- librosa 0.10.1 (audio processing)
- google-generativeai (Gemini AI - optional)
- numpy, scipy (scientific computing)
- matplotlib (visualizations)
- flask-cors (frontend integration)

---

## Step 2: Optional - Set Gemini API Key

**Skip this if you don't have a Gemini API key (fallback mode will work)**

### PowerShell (Windows):
```powershell
$env:GEMINI_API_KEY="your-api-key-here"
```

### Bash (macOS/Linux):
```bash
export GEMINI_API_KEY="your-api-key-here"
```

**Get a free key:** https://makersuite.google.com/app/apikey

---

## Step 3: Start the Backend

```bash
python backend_gemini.py
```

**You should see:**
```
============================================================
KARAOKE SCORING BACKEND API - GEMINI AI POWERED
============================================================
Upload folder: ./uploads
Results folder: ./results
Allowed formats: wav, mp3, ogg, flac, m4a
Max file size: 200MB
🤖 Gemini AI: ENABLED  (or DISABLED if no key)
============================================================

Starting server...
API Endpoints:
  GET  /health              - Health check
  POST /analyze             - Full analysis (~3.5 min)
  POST /analyze/quick       - Quick analysis (~2 min)
============================================================
 * Running on http://0.0.0.0:5000
```

**Backend is now running!** 🎉

---

## Step 4: Start the Frontend (Optional)

### Option A: Use the React Frontend (Recommended)

**New terminal:**
```bash
cd D:\GitHub\python\4103\final-project\final\karaoke-frontend

# Install dependencies (first time only)
npm install

# Start frontend
npm run dev
```

**Open in browser:** `http://localhost:5173`

**Features:**
- Beautiful UI with mode selection
- File upload with validation
- Real-time progress
- Results visualization

### Option B: Use API Directly (No Frontend)

Skip to Step 5 for API testing examples

---

## Step 5: Test the API

### Option A: Use the React Frontend

1. Open `http://localhost:5173`
2. Upload original song and your karaoke recording
3. Choose scoring mode:
   - **Relative Mode (Recommended)**: Flexible, octave-independent
   - **Absolute Mode**: Strict, pitch-perfect evaluation
4. Click **"Quick Analysis"** (2 min) or **"Full AI Analysis"** (3.5 min)
5. View your results!

### Option B: Use cURL

**Quick Analysis (Fast - 2 minutes):**
```bash
curl -X POST http://localhost:5000/analyze/quick \
  -F "original_audio=@path/to/original.wav" \
  -F "user_audio=@path/to/your_recording.wav" \
  -F "mode=relative"
```

**Full Analysis (Includes Visualization - 3.5 minutes):**
```bash
curl -X POST http://localhost:5000/analyze \
  -F "original_audio=@path/to/original.wav" \
  -F "user_audio=@path/to/your_recording.wav" \
  -F "mode=relative"
```

**With Preprocessing Options:**
```bash
curl -X POST http://localhost:5000/analyze/quick \
  -F "original_audio=@original.wav" \
  -F "user_audio=@user.wav" \
  -F "mode=relative" \
  -F "vocal_separation=true" \
  -F "noise_reduction=true"
```

### Option C: Python Client

```python
import requests

# Quick analysis
response = requests.post(
    'http://localhost:5000/analyze/quick',
    files={
        'original_audio': open('original.wav', 'rb'),
        'user_audio': open('my_singing.wav', 'rb')
    },
    data={
        'mode': 'relative'  # or 'absolute'
    }
)

result = response.json()
print(f"Score: {result['scores']['overall_score']}/100")
print(f"Mode: {result['scores']['mode']}")
```

---

## 📊 What You'll Get

### Scores (Mode-Dependent)

**Relative Mode Scores:**
- **Overall Score**: 0-100 composite rating
- **Direction Accuracy**: % correct pitch movements (up/down)
- **Interval Correlation**: Pitch change similarity (0-1)
- **Interval Accuracy**: % matching jump sizes
- **Octave Offset**: Your vocal range vs. original
- **Pitch Accuracy**: % notes within ±0.5 semitones (after adjustment)

**Absolute Mode Scores:**
- **Overall Score**: 0-100 composite rating
- **Pitch Accuracy**: % notes within ±0.5 semitones
- **Melody Correlation**: How well you follow melody (0-1)
- **Average Error**: Sharp (+) or flat (-) tendency
- **RMSE**: Root mean square error
- **Absolute Error**: Average deviation

### AI Interpretation
- Performance level (Novice → Expert)
- Mode-specific detailed feedback
- Personalized improvement suggestions
- Strengths and weaknesses analysis
- Encouraging, supportive coaching

### Visualization (Full Analysis Only)
Beautiful charts showing:
- Pitch comparison over time
- Sharp/flat error visualization
- Aligned pitch comparison

---

## 📋 Example API Response

### Relative Mode Response
```json
{
  "success": true,
  "mode": "relative",
  "scores": {
    "mode": "relative",
    "overall_score": 87.3,
    "direction_accuracy": 94.2,
    "interval_correlation": 0.87,
    "interval_accuracy": 88.5,
    "accuracy_percent": 82.1,
    "octave_offset": 1.2,
    "contour_correlation": 0.91,
    "avg_error_semitones": 0.15,
    "total_compared_frames": 1234
  },
  "interpretation": {
    "performance_level": "Advanced",
    "overall_assessment": "Great job! You're following the melody very well...",
    "feedback": [
      "Excellent melodic direction matching (94.2%)!",
      "Outstanding interval matching (correlation: 0.87)",
      "Your vocal range is about 1.2 octaves higher..."
    ],
    "suggestions": [
      "Focus on matching interval sizes more precisely",
      "Try breath support exercises..."
    ],
    "strengths": ["Melodic contour", "Direction matching"],
    "weaknesses": ["Interval precision"],
    "insights": "Your performance shows excellent understanding..."
  },
  "visualization": "base64_encoded_image..." // Full analysis only
}
```

### Absolute Mode Response
```json
{
  "success": true,
  "mode": "absolute",
  "scores": {
    "mode": "absolute",
    "overall_score": 78.5,
    "accuracy_percent": 75.2,
    "correlation": 0.85,
    "avg_error_semitones": 0.23,
    "rmse_semitones": 1.15,
    "abs_error_semitones": 0.89,
    "total_compared_frames": 1234
  },
  "interpretation": {
    "performance_level": "Advanced",
    "overall_assessment": "Good effort! You're hitting most notes...",
    "feedback": [...],
    "suggestions": [...]
  }
}
```

---

## ⚡ Performance Tips

### Processing Times (60s audio on RTX 1650, 16GB RAM)

| Endpoint | Preprocessing | Time | Best For |
|----------|---------------|------|----------|
| `/analyze/quick` | On | **~2 min** | Practice, batch processing |
| `/analyze` | On | ~3.5 min | Final reports, visualizations |
| `/analyze/quick` | Off | ~1 min | Testing, development |

### Speed vs Accuracy Trade-offs

**Quick Mode (`/analyze/quick`):**
- ✅ 2.5x faster processing
- ✅ <2% accuracy difference
- ✅ No visualization generated
- ✅ Perfect for practice sessions

**Full Mode (`/analyze`):**
- ✅ Maximum accuracy
- ✅ Includes visualization charts
- ✅ Best for final scoring
- ✅ Takes longer (~3.5 min)

**Disable Preprocessing (fastest, less accurate):**
```bash
curl -X POST http://localhost:5000/analyze/quick \
  -F "original_audio=@song.wav" \
  -F "user_audio=@user.wav" \
  -F "vocal_separation=false" \
  -F "noise_reduction=false"
```

---

## 🎛️ Choosing a Scoring Mode

### Use Relative Mode When:
- ✅ You sing in a different octave than the original
- ✅ You have a different vocal range (male vs female vocals)
- ✅ You want to focus on melody following, not exact pitches
- ✅ You're practicing for fun/karaoke
- ✅ **Recommended for most users** 🌟

### Use Absolute Mode When:
- ✅ You want traditional "pitch-perfect" scoring
- ✅ You can match the exact octave of the original
- ✅ You need strict replication criteria
- ✅ Professional vocal assessment needed
- ✅ You're competing in a strict karaoke contest

**Default:** Relative mode (if not specified)

---

## 🔧 Troubleshooting

### "Connection refused" error
**Fix:**
- Make sure backend is running: `python backend_gemini.py`
- Check port 5000 is not blocked by firewall
- Verify backend shows "Running on http://0.0.0.0:5000"

### "File format not supported"
**Fix:**
- Supported formats: WAV, MP3, OGG, FLAC, M4A
- Try converting to WAV format
- Check file is not corrupted

### "Analysis failed" or timeout
**Fix:**
- Ensure both files contain vocal audio
- Check files are under 200MB
- Try quick mode first (`/analyze/quick`)
- Disable preprocessing to test: `vocal_separation=false&noise_reduction=false`

### Processing takes too long (>10 minutes)
**Fix:**
- Use `/analyze/quick` instead of `/analyze` (2x faster)
- Check your audio file length (longer = more time)
- Try disabling preprocessing for testing
- Your 5-minute processing should be ~2 minutes with quick mode

### CORS errors (web client)
**Fix:**
- Backend has CORS enabled by default
- Check browser console for details
- Ensure frontend is running on localhost:5173

### Gemini AI not working
**Fix:**
- Check API key is set: `echo $env:GEMINI_API_KEY`
- Verify key is valid at https://makersuite.google.com/app/apikey
- System will fallback to rule-based analysis if Gemini fails
- Check backend console for Gemini status

### Frontend won't start
**Fix:**
```bash
cd karaoke-frontend
rm -rf node_modules package-lock.json
npm install
npm run dev
```

---

## 📖 Next Steps

### 1. Read the Documentation
- **`PROJECT_SUMMARY.md`**: Complete feature overview
- **`RELATIVE_SCORING_GUIDE.md`**: Technical details on relative mode
- **`PREPROCESSING_GUIDE.md`**: Audio preprocessing deep dive
- **`README_API.md`**: Complete API reference

### 2. Test Both Modes
Try the same recording with both modes:
```bash
# Relative mode
curl -X POST http://localhost:5000/analyze/quick \
  -F "original_audio=@song.wav" \
  -F "user_audio=@user.wav" \
  -F "mode=relative"

# Absolute mode
curl -X POST http://localhost:5000/analyze/quick \
  -F "original_audio=@song.wav" \
  -F "user_audio=@user.wav" \
  -F "mode=absolute"
```

Compare scores and feedback!

### 3. Experiment with Preprocessing
Test different combinations:
```bash
# All preprocessing (default)
-F "vocal_separation=true" -F "noise_reduction=true"

# Only vocal separation
-F "vocal_separation=true" -F "noise_reduction=false"

# Only noise reduction
-F "vocal_separation=false" -F "noise_reduction=true"

# No preprocessing (fastest)
-F "vocal_separation=false" -F "noise_reduction=false"
```

### 4. Customize Scoring Weights
Edit `karaoke.py` line 645-651 to adjust how relative mode calculates scores:
```python
overall_score = (
    0.35 * direction_accuracy +                    # Change these weights
    0.25 * (100 * max(0, interval_correlation)) +
    0.20 * interval_accuracy +
    0.15 * accuracy_percent +
    0.05 * (100 * max(0, contour_correlation))
)
```

### 5. Deploy to Production (Optional)
If you need faster processing:
- **CPU-Optimized Cloud**: AWS c7i.xlarge (~$0.17/hour) → 1 min processing
- **NOT GPU Cloud**: No benefit without code rewrite, wastes money
- See `PROJECT_SUMMARY.md` deployment section for details

---

## 🎯 Quick Reference

### Endpoints
| Endpoint | Speed | Visualization | Use Case |
|----------|-------|---------------|----------|
| `/analyze` | ~3.5 min | ✅ Yes | Final scoring |
| `/analyze/quick` | **~2 min** | ❌ No | Practice, batch |
| `/health` | Instant | - | Status check |

### Scoring Modes
| Mode | Default | Octave Penalty | Best For |
|------|---------|----------------|----------|
| `relative` | ✅ Yes | ❌ No | Different vocal ranges |
| `absolute` | No | ✅ Yes | Pitch-perfect matching |

### Preprocessing
| Feature | Default | Speed Impact | Accuracy Impact |
|---------|---------|--------------|-----------------|
| Vocal Separation | ✅ On | +30% time | +5-10% accuracy |
| Noise Reduction | ✅ On | +20% time | +3-5% accuracy |

---

## 🚀 You're Ready!

Your karaoke scoring system is now running with:

- ✅ Dual scoring modes (Relative + Absolute)
- ✅ Audio preprocessing (vocal separation + noise reduction)
- ✅ Performance optimizations (2.5x faster)
- ✅ Optional AI-powered feedback (Gemini)
- ✅ Modern React UI (optional)
- ✅ Production-ready API

**Processing time: 5 minutes → 2 minutes with quick mode!** ⚡

---

## 📞 Support

- **Bug reports**: Open an issue on GitHub
- **Feature requests**: See `PROJECT_SUMMARY.md` for roadmap
- **API docs**: See `README_API.md`
- **Technical details**: See `RELATIVE_SCORING_GUIDE.md` and `PREPROCESSING_GUIDE.md`

Happy singing! 🎤✨
