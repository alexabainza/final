import librosa
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import interp1d
from scipy.stats import pearsonr
from scipy.ndimage import median_filter
from concurrent.futures import ThreadPoolExecutor
import warnings
warnings.filterwarnings('ignore')

class KaraokeScorer:
    """
    A comprehensive karaoke scoring system that analyzes pitch accuracy.
    Includes vocal separation and noise filtering for improved accuracy.
    """

    def __init__(self, original_path, karaoke_path, enable_vocal_separation=True, enable_noise_reduction=True, quick_mode=False):
        """
        Initialize the scorer with audio file paths.

        Parameters:
        -----------
        original_path : str
            Path to the original song file
        karaoke_path : str
            Path to the karaoke performance file
        enable_vocal_separation : bool, optional
            Enable vocal separation to isolate vocals from instrumentals (default: True)
        enable_noise_reduction : bool, optional
            Enable noise reduction filtering (default: True)
        quick_mode : bool, optional
            Enable quick mode for faster processing with slightly reduced accuracy (default: False)
        """
        self.original_path = original_path
        self.karaoke_path = karaoke_path
        self.quick_mode = quick_mode

        # Sample rate: Lower for quick mode for faster processing
        self.sample_rate = 16000 if quick_mode else 22050

        # Preprocessing settings
        self.enable_vocal_separation = enable_vocal_separation
        self.enable_noise_reduction = enable_noise_reduction

        # HPSS margin: Less aggressive in quick mode for faster processing
        self.hpss_margin = 2.0 if quick_mode else 3.0

        # Pitch detection parameters
        self.hop_length = 1024 if quick_mode else 512  # Larger hop = fewer frames = faster
        self.frame_length = 4096 if quick_mode else 2048

        # Check for optional advanced vocal separation libraries
        self.has_spleeter = self._check_spleeter()

    def _check_spleeter(self):
        """Check if Spleeter is available for advanced vocal separation"""
        try:
            import spleeter
            return True
        except ImportError:
            return False

    def separate_vocals(self, y, sr):
        """
        Separate vocals from instrumental using Harmonic-Percussive Source Separation (HPSS)

        This technique separates audio into:
        - Harmonic component: Sustained tones (vocals, melodic instruments)
        - Percussive component: Transient sounds (drums, beats)

        For vocals, we primarily want the harmonic component.

        Parameters:
        -----------
        y : np.array
            Audio time series
        sr : int
            Sample rate

        Returns:
        --------
        vocals : np.array
            Isolated vocal/harmonic audio
        """
        print("  🎤 Separating vocals from instrumentals...")

        # Use HPSS to separate harmonics (vocals/melodic) from percussion
        y_harmonic, y_percussive = librosa.effects.hpss(y, margin=self.hpss_margin)

        # Further enhance vocals by focusing on the vocal frequency range
        # Apply a band-pass filter to focus on vocal frequencies (80 Hz - 1000 Hz core range)
        # This helps remove very low bass and very high frequencies
        stft = librosa.stft(y_harmonic)
        freqs = librosa.fft_frequencies(sr=sr)

        # Create a mask emphasizing vocal frequencies
        vocal_freq_min = 80   # Lowest fundamental frequency for vocals
        vocal_freq_max = 3000 # Upper range including harmonics

        freq_mask = (freqs >= vocal_freq_min) & (freqs <= vocal_freq_max)
        freq_mask = freq_mask[:, np.newaxis]  # Reshape for broadcasting

        # Apply frequency mask
        stft_vocal = stft * freq_mask

        # Convert back to time domain
        vocals = librosa.istft(stft_vocal)

        # Ensure same length as original
        if len(vocals) < len(y):
            vocals = np.pad(vocals, (0, len(y) - len(vocals)))
        elif len(vocals) > len(y):
            vocals = vocals[:len(y)]

        print(f"  ✓ Vocal separation complete")
        return vocals

    def reduce_noise(self, y, sr):
        """
        Reduce background noise using spectral gating

        This technique:
        1. Estimates noise profile from quiet sections
        2. Removes frequencies that match the noise profile
        3. Preserves the vocal signal

        Parameters:
        -----------
        y : np.array
            Audio time series
        sr : int
            Sample rate

        Returns:
        --------
        y_clean : np.array
            Noise-reduced audio
        """
        print("  🔇 Reducing background noise...")

        # Compute Short-Time Fourier Transform (STFT)
        stft = librosa.stft(y)
        magnitude, phase = np.abs(stft), np.angle(stft)

        # Estimate noise floor from quietest 10% of frames
        frame_energy = np.sum(magnitude ** 2, axis=0)
        noise_threshold = np.percentile(frame_energy, 10)
        noise_frames = frame_energy < noise_threshold

        # Estimate noise profile from quiet frames
        if np.sum(noise_frames) > 0:
            noise_profile = np.median(magnitude[:, noise_frames], axis=1, keepdims=True)
        else:
            # If no quiet frames, use minimum across all frames
            noise_profile = np.min(magnitude, axis=1, keepdims=True)

        # Apply spectral gating
        # Reduce magnitude where it's close to noise profile
        noise_gate_factor = 2.0  # Multiplicative factor for noise threshold
        mask = magnitude > (noise_profile * noise_gate_factor)

        # Soft masking for smoother transitions
        soft_mask = np.clip(magnitude / (noise_profile * noise_gate_factor + 1e-8), 0, 1) ** 2

        # Apply mask
        magnitude_clean = magnitude * soft_mask

        # Reconstruct audio
        stft_clean = magnitude_clean * np.exp(1j * phase)
        y_clean = librosa.istft(stft_clean)

        # Ensure same length
        if len(y_clean) < len(y):
            y_clean = np.pad(y_clean, (0, len(y) - len(y_clean)))
        elif len(y_clean) > len(y):
            y_clean = y_clean[:len(y)]

        print(f"  ✓ Noise reduction complete")
        return y_clean

    def load_audio(self, file_path):
        """
        STEP 1: Load audio file and apply preprocessing

        What happens here:
        - Loads the audio file
        - Converts to mono (single channel) if stereo
        - Resamples to our standard sample rate (22050 Hz)
        - [Optional] Separates vocals from instrumentals
        - [Optional] Reduces background noise

        Returns:
        --------
        y : np.array
            Audio time series (amplitude values), preprocessed
        sr : int
            Sample rate (samples per second)
        """
        print(f"Loading: {file_path}")
        y, sr = librosa.load(file_path, sr=self.sample_rate, mono=True)
        duration = len(y) / sr
        print(f"  Duration: {duration:.2f} seconds")
        print(f"  Sample rate: {sr} Hz")

        # Apply preprocessing if enabled
        original_y = y.copy()

        if self.enable_vocal_separation:
            y = self.separate_vocals(y, sr)

        if self.enable_noise_reduction:
            y = self.reduce_noise(y, sr)

        if self.enable_vocal_separation or self.enable_noise_reduction:
            # Calculate signal quality improvement
            orig_rms = np.sqrt(np.mean(original_y ** 2))
            processed_rms = np.sqrt(np.mean(y ** 2))
            print(f"  📊 Signal processing: RMS {orig_rms:.4f} → {processed_rms:.4f}")

        return y, sr

    def extract_pitch(self, y, sr):
        """
        STEP 2: Extract pitch (fundamental frequency) from audio

        This is the CORE of pitch detection. Here's what happens:

        1. We use the 'pyin' algorithm (Probabilistic YIN)
           - YIN is a well-known pitch detection algorithm
           - It finds the fundamental frequency (F0) in each time frame

        2. Parameters explained:
           - fmin=65 Hz: Lowest pitch to detect (about C2, low male voice)
           - fmax=2093 Hz: Highest pitch to detect (about C7, high soprano)
           - frame_length=2048: Window size for analysis
           - hop_length=512: How much we slide the window (smaller = more detail)

        3. The algorithm returns:
           - f0: Fundamental frequency in Hz for each time frame
           - voiced_flag: Whether voice is present (True/False)
           - voiced_probs: Confidence that voice is present (0-1)

        Returns:
        --------
        f0 : np.array
            Pitch values in Hz for each time frame
        times : np.array
            Time stamps for each pitch measurement
        voiced_mask : np.array
            Boolean array indicating where voice is detected
        """
        print("Extracting pitch...")

        # Use pyin for pitch detection
        f0, voiced_flag, voiced_probs = librosa.pyin(
            y,
            fmin=65,      # Minimum frequency (C2)
            fmax=2093,    # Maximum frequency (C7)
            sr=sr,
            frame_length=self.frame_length,
            hop_length=self.hop_length
        )

        # Create time array for each pitch measurement
        times = librosa.frames_to_time(
            np.arange(len(f0)),
            sr=sr,
            hop_length=self.hop_length
        )

        # Create a mask for voiced segments (where pitch is detected)
        voiced_mask = ~np.isnan(f0) & voiced_flag

        print(f"  Detected {np.sum(voiced_mask)} voiced frames out of {len(f0)}")
        print(f"  Pitch range: {np.nanmin(f0):.1f} Hz to {np.nanmax(f0):.1f} Hz")

        return f0, times, voiced_mask

    def convert_to_midi(self, f0):
        """
        STEP 3: Convert frequency (Hz) to MIDI note numbers

        Why MIDI notes?
        - MIDI notes are a logarithmic scale that matches human pitch perception
        - Easier to compare pitches (e.g., being 1 semitone off vs. 50 Hz off)

        Formula: MIDI = 69 + 12 * log2(f / 440)
        - 69 is the MIDI number for A4 (440 Hz)
        - Each semitone is 1 MIDI number apart
        - 12 semitones = 1 octave

        Example:
        - 440 Hz = MIDI 69 (A4)
        - 880 Hz = MIDI 81 (A5, one octave higher)
        - 220 Hz = MIDI 57 (A3, one octave lower)
        """
        midi = np.full_like(f0, np.nan)
        valid = ~np.isnan(f0) & (f0 > 0)
        midi[valid] = 69 + 12 * np.log2(f0[valid] / 440.0)
        return midi

    def interpolate_nans(self, data):
        """
        Helper function to interpolate NaN values in pitch data

        Why we need this:
        - Pitch detection sometimes fails (silence, noise, etc.)
        - DTW can't handle NaN values
        - We interpolate missing values from nearby valid pitches
        """
        nans = np.isnan(data)
        if np.all(nans):
            return data  # All NaN, can't interpolate

        # Get indices of valid (non-NaN) data
        valid_indices = np.where(~nans)[0]
        valid_data = data[~nans]

        # Interpolate missing values
        if len(valid_indices) > 1:
            interpolator = interp1d(
                valid_indices, valid_data,
                kind='linear',
                fill_value='extrapolate',
                bounds_error=False
            )
            all_indices = np.arange(len(data))
            interpolated = interpolator(all_indices)
            return interpolated
        else:
            # Not enough valid data to interpolate
            return data

    def align_sequences(self, orig_times, orig_midi, kara_times, kara_midi):
        """
        STEP 4: Align the two audio sequences for comparison

        Approach: Time-based alignment with interpolation
        - Both songs should have similar timing (same song!)
        - We resample both to a common time grid
        - This is simpler and more robust than DTW for karaoke

        How it works:
        1. Find the overlapping time range
        2. Create a common time grid (every 0.05 seconds)
        3. Interpolate both pitch sequences to this grid
        4. Now they're aligned and directly comparable!

        Returns:
        --------
        aligned_orig_midi : np.array
            Original MIDI values on common time grid
        aligned_kara_midi : np.array
            Karaoke MIDI values on common time grid
        common_times : np.array
            Common time stamps for comparison
        """
        print("\nAligning sequences using time-based interpolation...")

        # Find overlapping time range
        time_start = max(orig_times[0], kara_times[0])
        time_end = min(orig_times[-1], kara_times[-1])

        # Create common time grid (coarser in quick mode for faster processing)
        time_step = 0.1 if self.quick_mode else 0.05  # 100ms vs 50ms
        common_times = np.arange(time_start, time_end, time_step)

        print(f"  Time range: {time_start:.2f}s to {time_end:.2f}s")
        print(f"  Creating {len(common_times)} time points")

        # Interpolate original pitch to common time grid
        # We'll use the last valid value for NaN regions
        orig_midi_clean = orig_midi.copy()
        orig_valid_mask = ~np.isnan(orig_midi_clean)

        if np.any(orig_valid_mask):
            # Forward fill NaN values with last valid value
            last_valid = None
            for i in range(len(orig_midi_clean)):
                if orig_valid_mask[i]:
                    last_valid = orig_midi_clean[i]
                elif last_valid is not None:
                    orig_midi_clean[i] = last_valid

            # Backward fill any remaining NaN at the start
            first_valid = None
            for i in range(len(orig_midi_clean)-1, -1, -1):
                if orig_valid_mask[i]:
                    first_valid = orig_midi_clean[i]
                elif first_valid is not None:
                    orig_midi_clean[i] = first_valid

        # Same for karaoke
        kara_midi_clean = kara_midi.copy()
        kara_valid_mask = ~np.isnan(kara_midi_clean)

        if np.any(kara_valid_mask):
            last_valid = None
            for i in range(len(kara_midi_clean)):
                if kara_valid_mask[i]:
                    last_valid = kara_midi_clean[i]
                elif last_valid is not None:
                    kara_midi_clean[i] = last_valid

            first_valid = None
            for i in range(len(kara_midi_clean)-1, -1, -1):
                if kara_valid_mask[i]:
                    first_valid = kara_midi_clean[i]
                elif first_valid is not None:
                    kara_midi_clean[i] = first_valid

        # Now interpolate to common time grid
        try:
            # Interpolate original
            orig_interp = interp1d(
                orig_times, orig_midi_clean,
                kind='linear',
                bounds_error=False,
                fill_value=np.nan
            )
            aligned_orig_midi = orig_interp(common_times)

            # Interpolate karaoke
            kara_interp = interp1d(
                kara_times, kara_midi_clean,
                kind='linear',
                bounds_error=False,
                fill_value=np.nan
            )
            aligned_kara_midi = kara_interp(common_times)

            # Mark as NaN where original data was NaN
            orig_voiced_interp = interp1d(
                orig_times, orig_valid_mask.astype(float),
                kind='nearest',
                bounds_error=False,
                fill_value=0
            )
            kara_voiced_interp = interp1d(
                kara_times, kara_valid_mask.astype(float),
                kind='nearest',
                bounds_error=False,
                fill_value=0
            )

            orig_voiced_aligned = orig_voiced_interp(common_times) > 0.5
            kara_voiced_aligned = kara_voiced_interp(common_times) > 0.5

            # Set to NaN where voice wasn't detected in original data
            aligned_orig_midi[~orig_voiced_aligned] = np.nan
            aligned_kara_midi[~kara_voiced_aligned] = np.nan

            valid_comparison = ~np.isnan(aligned_orig_midi) & ~np.isnan(aligned_kara_midi)
            print(f"  Valid comparison points: {np.sum(valid_comparison)}")

            return aligned_orig_midi, aligned_kara_midi, common_times

        except Exception as e:
            print(f"  Error during interpolation: {e}")
            return np.array([]), np.array([]), np.array([])

    def calculate_scores(self, orig_midi, kara_midi, mode='relative'):
        """
        STEP 5: Calculate scoring metrics

        We use multiple metrics to evaluate performance:

        1. Pitch Accuracy (%)
           - What percentage of notes are within ±0.5 semitones?
           - 0.5 semitones = "close enough" threshold
           - Most humans can't hear differences smaller than this

        2. Average Pitch Error (semitones)
           - How far off are you on average?
           - Signed value: positive = singing sharp, negative = flat

        3. Absolute Pitch Error (semitones)
           - Average of absolute differences (ignores direction)
           - Better measure of overall accuracy

        4. Correlation Coefficient
           - How well does your melody contour match? (0 to 1)
           - 1.0 = perfect match, 0 = no relationship
           - Measures if you follow the melody shape correctly

        5. Root Mean Square Error (RMSE)
           - Overall error metric in semitones
           - Penalizes large errors more than small ones

        Parameters:
        -----------
        orig_midi : np.array
            Original MIDI values
        kara_midi : np.array
            Karaoke MIDI values
        mode : str
            'absolute' - Traditional scoring with octave penalties
            'relative' - Relative pitch tracking, focuses on melodic contour (DEFAULT)

        Returns:
        --------
        scores : dict
            Dictionary containing all calculated metrics
        """
        print(f"\nCalculating scores (mode: {mode})...")

        # Only compare where both have valid pitches
        valid_mask = ~np.isnan(orig_midi) & ~np.isnan(kara_midi)
        orig_valid = orig_midi[valid_mask]
        kara_valid = kara_midi[valid_mask]

        if len(orig_valid) == 0:
            print("  WARNING: No valid comparison points!")
            return None

        if mode == 'relative':
            return self._calculate_relative_scores(orig_valid, kara_valid)
        else:
            return self._calculate_absolute_scores(orig_valid, kara_valid)

    def _calculate_absolute_scores(self, orig_valid, kara_valid):
        """
        Traditional absolute pitch scoring (with octave penalties)
        """
        # Calculate pitch difference (error)
        pitch_diff = kara_valid - orig_valid

        # Metric 1: Pitch Accuracy (within 0.5 semitones)
        threshold = 0.5  # semitones
        accurate_notes = np.abs(pitch_diff) <= threshold
        accuracy_percent = 100 * np.mean(accurate_notes)

        # Metric 2: Average Pitch Error (signed)
        avg_error = np.mean(pitch_diff)

        # Metric 3: Absolute Pitch Error
        abs_error = np.mean(np.abs(pitch_diff))

        # Metric 4: Correlation
        if len(orig_valid) > 1:
            correlation, _ = pearsonr(orig_valid, kara_valid)
        else:
            correlation = 0.0

        # Metric 5: Root Mean Square Error
        rmse = np.sqrt(np.mean(pitch_diff ** 2))

        # Calculate overall score (0-100)
        # Weighted combination of metrics
        overall_score = (
            0.5 * accuracy_percent +           # 50% weight on accuracy
            0.3 * (100 * max(0, correlation)) +  # 30% weight on correlation
            0.2 * (100 * max(0, 1 - abs_error/5))  # 20% weight on error (normalized)
        )

        scores = {
            'mode': 'absolute',
            'accuracy_percent': accuracy_percent,
            'avg_error_semitones': avg_error,
            'abs_error_semitones': abs_error,
            'correlation': correlation,
            'rmse_semitones': rmse,
            'overall_score': overall_score,
            'total_compared_frames': len(orig_valid)
        }

        return scores

    def _calculate_relative_scores(self, orig_valid, kara_valid):
        """
        Relative pitch scoring - focuses on melodic contour, removes octave penalties

        This method evaluates how well the user follows the pitch changes and melodic
        shape rather than hitting exact notes. Perfect for users with different vocal
        ranges who can't hit the same octave as the original singer.

        Key differences from absolute scoring:
        1. Octave differences are removed/normalized
        2. Focus on pitch intervals (changes) rather than absolute pitches
        3. Direction matching (going up/down with the melody)
        4. Contour correlation on the melody shape
        """
        print("  Using RELATIVE pitch tracking (octave-independent)")

        # Step 1: Remove octave differences by finding the median offset
        # This shifts the user's pitch to be in a similar octave range as the original
        raw_diff = kara_valid - orig_valid
        median_offset = np.median(raw_diff)

        # Normalize to nearest octave (12 semitones = 1 octave)
        octave_offset = np.round(median_offset / 12.0) * 12
        kara_normalized = kara_valid - octave_offset

        print(f"  Detected octave offset: {octave_offset/12:.1f} octaves ({octave_offset:.1f} semitones)")

        # Step 2: Calculate pitch intervals (changes between consecutive notes)
        # This captures the melodic contour - how the pitch moves
        orig_intervals = np.diff(orig_valid)
        kara_intervals = np.diff(kara_normalized)

        # Step 3: Direction matching - does user go up when original goes up?
        # Sign of interval: positive = going up, negative = going down, ~0 = staying same
        direction_threshold = 0.3  # semitones - ignore tiny movements

        orig_direction = np.sign(orig_intervals)
        kara_direction = np.sign(kara_intervals)

        # Only consider significant movements
        significant_movements = np.abs(orig_intervals) > direction_threshold

        if np.sum(significant_movements) > 0:
            direction_matches = orig_direction[significant_movements] == kara_direction[significant_movements]
            direction_accuracy = 100 * np.mean(direction_matches)
        else:
            direction_accuracy = 100.0  # No significant movements to judge

        # Step 4: Interval correlation - how similar are the pitch changes?
        if len(orig_intervals) > 1:
            interval_correlation, _ = pearsonr(orig_intervals, kara_intervals)
        else:
            interval_correlation = 0.0

        # Step 5: Normalized pitch accuracy (after removing octave offset)
        pitch_diff_normalized = kara_normalized - orig_valid
        threshold = 0.5  # semitones
        accurate_notes = np.abs(pitch_diff_normalized) <= threshold
        accuracy_percent = 100 * np.mean(accurate_notes)

        # Step 6: Average error after normalization
        avg_error = np.mean(pitch_diff_normalized)
        abs_error = np.mean(np.abs(pitch_diff_normalized))

        # Step 7: Interval matching accuracy
        # How close are the interval sizes? (regardless of exact pitch)
        interval_diff = np.abs(kara_intervals - orig_intervals)
        interval_accuracy = 100 * np.mean(interval_diff <= 1.0)  # Within 1 semitone

        # Step 8: Overall contour correlation (on normalized pitches)
        if len(orig_valid) > 1:
            contour_correlation, _ = pearsonr(orig_valid, kara_normalized)
        else:
            contour_correlation = 0.0

        # Step 9: Calculate overall score for relative mode
        # Emphasize direction matching and interval correlation over absolute accuracy
        overall_score = (
            0.35 * direction_accuracy +                    # 35% - Following melodic direction
            0.25 * (100 * max(0, interval_correlation)) +  # 25% - Interval similarity
            0.20 * interval_accuracy +                      # 20% - Interval size matching
            0.15 * accuracy_percent +                       # 15% - Note accuracy (less weight)
            0.05 * (100 * max(0, contour_correlation))     # 5% - Overall contour
        )

        scores = {
            'mode': 'relative',
            'overall_score': overall_score,
            'direction_accuracy': direction_accuracy,
            'interval_correlation': interval_correlation,
            'interval_accuracy': interval_accuracy,
            'accuracy_percent': accuracy_percent,
            'avg_error_semitones': avg_error,
            'abs_error_semitones': abs_error,
            'contour_correlation': contour_correlation,
            'octave_offset': octave_offset / 12.0,  # in octaves
            'total_compared_frames': len(orig_valid),
            'significant_movements': int(np.sum(significant_movements))
        }

        return scores

    def plot_comparison(self, orig_times, orig_midi, kara_times, kara_midi,
                       aligned_orig, aligned_kara, aligned_times, scores):
        """
        STEP 6: Visualize the comparison

        Creates a comprehensive visualization with:
        1. Pitch over time for both versions
        2. Difference plot (error over time)
        3. Score summary
        """
        fig, axes = plt.subplots(3, 1, figsize=(14, 10))

        # Plot 1: Both pitch contours
        ax1 = axes[0]
        ax1.plot(orig_times, orig_midi, 'b-', alpha=0.7, linewidth=2, label='Original')
        ax1.plot(kara_times, kara_midi, 'r-', alpha=0.7, linewidth=2, label='Karaoke')
        ax1.set_ylabel('MIDI Note Number', fontsize=12)
        ax1.set_title('Pitch Comparison: Original vs Karaoke', fontsize=14, fontweight='bold')
        ax1.legend(fontsize=11)
        ax1.grid(True, alpha=0.3)

        # Add note names on y-axis
        note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        midi_min, midi_max = ax1.get_ylim()
        midi_ticks = range(int(midi_min), int(midi_max) + 1, 12)
        ax1.set_yticks(midi_ticks)

        # Plot 2: Aligned comparison
        ax2 = axes[1]
        ax2.plot(aligned_times, aligned_orig, 'b-', alpha=0.7, linewidth=2, label='Original (aligned)')
        ax2.plot(aligned_times, aligned_kara, 'r-', alpha=0.7, linewidth=2, label='Karaoke (aligned)')
        ax2.set_ylabel('MIDI Note Number', fontsize=12)
        ax2.set_title('Aligned Pitch Comparison', fontsize=14, fontweight='bold')
        ax2.legend(fontsize=11)
        ax2.grid(True, alpha=0.3)

        # Plot 3: Pitch difference
        ax3 = axes[2]
        pitch_diff = aligned_kara - aligned_orig
        ax3.plot(aligned_times, pitch_diff, 'purple', linewidth=1.5, alpha=0.7)
        ax3.axhline(y=0, color='black', linestyle='--', linewidth=1)
        ax3.fill_between(aligned_times, 0, pitch_diff,
                         where=(pitch_diff >= 0), alpha=0.3, color='red', label='Sharp')
        ax3.fill_between(aligned_times, 0, pitch_diff,
                         where=(pitch_diff < 0), alpha=0.3, color='blue', label='Flat')
        ax3.set_xlabel('Time (seconds)', fontsize=12)
        ax3.set_ylabel('Pitch Difference (semitones)', fontsize=12)
        ax3.set_title('Pitch Accuracy Over Time (Karaoke - Original)', fontsize=14, fontweight='bold')
        ax3.legend(fontsize=11)
        ax3.grid(True, alpha=0.3)

        plt.tight_layout()

        # Add score summary as text
        if scores:
            mode = scores.get('mode', 'absolute')

            if mode == 'relative':
                score_text = f"""
                KARAOKE SCORE SUMMARY (RELATIVE MODE - Octave Independent)
                {'='*60}
                Overall Score: {scores['overall_score']:.1f}/100

                🎵 MELODIC CONTOUR ANALYSIS:
                Direction Accuracy: {scores['direction_accuracy']:.1f}%
                (going up/down with the melody)

                Interval Correlation: {scores['interval_correlation']:.3f}
                (similarity of pitch changes)

                Interval Accuracy: {scores['interval_accuracy']:.1f}%
                (matching interval sizes within 1 semitone)

                📊 PITCH DETAILS:
                Pitch Accuracy: {scores['accuracy_percent']:.1f}%
                (within ±0.5 semitones after octave adjustment)

                Octave Offset: {scores['octave_offset']:+.1f} octaves
                (your vocal range vs. original)

                Average Error: {scores['avg_error_semitones']:+.2f} semitones
                {'(singing sharp)' if scores['avg_error_semitones'] > 0 else '(singing flat)' if scores['avg_error_semitones'] < 0 else '(perfect!)'}

                Contour Correlation: {scores['contour_correlation']:.3f}
                (overall melody shape match)

                Significant Melodic Movements: {scores['significant_movements']}
                Frames Compared: {scores['total_compared_frames']}
                """
            else:
                score_text = f"""
                KARAOKE SCORE SUMMARY (ABSOLUTE MODE - Traditional)
                {'='*60}
                Overall Score: {scores['overall_score']:.1f}/100

                Pitch Accuracy: {scores['accuracy_percent']:.1f}%
                (within ±0.5 semitones)

                Average Error: {scores['avg_error_semitones']:+.2f} semitones
                {'(singing sharp)' if scores['avg_error_semitones'] > 0 else '(singing flat)' if scores['avg_error_semitones'] < 0 else '(perfect!)'}

                Absolute Error: {scores['abs_error_semitones']:.2f} semitones

                Correlation: {scores['correlation']:.3f}
                (melody contour match)

                RMSE: {scores['rmse_semitones']:.2f} semitones

                Frames Compared: {scores['total_compared_frames']}
                """
            print(score_text)

        return fig

    def run_analysis(self, mode='relative'):
        """
        MAIN WORKFLOW: Run the complete karaoke scoring analysis

        This orchestrates all the steps:
        1. Load both audio files (in parallel for speed)
        2. Extract pitches from both
        3. Convert to MIDI notes
        4. Align the sequences
        5. Calculate scores
        6. Visualize results

        Parameters:
        -----------
        mode : str
            'relative' (default) - Octave-independent, focuses on melodic contour
            'absolute' - Traditional scoring with octave penalties
        """
        print("="*60)
        print("KARAOKE SCORING SYSTEM")
        print(f"Scoring Mode: {mode.upper()}")
        if self.quick_mode:
            print("⚡ Quick Mode: ON (faster processing, slightly reduced accuracy)")
        print("="*60)

        # Step 1: Load audio files in parallel for faster processing
        print("\n[1/6] Loading audio files in parallel...")
        with ThreadPoolExecutor(max_workers=2) as executor:
            future_orig = executor.submit(self.load_audio, self.original_path)
            future_kara = executor.submit(self.load_audio, self.karaoke_path)

            orig_y, orig_sr = future_orig.result()
            kara_y, kara_sr = future_kara.result()

        # Step 2: Extract pitch from both files (could also parallelize, but pitch extraction is CPU-heavy)
        print("\n[2/6] Extracting pitch from original...")
        orig_f0, orig_times, orig_voiced = self.extract_pitch(orig_y, orig_sr)

        print("\n[3/6] Extracting pitch from karaoke...")
        kara_f0, kara_times, kara_voiced = self.extract_pitch(kara_y, kara_sr)

        # Step 3: Convert to MIDI
        print("\n[4/6] Converting to MIDI notes...")
        orig_midi = self.convert_to_midi(orig_f0)
        kara_midi = self.convert_to_midi(kara_f0)

        # Step 4: Align sequences
        print("\n[5/6] Aligning sequences...")
        aligned_orig, aligned_kara, aligned_times = self.align_sequences(
            orig_times, orig_midi, kara_times, kara_midi
        )

        # Step 5: Calculate scores
        print("\n[6/6] Calculating scores...")
        scores = self.calculate_scores(aligned_orig, aligned_kara, mode=mode)

        # Step 6: Plot results
        if scores:
            fig = self.plot_comparison(
                orig_times, orig_midi,
                kara_times, kara_midi,
                aligned_orig, aligned_kara, aligned_times,
                scores
            )

            return scores, fig
        else:
            print("Unable to calculate scores - insufficient valid data")
            return None, None
