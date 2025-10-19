import cv2
import subprocess
import os
import time
import numpy as np
import threading
import sys
import argparse

# Optimize OpenCV for live streaming
os.environ['OPENCV_FFMPEG_READ_ATTEMPTS'] = '16384'

# Start RTMP server
proc = subprocess.Popen(['node', 'server.js'])

# Wait for server to start
time.sleep(5)

class RTMPStreamer:
    def __init__(self):
        self.cap = None
        self.frame_count = 0
        self.start_time = time.time()
        self.last_frame_time = time.time()
        self.is_connected = False
        self.reconnect_attempts = 0
        self.max_reconnect_attempts = 5
        self.stream_timeout = 3.0  # Reduced timeout for quicker detection
        self.last_frame_hash = None  # For detecting duplicate frames
        self.duplicate_frame_count = 0
        # Don't connect immediately - wait for first read attempt

    def connect(self):
        try:
            if self.cap:
                self.cap.release()

            self.cap = cv2.VideoCapture('rtmp://localhost:1936/live')

            # Aggressive settings for live streaming to prevent buffering
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 0)  # Minimal buffering
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
            # Additional settings for RTMP stability
            self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'H264'))
            self.cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 3000)  # 3 second timeout

            # Test connection with multiple attempts
            for attempt in range(3):
                ret, test_frame = self.cap.read()
                if ret and test_frame is not None and test_frame.size > 0:
                    self.is_connected = True
                    self.last_frame_time = time.time()
                    self.reconnect_attempts = 0
                    self.last_frame_hash = self._get_frame_hash(test_frame)
                    print("RTMP stream connected successfully")
                    return True
                time.sleep(0.5)

            self.is_connected = False
            return False

        except Exception as e:
            print(f"Connection error: {e}")
            self.is_connected = False
            return False

    def _get_frame_hash(self, frame):
        """Calculate a simple hash of the frame for duplicate detection"""
        if frame is None:
            return None
        # Use a small portion of the frame for hashing (faster)
        small_frame = cv2.resize(frame, (32, 32))
        return hash(small_frame.tobytes())

    def read_frame(self):
        # Try to connect if not connected
        if not self.is_connected:
            if not self.connect():
                return False, None

        if not self.cap:
            return False, None

        try:
            ret, frame = self.cap.read()

            if ret and frame is not None and frame.size > 0:
                current_hash = self._get_frame_hash(frame)

                # Check if this is a duplicate frame (frozen stream)
                if current_hash == self.last_frame_hash and self.frame_count > 0:
                    self.duplicate_frame_count += 1
                    # If we have too many duplicate frames, consider stream frozen
                    if self.duplicate_frame_count > 10:
                        print("Frozen stream detected - too many duplicate frames")
                        self.is_connected = False
                        return False, None
                else:
                    self.duplicate_frame_count = 0
                    self.last_frame_hash = current_hash

                self.last_frame_time = time.time()
                self.frame_count += 1

                # Ensure we're marked as connected when receiving frames
                if not self.is_connected:
                    self.is_connected = True
                    self.reconnect_attempts = 0
                    print("RTMP stream connected successfully")

                return True, frame
            else:
                # Check if stream timed out (only if we were previously connected)
                if self.is_connected and time.time() - self.last_frame_time > self.stream_timeout:
                    print("Stream timeout detected")
                    self.is_connected = False
                return False, None

        except Exception as e:
            print(f"Frame read error: {e}")
            self.is_connected = False
            return False, None

    def get_fps(self):
        elapsed = time.time() - self.start_time
        return self.frame_count / elapsed if elapsed > 0 else 0

    def reconnect(self):
        if self.reconnect_attempts >= self.max_reconnect_attempts:
            print("Max reconnection attempts reached")
            return False

        print(f"Attempting reconnection ({self.reconnect_attempts + 1}/{self.max_reconnect_attempts})")
        self.reconnect_attempts += 1

        # Force release and cleanup
        if self.cap:
            self.cap.release()
            self.cap = None

        time.sleep(0.5)  # Short delay before reconnect

        if self.connect():
            print("Reconnected successfully")
            return True
        return False

    def flush_buffer(self):
        """Flush any buffered frames to prevent frozen display"""
        if self.cap:
            try:
                # Read and discard any buffered frames
                for _ in range(5):  # Flush up to 5 buffered frames
                    ret, _ = self.cap.read()
                    if not ret:
                        break
                print("Buffer flushed")
            except:
                pass

    def release(self):
        if self.cap:
            self.cap.release()

# Initialize streamer
streamer = RTMPStreamer()

