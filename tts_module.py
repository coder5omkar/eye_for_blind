import pygame
from gtts import gTTS
import tempfile
import os
import threading
import time

class TextToSpeechEngine:
    def __init__(self):
        pygame.mixer.init()
        self.is_playing = False
        self.current_file = None
        
    def text_to_speech(self, text, language='en', slow=False, blocking=True):
        """
        Convert text to speech
        
        Args:
            text: Text to convert
            language: Language code ('en', 'es', 'fr', etc.)
            slow: Slow speech for better clarity
            blocking: Wait for speech to finish
        """
        try:
            # Stop any currently playing speech
            self.stop_speech()
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp_file:
                # Generate speech
                tts = gTTS(text=text, lang=language, slow=slow)
                tts.save(tmp_file.name)
                self.current_file = tmp_file.name
            
            # Play audio
            if blocking:
                self._play_blocking()
            else:
                self._play_non_blocking()
                
            return True
            
        except Exception as e:
            print(f"TTS Error: {e}")
            return False
    
    def _play_blocking(self):
        """Play audio and wait for completion"""
        try:
            self.is_playing = True
            pygame.mixer.music.load(self.current_file)
            pygame.mixer.music.play()
            
            # Wait for playback to complete
            while pygame.mixer.music.get_busy():
                pygame.time.wait(100)
                
            self._cleanup()
            
        except Exception as e:
            print(f"Playback error: {e}")
            self._cleanup()
    
    def _play_non_blocking(self):
        """Play audio in separate thread"""
        def play_thread():
            self._play_blocking()
        
        thread = threading.Thread(target=play_thread)
        thread.daemon = True
        thread.start()
    
    def stop_speech(self):
        """Stop current speech playback"""
        try:
            pygame.mixer.music.stop()
            self._cleanup()
        except:
            pass
    
    def _cleanup(self):
        """Clean up temporary files"""
        self.is_playing = False
        if self.current_file and os.path.exists(self.current_file):
            try:
                os.unlink(self.current_file)
            except:
                pass
            self.current_file = None
    
    def get_supported_languages(self):
        """Get list of supported languages"""
        return {
            'en': 'English',
            'es': 'Spanish',
            'fr': 'French',
            'de': 'German',
            'it': 'Italian',
            'pt': 'Portuguese',
            'hi': 'Hindi',
            'zh': 'Chinese',
            'ja': 'Japanese',
            'ko': 'Korean'
        }