"""
Karaoke Scoring Backend API
============================
Flask-based REST API for karaoke performance analysis.
Accepts audio files, processes them through the KaraokeScorer, and returns scores with AI interpretations.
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

from karaoke import KaraokeScorer

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configuration
UPLOAD_FOLDER = './uploads'
RESULTS_FOLDER = './results'
ALLOWED_EXTENSIONS = {'wav', 'mp3', 'ogg', 'flac', 'm4a'}
MAX_FILE_SIZE = 200 * 1024 * 1024  # 200MB (allows two 50MB+ files)

# Create necessary folders
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['RESULTS_FOLDER'] = RESULTS_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def generate_ai_interpretation(scores):
    """
    Generate AI-powered interpretation of karaoke scores.
    Provides detailed feedback based on performance metrics.

    Parameters:
    -----------
    scores : dict
        Dictionary containing all scoring metrics

    Returns:
    --------
    dict : Comprehensive interpretation with feedback and suggestions
    """
    if not scores:
        return {
            "overall_assessment": "Unable to analyze performance - insufficient vocal data detected.",
            "feedback": [],
            "suggestions": ["Ensure you're singing clearly into the microphone",
                          "Check that the audio isn't too quiet or distorted"]
        }

    mode = scores.get('mode', 'absolute')
    overall_score = scores['overall_score']
    accuracy = scores['accuracy_percent']
    avg_error = scores['avg_error_semitones']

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

    if mode == 'relative':
        # Relative mode feedback
        direction_accuracy = scores['direction_accuracy']
        interval_correlation = scores['interval_correlation']
        interval_accuracy = scores['interval_accuracy']
        octave_offset = scores['octave_offset']

        # Octave offset feedback
        if abs(octave_offset) >= 0.8:
            octave_dir = "lower" if octave_offset < 0 else "higher"
            feedback.append(f"Your vocal range is about {abs(octave_offset):.1f} octaves {octave_dir} than the original singer, which is perfectly fine! We're evaluating your melodic contour.")

        # Direction matching feedback
        if direction_accuracy >= 90:
            feedback.append(f"Excellent melodic direction matching ({direction_accuracy:.1f}%)! You're going up and down with the melody perfectly.")
        elif direction_accuracy >= 75:
            feedback.append(f"Great melodic direction ({direction_accuracy:.1f}%)! You're following the melody's ups and downs very well.")
        elif direction_accuracy >= 60:
            feedback.append(f"Good melodic direction ({direction_accuracy:.1f}%). You're mostly following the melody shape.")
            suggestions.append("Focus on the melodic contour - when does the pitch go up vs down?")
        else:
            feedback.append(f"Melodic direction needs work ({direction_accuracy:.1f}%). Practice following the melody's shape.")
            suggestions.append("Try humming the melody first to internalize the pitch movements")
            suggestions.append("Pay attention to when the melody rises and falls")

        # Interval correlation feedback
        if interval_correlation >= 0.75:
            feedback.append(f"Outstanding interval matching! Your pitch changes closely mirror the original (correlation: {interval_correlation:.3f}).")
        elif interval_correlation >= 0.5:
            feedback.append(f"Good interval tracking (correlation: {interval_correlation:.3f}). Your pitch jumps are similar to the original.")
            suggestions.append("Work on making your pitch jumps match the original more precisely")
        elif interval_correlation >= 0.3:
            feedback.append(f"Moderate interval tracking (correlation: {interval_correlation:.3f}). The general movement is there.")
            suggestions.append("Practice the intervals - pay attention to how far up or down each note moves")
        else:
            feedback.append(f"Interval tracking needs improvement (correlation: {interval_correlation:.3f}).")
            suggestions.append("Focus on matching the size of pitch jumps in the melody")

        # Interval accuracy feedback
        if interval_accuracy >= 80:
            feedback.append(f"Excellent interval accuracy ({interval_accuracy:.1f}%)! Your pitch jumps are very close in size.")
        elif interval_accuracy >= 60:
            suggestions.append("Try to match the size of melodic leaps more precisely")

        # Sharp/Flat tendency (after octave normalization)
        if abs(avg_error) > 0.5:
            if avg_error > 0:
                feedback.append(f"You tend to sing slightly sharp (about {avg_error:.2f} semitones) after adjusting for octave.")
                suggestions.append("Try relaxing your throat and singing slightly lower")
            else:
                feedback.append(f"You tend to sing slightly flat (about {abs(avg_error):.2f} semitones) after adjusting for octave.")
                suggestions.append("Focus on breath support and aim slightly higher on the notes")
        else:
            feedback.append("Your pitch centering is excellent within your vocal range!")

        # Strengths and weaknesses
        strengths = []
        weaknesses = []

        if direction_accuracy >= 75:
            strengths.append("Strong melodic direction following")
        else:
            weaknesses.append("Melodic direction tracking")

        if interval_correlation >= 0.6:
            strengths.append("Good interval matching")
        else:
            weaknesses.append("Interval accuracy")

        if abs(avg_error) <= 0.4:
            strengths.append("Well-centered pitch within your range")
        else:
            weaknesses.append("Pitch centering (sharp/flat tendency)")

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
        # Absolute mode feedback (original logic)
        correlation = scores['correlation']

        # Pitch accuracy feedback
        if accuracy >= 80:
            feedback.append(f"Excellent pitch accuracy ({accuracy:.1f}%)! You're hitting notes very precisely.")
        elif accuracy >= 60:
            feedback.append(f"Good pitch accuracy ({accuracy:.1f}%). Most of your notes are close to the target.")
            suggestions.append("Practice with a piano or tuner app to improve pitch precision")
        elif accuracy >= 40:
            feedback.append(f"Moderate pitch accuracy ({accuracy:.1f}%). Many notes are close but not quite on target.")
            suggestions.append("Try humming along with the original first to internalize the melody")
            suggestions.append("Use pitch training apps to develop your ear")
        else:
            feedback.append(f"Pitch accuracy needs improvement ({accuracy:.1f}%). Focus on matching the original notes.")
            suggestions.append("Start with simpler songs in your comfortable vocal range")
            suggestions.append("Practice singing scales to improve pitch control")

        # Sharp/Flat tendency feedback
        if abs(avg_error) > 0.5:
            if avg_error > 0:
                feedback.append(f"You tend to sing sharp (about {avg_error:.2f} semitones higher than the original).")
                suggestions.append("Try relaxing your throat and singing slightly lower")
            else:
                feedback.append(f"You tend to sing flat (about {abs(avg_error):.2f} semitones lower than the original).")
                suggestions.append("Focus on breath support and aim slightly higher on the notes")
        else:
            feedback.append("Your pitch centering is excellent - you're neither consistently sharp nor flat.")

        # Melody contour feedback
        if correlation >= 0.8:
            feedback.append(f"Excellent melody tracking (correlation: {correlation:.3f})! You're following the tune beautifully.")
        elif correlation >= 0.6:
            feedback.append(f"Good melody tracking (correlation: {correlation:.3f}). You're capturing the overall shape of the melody.")
            suggestions.append("Pay closer attention to the melodic jumps and intervals")
        elif correlation >= 0.4:
            feedback.append(f"Moderate melody tracking (correlation: {correlation:.3f}). The general direction is there but needs refinement.")
            suggestions.append("Listen to the song multiple times before singing")
            suggestions.append("Try singing along with the original to learn the melody better")
        else:
            feedback.append(f"Melody tracking needs work (correlation: {correlation:.3f}). Focus on learning the tune first.")
            suggestions.append("Practice the melody without lyrics first")
            suggestions.append("Break the song into small sections and master each part")

        # Strengths and weaknesses
        strengths = []
        weaknesses = []

        if accuracy >= 70:
            strengths.append("Strong pitch accuracy")
        else:
            weaknesses.append("Pitch accuracy")

        if correlation >= 0.7:
            strengths.append("Good melody tracking")
        else:
            weaknesses.append("Melody tracking")

        if abs(avg_error) <= 0.3:
            strengths.append("Well-centered pitch (not sharp or flat)")
        else:
            weaknesses.append("Pitch tendency (too sharp or flat)")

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
        "feedback": feedback,
        "suggestions": suggestions,
        "strengths": strengths if strengths else ["You're learning! Every performance is progress."],
        "weaknesses": weaknesses if weaknesses else ["Keep up the great work!"],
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
    return jsonify({
        "status": "healthy",
        "service": "Karaoke Scoring API",
        "version": "1.0.0"
    })


@app.route('/analyze', methods=['POST'])
def analyze_karaoke():
    """
    Main endpoint for karaoke analysis.
    Accepts two audio files (original and user recording) and returns comprehensive analysis.

    Expected form data:
    - original_audio: Audio file of the original song
    - user_audio: Audio file of the user's karaoke performance
    - mode (optional): 'relative' (default) or 'absolute' scoring mode

    Returns:
    - JSON with scores, AI interpretation, and visualization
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

        # Validate filenames
        if original_file.filename == '' or user_file.filename == '':
            return jsonify({
                "error": "No files selected"
            }), 400

        # Validate file extensions
        if not allowed_file(original_file.filename) or not allowed_file(user_file.filename):
            return jsonify({
                "error": f"Invalid file format. Allowed formats: {', '.join(ALLOWED_EXTENSIONS)}"
            }), 400

        # Save uploaded files
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        original_filename = secure_filename(f"original_{timestamp}_{original_file.filename}")
        user_filename = secure_filename(f"user_{timestamp}_{user_file.filename}")

        original_path = os.path.join(app.config['UPLOAD_FOLDER'], original_filename)
        user_path = os.path.join(app.config['UPLOAD_FOLDER'], user_filename)

        original_file.save(original_path)
        user_file.save(user_path)

        # Run karaoke analysis with specified mode and preprocessing options
        scorer = KaraokeScorer(
            original_path,
            user_path,
            enable_vocal_separation=enable_vocal_separation,
            enable_noise_reduction=enable_noise_reduction
        )
        scores, fig = scorer.run_analysis(mode=mode)

        # Generate AI interpretation
        interpretation = generate_ai_interpretation(scores)

        # Convert visualization to base64
        visualization_base64 = None
        if fig:
            visualization_base64 = save_visualization_as_base64(fig)

        # Clean up uploaded files (optional - comment out if you want to keep them)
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
            "visualization": visualization_base64
        }

        return jsonify(response), 200

    except Exception as e:
        return jsonify({
            "error": f"Analysis failed: {str(e)}"
        }), 500


