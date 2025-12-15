"""
Karaoke Scoring Backend API with Gemini AI Integration
=======================================================
Flask-based REST API for karaoke performance analysis with Google Gemini AI for personalized feedback.
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import io
import base64
from datetime import datetime
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import google.generativeai as genai
from PIL import Image

from karaoke import KaraokeScorer

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configuration
UPLOAD_FOLDER = './uploads'
RESULTS_FOLDER = './results'
ALLOWED_EXTENSIONS = {'wav', 'mp3', 'ogg', 'flac', 'm4a'}
MAX_FILE_SIZE = 200 * 1024 * 1024  # 200MB (allows two 50MB+ files)

# Gemini API Configuration
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')  # Set this in environment variables
print(f"Gemini API Key Loaded: {'Yes' if GEMINI_API_KEY else 'No'}")

# Create necessary folders
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['RESULTS_FOLDER'] = RESULTS_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def initialize_gemini():
    """Initialize Gemini AI with API key - tries multiple models"""
    if not GEMINI_API_KEY:
        print("⚠️  WARNING: GEMINI_API_KEY not set. Using fallback analysis.")
        return None

    try:
        genai.configure(api_key=GEMINI_API_KEY)

        # Try models in order of preference (newest to oldest)
        model_names = [
            'gemini-2.0-flash',  # Latest 2.0 Flash
            'gemini-2.0-pro',         # Stable 1.5 Pro
            'gemini-2.5-flash',             # Original Pro (text-only)
        ]

        for model_name in model_names:
            try:
                model = genai.GenerativeModel(model_name)
                # Test if model works by getting model info
                print(f"✓ Using Gemini model: {model_name}")
                return model
            except Exception as model_error:
                print(f"  {model_name} not available: {str(model_error)[:50]}...")
                continue

        print("⚠️  No Gemini models available. Using fallback analysis.")
        return None

    except Exception as e:
        print(f"⚠️  Failed to initialize Gemini: {e}")
        return None


def generate_gemini_interpretation(scores, visualization_base64=None):
    """
    Generate AI-powered interpretation using Google Gemini.
    Analyzes scores and visualization for personalized feedback.

    Parameters:
    -----------
    scores : dict
        Dictionary containing all scoring metrics
    visualization_base64 : str, optional
        Base64 encoded visualization image for visual analysis

    Returns:
    --------
    dict : Comprehensive interpretation with feedback and suggestions
    """
    model = initialize_gemini()

    if not scores:
        return {
            "overall_assessment": "Unable to analyze performance - insufficient vocal data detected.",
            "performance_level": "Unknown",
            "feedback": [],
            "suggestions": ["Ensure you're singing clearly into the microphone",
                          "Check that the audio isn't too quiet or distorted"],
            "strengths": [],
            "weaknesses": [],
            "detailed_metrics": {}
        }

    # If Gemini is not available, use fallback
    if not model:
        return generate_fallback_interpretation(scores)

    try:
        # Determine scoring mode
        mode = scores.get('mode', 'absolute')
        is_relative = mode == 'relative'

        # Prepare mode-specific metrics for the prompt
        if is_relative:
            metrics_text = f"""**Performance Metrics (Relative Mode - Octave-Independent):**
