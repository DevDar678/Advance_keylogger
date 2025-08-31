import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write
import threading
import time

class AudioRecorder:
    def __init__(self, filename="recording.wav"):
        self.filename = filename
        self.sample_rate = 44100
        self.channels = 1
        self.is_recording = False
        self.audio_data = []
    
    def start_recording(self):
        """Start recording audio"""
        print("Recording started! Press Enter to stop...")
        self.is_recording = True
        self.audio_data = []
        
        # Audio callback function
        def callback(indata, frames, time, status):
            if self.is_recording:
                self.audio_data.append(indata.copy())
        
        # Start the stream
        try:
            with sd.InputStream(callback=callback,
                              channels=self.channels,
                              samplerate=self.sample_rate,
                              dtype='int16'):
                
                # Keep the stream open until recording stops
                while self.is_recording:
                    time.sleep(0.1)
                    
        except Exception as e:
            print(f"Error: {e}")
    
    def stop_recording(self):
        """Stop recording and save file"""
        if self.is_recording:
            self.is_recording = False
            time.sleep(0.2)  # Allow buffer to flush
            
            if self.audio_data:
                # Combine all audio chunks
                audio_array = np.concatenate(self.audio_data, axis=0)
                
                # Save to WAV file
                write(self.filename, self.sample_rate, audio_array)
                
                duration = len(audio_array) / self.sample_rate
                print(f"Recording saved as: {self.filename}")
                print(f"Duration: {duration:.2f} seconds")
            else:
                print("No audio was recorded")

def main():
    print("=== Real-Time Audio Recorder ===")
    print("This program will record your microphone input")
    print("Press Enter to start recording, then press Enter again to stop")
    print("=" * 50)
    
    # Create recorder
    recorder = AudioRecorder("my_recording.wav")
    
    # Wait for user to start
    input("Press Enter to start recording...")
    
    # Start recording in a separate thread
    record_thread = threading.Thread(target=recorder.start_recording)
    record_thread.daemon = True
    record_thread.start()
    
    # Give the recorder a moment to start
    time.sleep(0.5)
    
    # Wait for user to stop
    input()  # This will wait for Enter key
    
    # Stop recording
    recorder.stop_recording()
    
    # Wait for thread to finish
    record_thread.join(timeout=1.0)
    
    print("Recording completed!")

if __name__ == "__main__":
    main()