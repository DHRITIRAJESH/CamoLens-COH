"""
Test script to verify FastAPI and model integration
Run this to test if everything is working correctly
"""

import requests
import sys
from pathlib import Path

def test_fastapi_connection():
    """Test if FastAPI is running"""
    print("🔍 Testing FastAPI connection...")
    try:
        response = requests.get("http://localhost:8000/", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ FastAPI is running!")
            print(f"   Status: {data.get('status')}")
            print(f"   UNET: {data.get('models', {}).get('unet')}")
            print(f"   YOLO: {data.get('models', {}).get('yolo')}")
            print(f"   Device: {data.get('device')}")
            return True
        else:
            print(f"❌ FastAPI returned status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to FastAPI at http://localhost:8000")
        print("   Make sure FastAPI is running: python -m uvicorn api.main:app --reload")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_health_endpoint():
    """Test FastAPI health endpoint"""
    print("\n🔍 Testing health endpoint...")
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed!")
            print(f"   Models ready: {data.get('models_ready')}")
            print(f"   GPU available: {data.get('gpu_available')}")
            print(f"   GPU name: {data.get('gpu_name')}")
            return True
        else:
            print(f"❌ Health check failed with status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def check_model_files():
    """Check if model files exist"""
    print("\n🔍 Checking model files...")
    models_dir = Path("models")
    
    if not models_dir.exists():
        print("❌ 'models' directory not found")
        print("   Create it with: mkdir models")
        return False
    
    unet_path = models_dir / "unet_camouflage.pth"
    yolo_path = models_dir / "yolo_camouflage.pt"
    
    results = []
    
    if unet_path.exists():
        size_mb = unet_path.stat().st_size / (1024 * 1024)
        print(f"✅ UNET model found: {unet_path} ({size_mb:.2f} MB)")
        results.append(True)
    else:
        print(f"❌ UNET model not found: {unet_path}")
        print("   Add your trained UNET model here")
        results.append(False)
    
    if yolo_path.exists():
        size_mb = yolo_path.stat().st_size / (1024 * 1024)
        print(f"✅ YOLO model found: {yolo_path} ({size_mb:.2f} MB)")
        results.append(True)
    else:
        print(f"❌ YOLO model not found: {yolo_path}")
        print("   Add your trained YOLO model here")
        results.append(False)
    
    return all(results)

def test_flask_connection():
    """Test if Flask is running"""
    print("\n🔍 Testing Flask connection...")
    try:
        response = requests.get("http://localhost:5000/", timeout=5, allow_redirects=False)
        if response.status_code in [200, 302]:
            print(f"✅ Flask is running!")
            return True
        else:
            print(f"❌ Flask returned status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to Flask at http://localhost:5000")
        print("   Flask may not be running yet")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("=" * 60)
    print("🎯 CamoLens Integration Test")
    print("=" * 60)
    
    results = []
    
    # Test 1: Check model files
    results.append(("Model Files", check_model_files()))
    
    # Test 2: FastAPI connection
    results.append(("FastAPI Connection", test_fastapi_connection()))
    
    # Test 3: Health endpoint
    results.append(("Health Endpoint", test_health_endpoint()))
    
    # Test 4: Flask connection
    results.append(("Flask Connection", test_flask_connection()))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Summary")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name:.<40} {status}")
    
    all_passed = all(result for _, result in results)
    
    print("=" * 60)
    if all_passed:
        print("🎉 All tests passed! System is ready!")
        print("\nNext steps:")
        print("1. Open http://localhost:5000 in your browser")
        print("2. Login with: admin / password")
        print("3. Upload an image to test detection")
        return 0
    else:
        print("⚠️  Some tests failed. Please fix issues above.")
        print("\nCommon fixes:")
        print("- Start FastAPI: python -m uvicorn api.main:app --reload")
        print("- Start Flask: python app.py")
        print("- Add models to the 'models' directory")
        return 1

if __name__ == "__main__":
    sys.exit(main())