- Overall Score: {scores['overall_score']:.1f}/100
- Direction Accuracy: {scores.get('direction_accuracy', 0):.1f}% (following melodic ups/downs)
- Interval Correlation: {scores.get('interval_correlation', 0):.3f} (pitch change similarity, 0-1 scale)
- Interval Accuracy: {scores.get('interval_accuracy', 0):.1f}% (matching jump sizes within 1 semitone)
- Pitch Accuracy: {scores['accuracy_percent']:.1f}% (notes within ±0.5 semitones after octave adjustment)
- Average Pitch Error: {scores['avg_error_semitones']:+.2f} semitones (after octave normalization)
- Octave Offset: {scores.get('octave_offset', 0):+.1f} octaves (singer's range vs original)
- Contour Correlation: {scores.get('contour_correlation', 0):.3f} (overall melody shape match)
- Frames Analyzed: {scores['total_compared_frames']}

**Note:** This is RELATIVE mode scoring, which focuses on melodic contour rather than absolute pitch. The singer may be in a different octave than the original."""
        else:
            metrics_text = f"""**Performance Metrics (Absolute Mode - Traditional):**
- Overall Score: {scores['overall_score']:.1f}/100
- Pitch Accuracy: {scores['accuracy_percent']:.1f}% (notes within ±0.5 semitones)
- Average Pitch Error: {scores['avg_error_semitones']:+.2f} semitones (positive = sharp, negative = flat)
- Absolute Pitch Error: {scores.get('abs_error_semitones', 0):.2f} semitones
- Melody Correlation: {scores.get('correlation', 0):.3f} (0-1 scale, how well melody contour matches)
- RMSE: {scores.get('rmse_semitones', 0):.2f} semitones
- Frames Analyzed: {scores['total_compared_frames']}

**Note:** This is ABSOLUTE mode scoring, which requires matching exact pitches and octaves."""

        # Prepare the prompt for Gemini
        prompt = f"""You are an expert vocal coach analyzing a karaoke performance. Based on the following metrics, provide a detailed, personalized, and encouraging analysis.

{metrics_text}

**Task:**
Provide a comprehensive analysis in the following JSON format:
{{
  "overall_assessment": "A warm, encouraging 2-3 sentence overall assessment of the performance",
  "performance_level": "One of: Novice, Beginner, Intermediate, Advanced, Expert",
  "feedback": [
    "3-5 specific observations about their performance (mix positive and constructive)",
  ],
  "suggestions": [
    "2-4 actionable tips for improvement (be specific and encouraging)"
  ],
  "strengths": [
    "2-3 specific strengths identified from the metrics"
  ],
  "weaknesses": [
    "1-2 areas that need improvement (phrase constructively)"
  ],
  "detailed_insights": "A paragraph providing deeper musical insights about their singing style, tendencies, and potential"
}}

**Guidelines:**
- Be warm, encouraging, and constructive
- Use the metrics to make specific observations"""

        # Add mode-specific guidelines
        if is_relative:
            prompt += """
- For RELATIVE mode: Focus on melodic contour following, not absolute pitch matching
- If direction accuracy is high (>85%), praise their ability to follow the melody
- If interval correlation is high (>0.7), emphasize good pitch change matching
- If octave offset is significant (>0.8 octaves), acknowledge their different vocal range positively
- Remember: This mode evaluates melody following, not perfect pitch replication"""
        else:
            prompt += """
- For ABSOLUTE mode: Emphasize pitch precision and exact note matching
- If pitch accuracy is high (>80%), emphasize strengths
- If correlation is high (>0.7), praise melody tracking
- If avg_error shows a tendency (>0.3 sharp or <-0.3 flat), mention it with helpful tips"""

        prompt += """
- Make suggestions practical and actionable
- Use musical terminology when appropriate but keep it accessible
- Remember this is meant to be fun - karaoke is about enjoyment!

Return ONLY valid JSON, no markdown formatting or code blocks."""

        # If we have visualization, try to include it in the analysis
        # Note: Only gemini-1.5-pro and gemini-pro-vision support images
        content = [prompt]

        model_name = model._model_name if hasattr(model, '_model_name') else 'unknown'
        supports_vision = 'vision' in model_name.lower() or '1.5' in model_name

        if visualization_base64 and supports_vision:
            try:
                # Decode base64 image
                img_data = base64.b64decode(visualization_base64)
                img = Image.open(io.BytesIO(img_data))

                content.append(img)
                content.append("""
**Visual Analysis:**
The image shows three charts:
1. Top: Original (blue) vs Karaoke (red) pitch over time
2. Middle: Aligned comparison of both performances
3. Bottom: Pitch difference over time (purple line, red=sharp, blue=flat)

Analyze these visualizations and incorporate insights about:
- Consistency of performance (smooth lines vs erratic)
- Specific sections where performance was strong/weak
- Patterns in pitch errors (systematic sharp/flat vs random variation)
- Any notable trends or improvements throughout the song
""")
                print("  Including visualization in Gemini analysis")
            except Exception as e:
                print(f"  Warning: Could not include visualization in Gemini analysis: {e}")
        elif visualization_base64 and not supports_vision:
            print(f"  Note: Model {model_name} does not support image analysis. Skipping visualization.")

        # Generate response
        response = model.generate_content(content)

        # Parse JSON response
        import json
        result_text = response.text.strip()

        # Remove markdown code blocks if present
        if result_text.startswith('```json'):
            result_text = result_text[7:]
        if result_text.startswith('```'):
            result_text = result_text[3:]
        if result_text.endswith('```'):
            result_text = result_text[:-3]
        result_text = result_text.strip()

        interpretation = json.loads(result_text)

        # Add detailed metrics based on mode
        if is_relative:
            interpretation['detailed_metrics'] = {
                "scoring_mode": "Relative (Octave-Independent)",
                "direction_accuracy": f"{scores.get('direction_accuracy', 0):.1f}%",
                "interval_correlation": f"{scores.get('interval_correlation', 0):.3f}",
                "interval_accuracy": f"{scores.get('interval_accuracy', 0):.1f}%",
                "pitch_accuracy": f"{scores['accuracy_percent']:.1f}%",
                "octave_offset": f"{scores.get('octave_offset', 0):+.1f} octaves",
                "average_pitch_error": f"{scores['avg_error_semitones']:+.2f} semitones",
                "frames_analyzed": scores['total_compared_frames']
            }
        else:
            interpretation['detailed_metrics'] = {
                "scoring_mode": "Absolute (Traditional)",
                "pitch_accuracy": f"{scores['accuracy_percent']:.1f}%",
                "average_pitch_error": f"{scores['avg_error_semitones']:+.2f} semitones",
                "pitch_tendency": "Sharp" if scores['avg_error_semitones'] > 0.3 else "Flat" if scores['avg_error_semitones'] < -0.3 else "Centered",
                "melody_correlation": f"{scores.get('correlation', 0):.3f}",
                "frames_analyzed": scores['total_compared_frames']
            }

        interpretation['overall_score'] = f"{scores['overall_score']:.1f}/100"

        return interpretation

    except Exception as e:
        print(f"Error in Gemini analysis: {e}")
        print("Falling back to rule-based analysis")
        return generate_fallback_interpretation(scores)


def generate_fallback_interpretation(scores):
    """
    Fallback interpretation when Gemini is unavailable.
    Uses rule-based logic.
    """
    overall_score = scores['overall_score']
    accuracy = scores['accuracy_percent']
    avg_error = scores['avg_error_semitones']

    # Determine mode
    mode = scores.get('mode', 'absolute')
    is_relative = mode == 'relative'

    # Overall assessment
    if overall_score >= 90:
        overall_assessment = "Outstanding performance! You have excellent pitch control and melody accuracy."
        performance_level = "Expert"
    elif overall_score >= 75:
        overall_assessment = "Great job! You're hitting most notes accurately with good melody tracking."
        performance_level = "Advanced"
    elif overall_score >= 60:
        overall_assessment = "Good effort! You're following the melody but there's room for improvement in pitch accuracy."
        performance_level = "Intermediate"
    elif overall_score >= 40:
        overall_assessment = "Keep practicing! You're getting some notes right, but pitch control needs work."
        performance_level = "Beginner"
    else:
        overall_assessment = "Don't give up! Karaoke takes practice. Focus on listening carefully to the original."
        performance_level = "Novice"

    feedback = []
    suggestions = []
    strengths = []
    weaknesses = []

    if is_relative:
        # Relative mode feedback
        direction_accuracy = scores.get('direction_accuracy', 0)
        interval_correlation = scores.get('interval_correlation', 0)
        interval_accuracy = scores.get('interval_accuracy', 0)
        octave_offset = scores.get('octave_offset', 0)

        # Octave offset feedback
        if abs(octave_offset) >= 0.8:
            octave_dir = "lower" if octave_offset < 0 else "higher"
            feedback.append(f"Your vocal range is about {abs(octave_offset):.1f} octaves {octave_dir} than the original, which is perfectly fine!")

        # Direction accuracy
        if direction_accuracy >= 90:
            feedback.append(f"Excellent melodic direction matching ({direction_accuracy:.1f}%)!")
            strengths.append("Strong melodic direction following")
        elif direction_accuracy >= 75:
            feedback.append(f"Great melodic direction ({direction_accuracy:.1f}%).")
            strengths.append("Good melodic direction")
        elif direction_accuracy >= 60:
            feedback.append(f"Good melodic direction ({direction_accuracy:.1f}%).")
            suggestions.append("Focus on the melodic contour - when does the pitch go up vs down?")
        else:
            feedback.append(f"Melodic direction needs work ({direction_accuracy:.1f}%).")
            suggestions.append("Try humming the melody first to internalize the pitch movements")
            weaknesses.append("Melodic direction tracking")

        # Interval correlation
        if interval_correlation >= 0.75:
            strengths.append("Outstanding interval matching")
        elif interval_correlation >= 0.5:
            suggestions.append("Work on making your pitch jumps match the original more precisely")
        else:
            weaknesses.append("Interval accuracy")

        detailed_metrics = {
            "scoring_mode": "Relative (Octave-Independent)",
            "direction_accuracy": f"{direction_accuracy:.1f}%",
            "interval_correlation": f"{interval_correlation:.3f}",
            "interval_accuracy": f"{interval_accuracy:.1f}%",
            "pitch_accuracy": f"{accuracy:.1f}%",
            "octave_offset": f"{octave_offset:+.1f} octaves",
            "average_pitch_error": f"{avg_error:+.2f} semitones",
            "frames_analyzed": scores['total_compared_frames']
        }
    else:
        # Absolute mode feedback
        correlation = scores.get('correlation', 0)

        # Pitch accuracy feedback
        if accuracy >= 80:
            feedback.append(f"Excellent pitch accuracy ({accuracy:.1f}%)!")
            strengths.append("Strong pitch accuracy")
        elif accuracy >= 60:
            feedback.append(f"Good pitch accuracy ({accuracy:.1f}%).")
            suggestions.append("Practice with a piano or tuner app to improve pitch precision")
        else:
            feedback.append(f"Pitch accuracy needs improvement ({accuracy:.1f}%).")
            suggestions.append("Start with simpler songs in your comfortable vocal range")
            weaknesses.append("Pitch accuracy")

        # Sharp/Flat tendency
        if abs(avg_error) > 0.5:
            if avg_error > 0:
                feedback.append(f"You tend to sing sharp (about {avg_error:.2f} semitones higher).")
                suggestions.append("Try relaxing your throat and singing slightly lower")
            else:
                feedback.append(f"You tend to sing flat (about {abs(avg_error):.2f} semitones lower).")
                suggestions.append("Focus on breath support and aim slightly higher")

        # Melody tracking
        if correlation >= 0.8:
            feedback.append(f"Excellent melody tracking!")
            strengths.append("Good melody tracking")
        elif correlation >= 0.6:
            feedback.append(f"Good melody tracking.")
            suggestions.append("Pay closer attention to melodic jumps and intervals")
        else:
            weaknesses.append("Melody tracking")

        detailed_metrics = {
            "scoring_mode": "Absolute (Traditional)",
            "pitch_accuracy": f"{accuracy:.1f}%",
            "average_pitch_error": f"{avg_error:+.2f} semitones",
            "pitch_tendency": "Sharp" if avg_error > 0.3 else "Flat" if avg_error < -0.3 else "Centered",
            "melody_correlation": f"{correlation:.3f}",
            "frames_analyzed": scores['total_compared_frames']
        }

    return {
        "overall_assessment": overall_assessment,
        "performance_level": performance_level,
        "overall_score": f"{overall_score:.1f}/100",
        "feedback": feedback if feedback else ["Keep practicing!"],
        "suggestions": suggestions if suggestions else ["Keep practicing - you're improving!"],
        "strengths": strengths if strengths else ["You're learning!"],
        "weaknesses": weaknesses if weaknesses else ["Keep up the good work!"],
        "detailed_metrics": detailed_metrics
    }


def save_visualization_as_base64(fig):
    """Convert matplotlib figure to base64 encoded string"""
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=150, bbox_inches='tight')
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode('utf-8')
    buf.close()
    plt.close(fig)
    return img_base64


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    gemini_status = "enabled" if GEMINI_API_KEY else "disabled (using fallback)"
    return jsonify({
        "status": "healthy",
        "service": "Karaoke Scoring API with Gemini AI",
        "version": "2.0.0",
        "gemini_ai": gemini_status
    })


@app.route('/analyze', methods=['POST'])
def analyze_karaoke():
    """
    Main endpoint for karaoke analysis with Gemini AI.
    Accepts two audio files and returns comprehensive AI-powered analysis.
    """
    try:
        # Validate request
        if 'original_audio' not in request.files or 'user_audio' not in request.files:
            return jsonify({
                "error": "Missing audio files. Please provide both 'original_audio' and 'user_audio'"
            }), 400

        original_file = request.files['original_audio']
        user_file = request.files['user_audio']

        # Get scoring mode (default to 'relative')
        mode = request.form.get('mode', 'relative').lower()
        if mode not in ['relative', 'absolute']:
            mode = 'relative'

        # Get preprocessing options (default to enabled)
        enable_vocal_separation = request.form.get('vocal_separation', 'true').lower() == 'true'
        enable_noise_reduction = request.form.get('noise_reduction', 'true').lower() == 'true'

        if original_file.filename == '' or user_file.filename == '':
            return jsonify({"error": "No files selected"}), 400

        if not allowed_file(original_file.filename) or not allowed_file(user_file.filename):
            return jsonify({
                "error": f"Invalid file format. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
            }), 400

        # Save uploaded files
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        original_filename = secure_filename(f"original_{timestamp}_{original_file.filename}")
        user_filename = secure_filename(f"user_{timestamp}_{user_file.filename}")

        original_path = os.path.join(app.config['UPLOAD_FOLDER'], original_filename)
        user_path = os.path.join(app.config['UPLOAD_FOLDER'], user_filename)

        original_file.save(original_path)
        user_file.save(user_path)

        print(f"\n{'='*60}")
        print(f"Analyzing: {user_filename} (mode: {mode})")
        print(f"Preprocessing: Vocal Separation={enable_vocal_separation}, Noise Reduction={enable_noise_reduction}")
        print(f"{'='*60}")

        # Run karaoke analysis with specified mode and preprocessing
        scorer = KaraokeScorer(
            original_path,
            user_path,
            enable_vocal_separation=enable_vocal_separation,
            enable_noise_reduction=enable_noise_reduction
        )
        scores, fig = scorer.run_analysis(mode=mode)

        # Convert visualization to base64
        visualization_base64 = None
        if fig:
            visualization_base64 = save_visualization_as_base64(fig)

        # Generate Gemini AI interpretation (with visualization analysis)
        print("\n🤖 Generating Gemini AI interpretation...")
        interpretation = generate_gemini_interpretation(scores, visualization_base64)

        # Clean up uploaded files
        try:
            os.remove(original_path)
            os.remove(user_path)
        except:
            pass

        # Prepare response
        response = {
            "success": True,
            "timestamp": timestamp,
            "mode": mode,
            "scores": scores,
            "interpretation": interpretation,
            "visualization": visualization_base64,
            "ai_powered": bool(GEMINI_API_KEY)
        }

        return jsonify(response), 200

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({
            "error": f"Analysis failed: {str(e)}"
        }), 500


@app.route('/analyze/quick', methods=['POST'])
def analyze_karaoke_quick():
    """Quick analysis endpoint - returns only scores with AI interpretation, no visualization."""
    try:
        if 'original_audio' not in request.files or 'user_audio' not in request.files:
            return jsonify({"error": "Missing audio files"}), 400

        original_file = request.files['original_audio']
        user_file = request.files['user_audio']

        # Get scoring mode (default to 'relative')
        mode = request.form.get('mode', 'relative').lower()
        if mode not in ['relative', 'absolute']:
            mode = 'relative'

        # Get preprocessing options (default to enabled)
        enable_vocal_separation = request.form.get('vocal_separation', 'true').lower() == 'true'
        enable_noise_reduction = request.form.get('noise_reduction', 'true').lower() == 'true'

        if not allowed_file(original_file.filename) or not allowed_file(user_file.filename):
            return jsonify({
                "error": f"Invalid file format. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
            }), 400

        # Save files
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        original_path = os.path.join(app.config['UPLOAD_FOLDER'], f"quick_orig_{timestamp}.wav")
        user_path = os.path.join(app.config['UPLOAD_FOLDER'], f"quick_user_{timestamp}.wav")

        original_file.save(original_path)
        user_file.save(user_path)

        # Run analysis without visualization (with preprocessing and quick mode enabled)
        scorer = KaraokeScorer(
            original_path,
            user_path,
            enable_vocal_separation=enable_vocal_separation,
            enable_noise_reduction=enable_noise_reduction,
            quick_mode=True  # Enable quick mode for faster processing
        )

        orig_y, orig_sr = scorer.load_audio(original_path)
        user_y, user_sr = scorer.load_audio(user_path)

        orig_f0, orig_times, _ = scorer.extract_pitch(orig_y, orig_sr)
        user_f0, user_times, _ = scorer.extract_pitch(user_y, user_sr)

        orig_midi = scorer.convert_to_midi(orig_f0)
        user_midi = scorer.convert_to_midi(user_f0)

        aligned_orig, aligned_user, _ = scorer.align_sequences(
            orig_times, orig_midi, user_times, user_midi
        )

        scores = scorer.calculate_scores(aligned_orig, aligned_user, mode=mode)

        # Generate Gemini interpretation (without visualization)
        interpretation = generate_gemini_interpretation(scores)

        # Clean up
        try:
            os.remove(original_path)
            os.remove(user_path)
        except:
            pass

        return jsonify({
            "success": True,
            "mode": mode,
            "scores": scores,
            "interpretation": interpretation,
            "ai_powered": bool(GEMINI_API_KEY)
        }), 200

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Quick analysis failed: {str(e)}"}), 500


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file size too large errors"""
    return jsonify({
        "error": f"File too large. Maximum size is {MAX_FILE_SIZE // (1024*1024)}MB"
    }), 413


if __name__ == '__main__':
    print("="*60)
    print("KARAOKE SCORING BACKEND API - GEMINI AI POWERED")
    print("="*60)
    print(f"Upload folder: {UPLOAD_FOLDER}")
    print(f"Results folder: {RESULTS_FOLDER}")
    print(f"Allowed formats: {', '.join(ALLOWED_EXTENSIONS)}")
    print(f"Max file size: {MAX_FILE_SIZE // (1024*1024)}MB")

    if GEMINI_API_KEY:
        print(f"🤖 Gemini AI: ENABLED")
    else:
        print(f"⚠️  Gemini AI: DISABLED (set GEMINI_API_KEY env variable)")
        print(f"   Using fallback rule-based analysis")

    print("="*60)
    print("\nStarting server...")
    print("API Endpoints:")
    print("  GET  /health              - Health check")
    print("  POST /analyze             - Full analysis with AI + visualization")
    print("  POST /analyze/quick       - Quick analysis with AI")
    print("="*60)

    app.run(debug=True, host='0.0.0.0', port=5000)
