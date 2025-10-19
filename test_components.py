#!/usr/bin/env python3
"""
Test script to validate RTMP server application components
"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

def test_imports():
    """Test all imports"""
    try:
        import cv2
        print("✓ OpenCV imported successfully")

        import numpy as np
        print("✓ NumPy imported successfully")

        from PyQt6.QtWidgets import QApplication
        print("✓ PyQt6 imported successfully")

        from gui import RTMPViewer, VideoDisplay, RTMPMonitorThread
        print("✓ GUI components imported successfully")

        from app import RTMPStreamer
        print("✓ RTMPStreamer imported successfully")

        return True
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False

def test_class_instantiation():
    """Test class instantiation without GUI"""
    try:
        # Test RTMPStreamer
        streamer = RTMPStreamer()
        print("✓ RTMPStreamer instantiated successfully")

        # Test RTMPMonitorThread (without starting)
        from gui import RTMPMonitorThread
        monitor = RTMPMonitorThread(None)  # Pass None for parent widget
        print("✓ RTMPMonitorThread instantiated successfully")

        return True
    except Exception as e:
        print(f"✗ Instantiation error: {e}")
        return False

if __name__ == "__main__":
    print("Testing RTMP Server Application Components...")
    print("=" * 50)

    success = True
    success &= test_imports()
    success &= test_class_instantiation()

    print("=" * 50)
    if success:
        print("✓ All tests passed! Application components are ready.")
    else:
        print("✗ Some tests failed. Please check the errors above.")
        sys.exit(1)