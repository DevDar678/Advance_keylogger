import time
import os
import struct
import wave
from datetime import datetime
import pyaudio
from config import AUDIO_DIR, AUDIO_CONFIG, EMAIL_CONFIG
from email_logger import EmailLogger

# Voice Recorder
class VoiceRecorder:
    def __init__(self, config, email_logger):
        self.config = config
        self.email_logger = email_logger
        self.audio = None
        self.is_recording = False
        self.frames = []
        self.recording_count = 0
        self.max_recordings = 100
        
    def setup_audio(self):
        """Initialize audio with proper error handling"""
        try:
            if self.audio:
                try:
                    self.audio.terminate()
                except:
                    pass
            
            self.audio = pyaudio.PyAudio()
            return True
        except Exception as e:
            print(f"Error initializing audio: {e}")
            return False
    
    def calculate_rms(self, data):
        """Calculate RMS of audio data for volume detection"""
        count = len(data) // 2
        format = "%dh" % count
        shorts = struct.unpack(format, data)
        sum_squares = 0.0
        
        for sample in shorts:
            n = sample * (1.0/32768)  # Normalize to [-1, 1]
            sum_squares += n * n
            
        rms = (sum_squares / count) ** 0.5
        return rms * 1000  # Scale for better sensitivity
    
    def record_audio(self):
        """Record audio when sound is detected above threshold"""
        if not self.setup_audio():
            time.sleep(10)
            return
            
        try:
            # Find the correct input device
            device_index = None
            for i in range(self.audio.get_device_count()):
                device_info = self.audio.get_device_info_by_index(i)
                if device_info['maxInputChannels'] > 0:  # This is an input device
                    device_index = i
                    print(f"Using audio device: {device_info['name']}")
                    break
            
            if device_index is None:
                print("No audio input device found")
                time.sleep(10)
                return
                
            stream = self.audio.open(
                format=self.config['format'],
                channels=self.config['channels'],
                rate=self.config['rate'],
                input=True,
                input_device_index=device_index,
                frames_per_buffer=self.config['chunk'],
                stream_callback=None
            )
            
            print("Voice recorder started. Waiting for audio input...")
            
            silence_start = None
            recording_start = time.time()
            self.is_recording = True
            self.frames = []
            
            while self.is_recording:
                try:
                    data = stream.read(self.config['chunk'], exception_on_overflow=False)
                    self.frames.append(data)
                    
                    # Check audio level using RMS
                    rms = self.calculate_rms(data)
                    
                    # If sound is detected
                    if rms > self.config['silence_threshold']:
                        silence_start = None
                    else:
                        # If silence begins
                        if silence_start is None:
                            silence_start = time.time()
                        # If silence continues for too long
                        elif time.time() - silence_start > self.config['silence_duration']:
                            break
                    
                    # Check if maximum duration reached
                    if time.time() - recording_start > self.config['max_duration']:
                        break
                except OSError as e:
                    if "Input overflowed" in str(e):
                        print("Audio buffer overflow, continuing...")
                        continue
                    else:
                        print(f"Error reading audio data: {e}")
                        break
                except Exception as e:
                    print(f"Unexpected error in audio recording: {e}")
                    break
                    
            self.is_recording = False
            
            try:
                stream.stop_stream()
                stream.close()
            except:
                pass
            
            # Save recording if we captured any audio
            if len(self.frames) > 0:
                self.save_recording()
                
        except Exception as e:
            print(f"Error in audio recording: {e}")
            # Try to reinitialize audio on error
            try:
                if self.audio:
                    self.audio.terminate()
                    self.audio = None
            except:
                pass
    
    def save_recording(self):
        """Save recorded audio to file"""
        try:
            if self.recording_count >= self.max_recordings:
                self.recording_count = 0
                
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(AUDIO_DIR, f"recording_{timestamp}_{self.recording_count:04d}.wav")
            
            wf = wave.open(filename, 'wb')
            wf.setnchannels(self.config['channels'])
            wf.setsampwidth(self.audio.get_sample_size(self.config['format']))
            wf.setframerate(self.config['rate'])
            wf.writeframes(b''.join(self.frames))
            wf.close()
            
            self.recording_count += 1
            print(f"Audio recording saved: {filename}")
            
        except Exception as e:
            print(f"Error saving audio recording: {e}")
    
    def start_recording(self):
        """Start the voice recording process"""
        while True:
            try:
                self.record_audio()
                # Check if it's time to send logs
                self.email_logger.check_and_send_logs()
                time.sleep(1)  # Brief pause between recordings
            except Exception as e:
                print(f"Error in voice recording thread: {e}")
                time.sleep(10)  # Longer pause on error

if __name__ == "__main__":
    email_logger = EmailLogger(EMAIL_CONFIG)
    voice_recorder = VoiceRecorder(AUDIO_CONFIG, email_logger)
    voice_recorder.start_recording()