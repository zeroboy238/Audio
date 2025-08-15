#!/usr/bin/env python3
"""
Test script to verify all dependencies are properly installed
Run this before starting the main application
"""

import sys
import importlib

def test_import(module_name, package_name=None):
    """Test if a module can be imported"""
    try:
        if package_name:
            importlib.import_module(module_name)
            print(f"✅ {package_name or module_name} - OK")
            return True
        else:
            importlib.import_module(module_name)
            print(f"✅ {module_name} - OK")
            return True
    except ImportError as e:
        print(f"❌ {package_name or module_name} - FAILED: {e}")
        return False

def test_ffmpeg():
    """Test if FFmpeg is available"""
    import subprocess
    try:
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print("✅ FFmpeg - OK")
            return True
        else:
            print("❌ FFmpeg - FAILED: Command returned non-zero exit code")
            return False
    except FileNotFoundError:
        print("❌ FFmpeg - FAILED: Command not found. Please install FFmpeg.")
        return False
    except subprocess.TimeoutExpired:
        print("❌ FFmpeg - FAILED: Command timed out")
        return False
    except Exception as e:
        print(f"❌ FFmpeg - FAILED: {e}")
        return False

def main():
    """Run all tests"""
    print("🔍 Testing Video Pitch Split & Beat Sync App Installation")
    print("=" * 60)
    
    # Test Python version
    python_version = sys.version_info
    if python_version.major >= 3 and python_version.minor >= 8:
        print(f"✅ Python {python_version.major}.{python_version.minor} - OK")
    else:
        print(f"❌ Python {python_version.major}.{python_version.minor} - FAILED: Python 3.8+ required")
        return False
    
    print("\n📦 Testing Python Dependencies:")
    print("-" * 40)
    
    # Test core dependencies
    dependencies = [
        ('librosa', 'librosa'),
        ('numpy', 'numpy'),
        ('cv2', 'opencv-python'),
        ('moviepy', 'moviepy'),
        ('scipy', 'scipy'),
        ('flask', 'flask'),
        ('flask_cors', 'flask-cors'),
        ('matplotlib', 'matplotlib'),
        ('seaborn', 'seaborn'),
        ('soundfile', 'soundfile')
    ]
    
    all_deps_ok = True
    for module, package in dependencies:
        if not test_import(module, package):
            all_deps_ok = False
    
    print("\n🎬 Testing System Dependencies:")
    print("-" * 40)
    
    # Test FFmpeg
    ffmpeg_ok = test_ffmpeg()
    
    print("\n📊 Test Results Summary:")
    print("=" * 60)
    
    if all_deps_ok and ffmpeg_ok:
        print("🎉 All tests passed! Your installation is ready.")
        print("\n🚀 To start the application, run:")
        print("   python app.py")
        print("\n🌐 Then open your browser to: http://localhost:5000")
        return True
    else:
        print("❌ Some tests failed. Please fix the issues above before running the app.")
        print("\n💡 Common solutions:")
        print("   - Install missing packages: pip install -r requirements.txt")
        print("   - Install FFmpeg: https://ffmpeg.org/download.html")
        print("   - Check Python version: Python 3.8+ required")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)