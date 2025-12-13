import numpy as np
import librosa
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
import soundfile as sf
from tqdm import tqdm
import time

class PitchDetector:
    """
    Comprehensive pitch detection system for musical audio analysis.
    Implements multiple algorithms: Autocorrelation, YIN, and HPS (Harmonic Product Spectrum)
    """
    
    def __init__(self, sample_rate=22050):
        self.sample_rate = sample_rate
        self.note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        
    def frequency_to_note(self, frequency):
        """Convert frequency to musical note name and octave"""
        if frequency <= 0:
            return "N/A", 0
        
        # A4 = 440 Hz is the reference
        a4_freq = 440.0
        a4_midi = 69
        
        # Calculate MIDI note number
        midi_note = 12 * np.log2(frequency / a4_freq) + a4_midi
        midi_note = round(midi_note)
        
        # Get note name and octave
        note_index = midi_note % 12
        octave = (midi_note // 12) - 1
        
        return self.note_names[note_index], octave
    
    def autocorrelation_pitch(self, audio_frame, min_freq=80, max_freq=800):
        """
        Detect pitch using autocorrelation method.
        Good for monophonic signals with clear periodicity.
        """
        # Calculate autocorrelation
        autocorr = np.correlate(audio_frame, audio_frame, mode='full')
        autocorr = autocorr[len(autocorr)//2:]
        
        # Find the range of lags corresponding to our frequency range
        min_lag = int(self.sample_rate / max_freq)
        max_lag = int(self.sample_rate / min_freq)
        
        # Find peaks in the valid lag range
        autocorr_range = autocorr[min_lag:max_lag]
        if len(autocorr_range) == 0:
            return 0
        
        # Find the lag with maximum correlation
        peak_lag = np.argmax(autocorr_range) + min_lag
        
        # Convert lag to frequency
        if peak_lag > 0:
            frequency = self.sample_rate / peak_lag
            return frequency
        return 0
    
    def yin_pitch(self, audio_frame, min_freq=80, max_freq=800, threshold=0.1):
        """
        YIN algorithm for pitch detection.
        More robust than autocorrelation, especially for complex signals.
        
        Based on: "YIN, a fundamental frequency estimator for speech and music"
        by Alain de Cheveigné and Hideki Kawahara
        """
        tau_min = int(self.sample_rate / max_freq)
        tau_max = int(self.sample_rate / min_freq)
        
        # Step 1: Calculate difference function
        diff = np.zeros(tau_max)
        for tau in range(1, tau_max):
            for j in range(len(audio_frame) - tau_max):
                diff[tau] += (audio_frame[j] - audio_frame[j + tau]) ** 2
        
        # Step 2: Cumulative mean normalized difference function
        cmndf = np.zeros(tau_max)
        cmndf[0] = 1
        
        running_sum = 0
        for tau in range(1, tau_max):
            running_sum += diff[tau]
            if running_sum == 0:
                cmndf[tau] = 1
            else:
                cmndf[tau] = diff[tau] / (running_sum / tau)
        
        # Step 3: Absolute threshold
        tau = tau_min
        while tau < tau_max:
            if cmndf[tau] < threshold:
                while tau + 1 < tau_max and cmndf[tau + 1] < cmndf[tau]:
                    tau += 1
                frequency = self.sample_rate / tau
                return frequency
            tau += 1
        
        return 0
    
    def hps_pitch(self, audio_frame, min_freq=80, max_freq=800, harmonics=5):
        """
        Harmonic Product Spectrum method.
        Works well for signals with strong harmonic structure.
        """
        # Compute FFT
        spectrum = np.abs(np.fft.rfft(audio_frame))
        freq_bins = np.fft.rfftfreq(len(audio_frame), 1/self.sample_rate)
        
        # Find frequency range indices
        min_idx = np.argmax(freq_bins >= min_freq)
        max_idx = np.argmax(freq_bins >= max_freq)
        
        # Initialize HPS with the spectrum
        hps = spectrum.copy()
        
        # Multiply downsampled spectra
        for h in range(2, harmonics + 1):
            decimated = spectrum[::h]
            min_len = min(len(hps), len(decimated))
            hps[:min_len] *= decimated[:min_len]
        
        # Find peak in valid range
        hps_range = hps[min_idx:max_idx]
        if len(hps_range) == 0:
            return 0
        
        peak_idx = np.argmax(hps_range) + min_idx
        frequency = freq_bins[peak_idx]
        
        return frequency
    
    def detect_pitch_in_song(self, audio_path, method='yin', 
                            frame_length=2048, hop_length=512,
                            min_freq=80, max_freq=800, show_progress=True):
        """
        Detect pitch throughout an entire song.
        
        Parameters:
        - audio_path: path to audio file
        - method: 'autocorr', 'yin', or 'hps'
        - frame_length: size of analysis window (samples)
        - hop_length: number of samples between successive frames
        - min_freq: minimum frequency to detect (Hz)
        - max_freq: maximum frequency to detect (Hz)
        - show_progress: whether to show progress bar (default: True)
        
        Returns:
        - times: time points for each analysis frame
        - frequencies: detected frequencies
        - notes: corresponding musical notes
        """
        # Load audio file with progress
        if show_progress:
            print(f"Loading audio file: {audio_path}")
            print(f"Target sample rate: {self.sample_rate} Hz")
        
        start_load = time.time()
        audio, sr = librosa.load(audio_path, sr=self.sample_rate)
        load_time = time.time() - start_load
        
        audio_duration = len(audio) / self.sample_rate
        
        if show_progress:
            print(f"✓ Loaded in {load_time:.2f}s")
            print(f"  Duration: {audio_duration:.2f} seconds ({audio_duration/60:.2f} minutes)")
            print(f"  Samples: {len(audio):,}")
            print(f"\nStarting pitch detection using {method.upper()} algorithm...")
        
        # Select pitch detection method
        if method == 'autocorr':
            pitch_func = self.autocorrelation_pitch
        elif method == 'yin':
            pitch_func = self.yin_pitch
        elif method == 'hps':
            pitch_func = self.hps_pitch
        else:
            raise ValueError(f"Unknown method: {method}")
        
        # Analyze pitch frame by frame
        frequencies = []
        times = []
        notes = []
        
        num_frames = (len(audio) - frame_length) // hop_length + 1
        
        # Create progress bar with detailed info
        if show_progress:
            pbar = tqdm(total=num_frames, 
                       desc="Processing frames",
                       unit="frame",
                       bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]')
        
        detected_count = 0
        start_process = time.time()
        
        for i in range(num_frames):
            start = i * hop_length
            end = start + frame_length
            frame = audio[start:end]
            
            # Apply window to reduce spectral leakage
            window = np.hamming(len(frame))
            frame = frame * window
            
            # Detect pitch
            freq = pitch_func(frame, min_freq, max_freq)
            
            # Record results
            time_pos = start / self.sample_rate
            frequencies.append(freq)
            times.append(time_pos)
            
            if freq > 0:
                note_name, octave = self.frequency_to_note(freq)
                notes.append(f"{note_name}{octave}")
                detected_count += 1
            else:
                notes.append("N/A")
            
            # Update progress bar with current position info
            if show_progress:
                pbar.set_postfix({
                    'time': f'{time_pos:.1f}s',
                    'detected': f'{detected_count}/{i+1}'
                })
                pbar.update(1)
        
        if show_progress:
            pbar.close()
            process_time = time.time() - start_process
            
            print(f"\n✓ Processing complete!")
            print(f"  Total time: {process_time:.2f}s")
            print(f"  Processing speed: {audio_duration/process_time:.2f}x realtime")
            print(f"  Frames analyzed: {num_frames:,}")
            print(f"  Pitches detected: {detected_count:,} ({100*detected_count/num_frames:.1f}%)")
            
            # Show detected frequency range
            valid_freqs = [f for f in frequencies if f > 0]
            if valid_freqs:
                print(f"  Frequency range: {min(valid_freqs):.1f} - {max(valid_freqs):.1f} Hz")
        
        return np.array(times), np.array(frequencies), notes
    
    def plot_pitch_contour(self, times, frequencies, notes, 
                          title="Pitch Contour", sample_every=10):
        """Visualize detected pitches over time"""
        plt.figure(figsize=(14, 6))
        
        # Filter out zero frequencies for plotting
        valid_idx = frequencies > 0
        valid_times = times[valid_idx]
        valid_freqs = frequencies[valid_idx]
        
        # Plot frequency contour
        plt.subplot(2, 1, 1)
        plt.plot(times, frequencies, 'b-', alpha=0.6, linewidth=1)
        plt.xlabel('Time (s)')
        plt.ylabel('Frequency (Hz)')
        plt.title(title)
        plt.grid(True, alpha=0.3)
        plt.ylim(0, 1000)
        
        # Plot as MIDI notes
        plt.subplot(2, 1, 2)
        midi_notes = 12 * np.log2(valid_freqs / 440.0) + 69
        plt.plot(valid_times, midi_notes, 'r-', alpha=0.6, linewidth=1)
        plt.xlabel('Time (s)')
        plt.ylabel('MIDI Note Number')
        plt.title('Pitch in MIDI Note Scale')
        plt.grid(True, alpha=0.3)
        
        # Add note names
        if len(valid_times) > 0:
            step = max(1, len(valid_times) // sample_every)
            for i in range(0, len(valid_times), step):
                if i < len(notes):
                    plt.annotate(notes[i], 
                               (valid_times[i], midi_notes[i]),
                               fontsize=8, alpha=0.7)
        
        plt.tight_layout()
        return plt
    
    def get_predominant_pitches(self, frequencies, notes, top_n=10):
        """Get the most common pitches in the song"""
        # Filter valid frequencies
        valid_freqs = frequencies[frequencies > 0]
        valid_notes = [n for n, f in zip(notes, frequencies) if f > 0]
        
        if len(valid_notes) == 0:
            return []
        
        # Count note occurrences
        from collections import Counter
        note_counts = Counter(valid_notes)
        
        # Get top N most common
        predominant = note_counts.most_common(top_n)
        
        return predominant


def main():
    """Example usage"""
    # Initialize detector
    detector = PitchDetector(sample_rate=22050)
    
    # Path to your audio file
    audio_path = "your_song.wav"  # Replace with your audio file
    
    print("Analyzing audio file...")
    print(f"File: {audio_path}")
    print("=" * 60)
    
    # Try different methods
    methods = ['yin', 'autocorr', 'hps']
    
    for method in methods:
        print(f"\nUsing {method.upper()} method...")
        
        # Detect pitches
        times, frequencies, notes = detector.detect_pitch_in_song(
            audio_path, 
            method=method,
            frame_length=2048,
            hop_length=512
        )
        
        # Get predominant pitches
        predominant = detector.get_predominant_pitches(frequencies, notes, top_n=10)
        
        print(f"\nTop 10 most common pitches:")
        for i, (note, count) in enumerate(predominant, 1):
            percentage = (count / len(notes)) * 100
            print(f"{i}. {note}: {count} frames ({percentage:.1f}%)")
        
        # Plot results
        plt = detector.plot_pitch_contour(
            times, frequencies, notes,
            title=f"Pitch Detection - {method.upper()} Method"
        )
        plt.savefig(f'pitch_contour_{method}.png', dpi=150, bbox_inches='tight')
        print(f"\nSaved plot: pitch_contour_{method}.png")
        plt.close()
    
    print("\n" + "=" * 60)
    print("Analysis complete!")


if __name__ == "__main__":
    # Example: Analyze a simple test case first
    print("Pitch Detection System")
    print("=" * 60)
    
    # Generate a test signal (440 Hz = A4)
    detector = PitchDetector()
    duration = 2  # seconds
    t = np.linspace(0, duration, int(detector.sample_rate * duration))
    test_signal = 0.5 * np.sin(2 * np.pi * 440 * t)
    
    # Test with a single frame
    frame = test_signal[:2048]
    
    print("\nTesting with 440 Hz sine wave (A4):")
    print("-" * 60)
    
    # Test autocorrelation
    freq_autocorr = detector.autocorrelation_pitch(frame)
    note_autocorr, octave_autocorr = detector.frequency_to_note(freq_autocorr)
    print(f"Autocorrelation: {freq_autocorr:.2f} Hz → {note_autocorr}{octave_autocorr}")
    
    # Test YIN
    freq_yin = detector.yin_pitch(frame)
    note_yin, octave_yin = detector.frequency_to_note(freq_yin)
    print(f"YIN Algorithm:   {freq_yin:.2f} Hz → {note_yin}{octave_yin}")
    
    # Test HPS
    freq_hps = detector.hps_pitch(frame)
    note_hps, octave_hps = detector.frequency_to_note(freq_hps)
    print(f"HPS Method:      {freq_hps:.2f} Hz → {note_hps}{octave_hps}")
    
    print("\n" + "=" * 60)
    print("\nTo analyze your own audio file:")
    print("1. Replace 'your_song.wav' in the main() function")
    print("2. Uncomment the main() function call below")
    print("3. Run the script")
    print("\n# main()  # Uncomment this line to analyze your audio file")