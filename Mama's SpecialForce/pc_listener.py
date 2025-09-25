import http.server
import socketserver
import os
import threading
import pythoncom
import pygame.mixer
import msvcrt # For Windows-specific keyboard input
import json # For JSON response
import time # For sleep

from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from ctypes import cast, POINTER

# --- Configuration ---
# The port your Android app will send requests to.
# This must match the PC_PORT in your Android app's MainActivity.kt
PORT = 8000
# The sound file to play.
# Make sure this file exists in the same directory as this script, or provide a full path.
SOUND_FILE = "alert.mp3" # You can change this to .wav or other supported formats

# Global variable to store original volume and a lock for thread safety
original_volume = None
volume_lock = threading.Lock()
acknowledged_status = False # New global variable for acknowledgment status

# --- Pycaw Volume Control Functions ---
def set_master_volume(volume: float):
    """Sets the master volume (0.0 to 1.0)."""
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume_interface = cast(interface, POINTER(IAudioEndpointVolume))
    volume_interface.SetMasterVolumeLevelScalar(volume, None)

def get_master_volume() -> float:
    """Gets the current master volume (0.0 to 1.0)."""
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume_interface = cast(interface, POINTER(IAudioEndpointVolume))
    return volume_interface.GetMasterVolumeLevelScalar()

def stop_sound_and_restore_volume():
    global original_volume, acknowledged_status
    print(f"[stop_sound_and_restore_volume] Called. pygame.mixer.music.get_busy(): {pygame.mixer.music.get_busy()}")
    with volume_lock:
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.stop()
            print("Sound stopped.")
        if original_volume is not None:
            set_master_volume(original_volume)
            print(f"Volume restored to {original_volume * 100:.0f}%")
            original_volume = None # Reset after restoring
        acknowledged_status = True # Set acknowledged status to True
        print(f"[stop_sound_and_restore_volume] acknowledged_status set to {acknowledged_status}")

class MyHandler(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path == "/play_sound":
            print("Received request to play sound.")
            global acknowledged_status
            acknowledged_status = False # Reset acknowledged status immediately
            self.send_response(200)
            self.send_header("Content-type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Sound command received!")

            # Play sound in a separate thread to avoid blocking the server
            threading.Thread(target=self._play_sound_async).start()
        elif self.path == "/acknowledge":
            print("Received acknowledgment request. Stopping sound.")
            self.send_response(200)
            self.send_header("Content-type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Acknowledgment received. Sound stopped.")
            stop_sound_and_restore_volume()
        else:
            self.send_error(404, "Not Found")

    def do_GET(self):
        if self.path == "/acknowledgment":
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            response_data = {"acknowledged": acknowledged_status}
            self.wfile.write(json.dumps(response_data).encode('utf-8'))
            print(f"[do_GET /acknowledgment] Responded with acknowledged: {acknowledged_status}")
        else:
            self.send_error(404, "Not Found")

    def _play_sound_async(self):
        global original_volume, acknowledged_status
        pythoncom.CoInitialize()
        try:
            if os.path.exists(SOUND_FILE):
                with volume_lock:
                    if original_volume is None: # Only store if not already playing
                        original_volume = get_master_volume()
                    set_master_volume(1.0) # Set to maximum volume
                print(f"[play_sound_async] Playing sound: {SOUND_FILE} at maximum volume.")
                pygame.mixer.music.load(SOUND_FILE)
                pygame.mixer.music.play(-1) # Play indefinitely
                print("[play_sound_async] Sound started playing.")
                acknowledged_status = False # Reset acknowledged status when sound starts
                print(f"[play_sound_async] acknowledged_status set to {acknowledged_status}")
                time.sleep(5) # Keep thread alive for 5 seconds for diagnostic purposes
                print("[play_sound_async] Thread sleep finished.")
            else:
                print(f"[play_sound_async] Sound file not found: {SOUND_FILE}")
        except Exception as e:
            print(f"[play_sound_async] Error playing sound or controlling volume: {e}")
        finally:
            print("[play_sound_async] Thread finishing. CoUninitialize called.")
            pythoncom.CoUninitialize()

def keyboard_listener():
    pythoncom.CoInitialize()
    print("Keyboard listener active. Press any key to acknowledge and stop sound.")
    try:
        while True:
            if msvcrt.kbhit():
                msvcrt.getch() # Read the key to clear the buffer
                print("Key pressed. Acknowledging and stopping sound.")
                stop_sound_and_restore_volume()
    finally:
        pythoncom.CoUninitialize()

if __name__ == "__main__":
    # Ensure the sound file exists for testing purposes
    if not os.path.exists(SOUND_FILE):
        print(f"WARNING: Sound file '{SOUND_FILE}' not found. Please place an audio file (e.g., alert.mp3) in the same directory as this script, or update the SOUND_FILE variable.")

    pygame.mixer.init() # Initialize pygame mixer

    # Start keyboard listener in a separate thread
    keyboard_thread = threading.Thread(target=keyboard_listener, daemon=True)
    keyboard_thread.start()

    with socketserver.TCPServer(("", PORT), MyHandler) as httpd:
        print(f"PC Listener running on port {PORT}")
        print(f"Waiting for requests to http://YOUR_PC_IP_ADDRESS:{PORT}/play_sound")
        print(f"Waiting for acknowledgment to http://YOUR_PC_IP_ADDRESS:{PORT}/acknowledge")
        print(f"Polling for acknowledgment status at http://YOUR_PC_IP_ADDRESS:{PORT}/acknowledgment")
        print("Press Ctrl+C to stop the server.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")
            pygame.mixer.quit() # Quit pygame mixer cleanly
