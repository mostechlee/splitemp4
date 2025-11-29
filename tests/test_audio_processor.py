import unittest
import numpy as np
import sys
import os

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.audio_processor import AudioProcessor

class TestAudioProcessor(unittest.TestCase):
    def setUp(self):
        self.processor = AudioProcessor()
        self.sr = 22050

    def test_find_offset(self):
        # Create a synthetic full audio signal (random noise)
        duration_full = 10  # seconds
        full_audio = np.random.randn(duration_full * self.sr)
        
        # Create a track that is a segment of the full audio
        start_time = 3.5 # seconds
        duration_track = 2 # seconds
        start_index = int(start_time * self.sr)
        end_index = start_index + int(duration_track * self.sr)
        
        track_audio = full_audio[start_index:end_index]
        
        # Add some noise to the track to make it realistic
        track_audio += np.random.normal(0, 0.1, track_audio.shape)
        
        # Find offset
        offset = self.processor.find_offset(full_audio, track_audio)
        
        print(f"Expected: {start_time}, Found: {offset}")
        self.assertAlmostEqual(offset, start_time, places=1)

    def test_parse_filename(self):
        self.assertEqual(self.processor.parse_filename("01. My Song.mp3"), "My Song")
        self.assertEqual(self.processor.parse_filename("02 My Song 2.wav"), "My Song 2")
        self.assertEqual(self.processor.parse_filename("Just Title.m4a"), "Just Title")
        self.assertEqual(self.processor.parse_filename("100. Another One.flac"), "Another One")

if __name__ == '__main__':
    unittest.main()