def create_placeholder_frame(width=960, height=540, message="Aguardando transmissao RTMP..."):
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    cv2.putText(frame, message, (50, height//2), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    return frame

while True:
    ret, frame = streamer.read_frame()

    if ret and frame is not None:
        # Resize frame to 1/4 size
        frame = cv2.resize(frame, (960, 540))

        # Add monitoring information
        fps = streamer.get_fps()

        # Add text overlays
        cv2.putText(frame, f'Status: Connected', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, f'Frame: {streamer.frame_count}', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, f'FPS: {fps:.2f}', (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, f'Time: {time.strftime("%H:%M:%S")}', (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        cv2.imshow('RTMP Stream', frame)

    else:
        # Try to reconnect if not connected
        if not streamer.is_connected:
            if not streamer.reconnect():
                # Show waiting message
                placeholder = create_placeholder_frame()
                cv2.putText(placeholder, f'Status: Reconnecting...', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)
                cv2.putText(placeholder, f'Frame: {streamer.frame_count}', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(placeholder, f'FPS: 0.00', (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(placeholder, f'Time: {time.strftime("%H:%M:%S")}', (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.imshow('RTMP Stream', placeholder)
        else:
            # Try to flush buffer and reconnect if we have duplicate frames
            if streamer.duplicate_frame_count > 5:
                print("Attempting to recover from frozen frames")
                streamer.flush_buffer()
                streamer.reconnect()
            
            # Show waiting message when temporarily no frames
            placeholder = create_placeholder_frame()
            cv2.putText(placeholder, f'Status: Waiting', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            cv2.putText(placeholder, f'Frame: {streamer.frame_count}', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(placeholder, f'FPS: {streamer.get_fps():.2f}', (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(placeholder, f'Time: {time.strftime("%H:%M:%S")}', (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.imshow('RTMP Stream', placeholder)

    # Check for quit key
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('r'):
        # Manual reconnect
        print("Manual reconnection requested")
        streamer.connect()

# Cleanup
streamer.release()
cv2.destroyAllWindows()
proc.terminate()

if __name__ == "__main__":
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='RTMP Stream Viewer')
    parser.add_argument('--console', action='store_true',
                       help='Use console mode with OpenCV window instead of GUI')
    parser.add_argument('--no-gui', action='store_true',
                       help='Disable GUI mode (same as --console)')

    args = parser.parse_args()
    use_console = args.console or args.no_gui

    if use_console:
        # Use console mode with OpenCV window
        print("Starting RTMP Stream Viewer in console mode...")
        print("Press 'q' to quit, 'r' for manual reconnect")
        print("RTMP URL: rtmp://localhost:1936/live")

        while True:
            ret, frame = streamer.read_frame()

            if ret and frame is not None:
                # Resize frame to 1/4 size
                frame = cv2.resize(frame, (960, 540))

                # Add monitoring information
                fps = streamer.get_fps()

                # Add text overlays
                cv2.putText(frame, f'Status: Connected', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.putText(frame, f'Frame: {streamer.frame_count}', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(frame, f'FPS: {fps:.2f}', (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(frame, f'Time: {time.strftime("%H:%M:%S")}', (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

                cv2.imshow('RTMP Stream', frame)

            else:
                # Try to reconnect if not connected
                if not streamer.is_connected:
                    if not streamer.reconnect():
                        # Show waiting message
                        placeholder = create_placeholder_frame()
                        cv2.putText(placeholder, f'Status: Reconnecting...', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2)
                        cv2.putText(placeholder, f'Frame: {streamer.frame_count}', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                        cv2.putText(placeholder, f'FPS: 0.00', (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                        cv2.putText(placeholder, f'Time: {time.strftime("%H:%M:%S")}', (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                        cv2.imshow('RTMP Stream', placeholder)
                else:
                    # Try to flush buffer and reconnect if we have duplicate frames
                    if streamer.duplicate_frame_count > 5:
                        print("Attempting to recover from frozen frames")
                        streamer.flush_buffer()
                        streamer.reconnect()

                    # Show waiting message when temporarily no frames
                    placeholder = create_placeholder_frame()
                    cv2.putText(placeholder, f'Status: Waiting', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                    cv2.putText(placeholder, f'Frame: {streamer.frame_count}', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    cv2.putText(placeholder, f'FPS: {streamer.get_fps():.2f}', (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    cv2.putText(placeholder, f'Time: {time.strftime("%H:%M:%S")}', (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    cv2.imshow('RTMP Stream', placeholder)

            # Check for quit key
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('r'):
                # Manual reconnect
                print("Manual reconnection requested")
                streamer.connect()

    else:
        # Use GUI mode (default)
        try:
            from gui import create_gui_app
            print("Starting RTMP Stream Viewer in GUI mode...")
            print("RTMP URL: rtmp://localhost:1936/live")

            app, window = create_gui_app(streamer)
            sys.exit(app.exec())

        except ImportError as e:
            print(f"GUI mode not available: {e}")
            print("Falling back to console mode...")
            print("Install PyQt6 to enable GUI mode: pip install PyQt6")
            # Fallback to console mode
            use_console = True