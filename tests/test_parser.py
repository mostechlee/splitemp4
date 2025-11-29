import unittest
import sys
import os

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Mock librosa and scipy to avoid import errors if they are not installed
from unittest.mock import MagicMock
sys.modules['librosa'] = MagicMock()
sys.modules['scipy'] = MagicMock()
sys.modules['scipy.signal'] = MagicMock()

from src.audio_processor import AudioProcessor

class TestParser(unittest.TestCase):
    def setUp(self):
        self.processor = AudioProcessor()

    def test_parse_filename(self):
        self.assertEqual(self.processor.parse_filename("01. Wind of Ohori Park.mp3"), "Wind of Ohori Park")
        self.assertEqual(self.processor.parse_filename("02 Morning on Haruyoshi Street.wav"), "Morning on Haruyoshi Street")
        self.assertEqual(self.processor.parse_filename("03. Letter in the Night Wind.mp3"), "Letter in the Night Wind")
        self.assertEqual(self.processor.parse_filename("10. Akasaka.flac"), "Akasaka")
        self.assertEqual(self.processor.parse_filename("NoNumberTitle.mp3"), "NoNumberTitle")
        # New cases requested by user
        self.assertEqual(self.processor.parse_filename("1.곡제목.wav"), "곡제목")
        self.assertEqual(self.processor.parse_filename("2.곡제목2.wav"), "곡제목2")
        self.assertEqual(self.processor.parse_filename("01-MySong.mp3"), "MySong")

if __name__ == '__main__':
    unittest.main()
