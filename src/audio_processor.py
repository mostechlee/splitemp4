import os
import librosa
import numpy as np
from scipy import signal
import datetime

class AudioProcessor:
    def __init__(self, update_callback=None):
        self.update_callback = update_callback
        self.sr = 22050  # Sample rate for analysis (lower is faster)

    def log(self, message):
        if self.update_callback:
            self.update_callback(message)
        else:
            print(message)

    def load_audio(self, path, duration=None):
        """Load audio file. For large files, we might want to stream or load chunks, 
        but for this use case, loading resampled mono is usually fine."""
        try:
            y, sr = librosa.load(path, sr=self.sr, mono=True, duration=duration)
            return y
        except Exception as e:
            self.log(f"Error loading {path}: {e}")
            return None

    def find_offset(self, full_audio, track_audio):
        """Find the start time of track_audio within full_audio using cross-correlation."""
        # Normalize
        full_audio = (full_audio - np.mean(full_audio)) / (np.std(full_audio) + 1e-9)
        track_audio = (track_audio - np.mean(track_audio)) / (np.std(track_audio) + 1e-9)

        # Use only the first 60 seconds of the track for matching to speed up
        # If track is shorter than 60s, use all of it
        search_duration_samples = min(len(track_audio), 60 * self.sr)
        template = track_audio[:search_duration_samples]

        # Cross-correlation
        # mode='valid' returns output of length len(full) - len(template) + 1
        correlation = signal.correlate(full_audio, template, mode='valid', method='fft')
        
        # Find peak
        peak_index = np.argmax(correlation)
        
        # Convert to seconds
        offset_seconds = peak_index / self.sr
        
        return offset_seconds

    def format_time(self, seconds):
        """Format seconds to HH:MM:SS"""
        return str(datetime.timedelta(seconds=int(seconds))).zfill(8)

    def parse_filename(self, filename):
        """Extract title from filename.
        Supports:
        - "01. Title.mp3" -> "Title"
        - "1.Title.wav" -> "Title"
        - "02 Title.m4a" -> "Title"
        """
        import re
        base = os.path.splitext(filename)[0]
        # Match starting digits followed by dot/space/hyphen separators
        match = re.match(r'^\d+[.\s\-_]+(.*)$', base)
        if match:
            return match.group(1).strip()
        return base

    def process(self, mp4_path, tracks_dir):
        results = []
        
        self.log(f"Loading full video audio: {os.path.basename(mp4_path)}...")
        full_audio = self.load_audio(mp4_path)
        if full_audio is None:
            return "Failed to load MP4 audio."

        track_files = sorted([f for f in os.listdir(tracks_dir) if f.lower().endswith(('.mp3', '.wav', '.m4a', '.flac'))])
        
        if not track_files:
            return "No audio files found in the selected directory."

        timeline = []
        
        for i, track_file in enumerate(track_files):
            track_path = os.path.join(tracks_dir, track_file)
            title = self.parse_filename(track_file)
            
            self.log(f"Analyzing [{i+1}/{len(track_files)}] {title}...")
            
            # Load track audio (limit to 60s for loading speed, as we only use that much for matching anyway)
            track_audio = self.load_audio(track_path, duration=60)
            
            if track_audio is None:
                continue
                
            offset = self.find_offset(full_audio, track_audio)
            timestamp = self.format_time(offset)
            
            timeline.append((offset, f"{timestamp} {title}"))
            self.log(f"Found {title} at {timestamp}")

        # Sort by time just in case, though usually tracks are in order
        timeline.sort(key=lambda x: x[0])
        
        output_text = "🎵 Full Track Timeline\n\n" + "\n".join([t[1] for t in timeline])
        self.log("Done!")
        return output_text