@app.route('/analyze/quick', methods=['POST'])
def analyze_karaoke_quick():
    """
    Quick analysis endpoint - returns only scores without visualization.
    Faster processing for real-time feedback.

    Expected form data:
    - original_audio: Audio file of the original song
    - user_audio: Audio file of the user's karaoke performance
    - mode (optional): 'relative' (default) or 'absolute' scoring mode
    """
    try:
        if 'original_audio' not in request.files or 'user_audio' not in request.files:
            return jsonify({
                "error": "Missing audio files"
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

        # Load and process audio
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
        interpretation = generate_ai_interpretation(scores)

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
            "interpretation": interpretation
        }), 200

    except Exception as e:
        return jsonify({
            "error": f"Quick analysis failed: {str(e)}"
        }), 500


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file size too large errors"""
    return jsonify({
        "error": f"File too large. Maximum size is {MAX_FILE_SIZE // (1024*1024)}MB"
    }), 413


if __name__ == '__main__':
    print("="*60)
    print("KARAOKE SCORING BACKEND API")
    print("="*60)
    print(f"Upload folder: {UPLOAD_FOLDER}")
    print(f"Results folder: {RESULTS_FOLDER}")
    print(f"Allowed formats: {', '.join(ALLOWED_EXTENSIONS)}")
    print(f"Max file size: {MAX_FILE_SIZE // (1024*1024)}MB")
    print("="*60)
    print("\nStarting server...")
    print("API Endpoints:")
    print("  GET  /health              - Health check")
    print("  POST /analyze             - Full analysis with visualization")
    print("  POST /analyze/quick       - Quick analysis without visualization")
    print("="*60)

    app.run(debug=True, host='0.0.0.0', port=5000)
