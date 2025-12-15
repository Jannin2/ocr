
import requests
import sys
from pathlib import Path


def test_health():
    url = "http://localhost:8000/health"
    
    try:
        response = requests.get(url)
        print(f"✓ Health Check: {response.status_code}")
        print(f"  Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"✗ Health Check failed: {e}")
        return False


def test_ocr(image_path: str):
    url = "http://localhost:8000/api/v1/ocr/detect"
    
    if not Path(image_path).exists():
        print(f"✗ Image not found: {image_path}")
        return False
    
    try:
        with open(image_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(url, files=files)
        
        print(f"\n✓ OCR Detection: {response.status_code}")
        result = response.json()
        
        print(f"  Success: {result.get('success')}")
        print(f"  Message: {result.get('message')}")
        
        if result.get('data'):
            data = result['data']
            print(f"  Plate Text: {data.get('plate_text')}")
            print(f"  Confidence: {data.get('confidence')}%")
            print(f"  Processing Time: {data.get('processing_time')}s")
            print(f"  Method: {data.get('method')}")
        
        return result.get('success', False)
    
    except Exception as e:
        print(f"✗ OCR Detection failed: {e}")
        return False


def main():
    """Función principal"""
    print("="*60)
    print("🧪 Testing OCR Service")
    print("="*60)
    
    print("\n[TEST 1] Health Check")
    health_ok = test_health()
    
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
        print(f"\n[TEST 2] OCR Detection with: {image_path}")
        ocr_ok = test_ocr(image_path)
    else:
        print("\n[TEST 2] Skipped - No image provided")
        print("Usage: python test_ocr.py <image_path>")
        ocr_ok = True
    
    print("\n" + "="*60)
    print("📊 Test Results:")
    print(f"  Health Check: {'✓ PASS' if health_ok else '✗ FAIL'}")
    print(f"  OCR Detection: {'✓ PASS' if ocr_ok else '✗ FAIL'}")
    print("="*60)
    
    return 0 if (health_ok and ocr_ok) else 1


if __name__ == "__main__":
    sys.exit(main())