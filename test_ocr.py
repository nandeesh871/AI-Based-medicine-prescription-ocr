from ocr_engine import extract_medicines_from_image
from matcher import match_medicines
import os

print("Starting test_ocr.py...")
print("Testing Gemini OCR + Database Matching...")
print(f"API KEY SET: {'GEMINI_API_KEY' in os.environ}")

# Let's find an image to test with
test_img = None
for root, dirs, files in os.walk('static/uploads'):
    for file in files:
        if file.lower().endswith(('.png', '.jpg', '.jpeg')):
            test_img = os.path.join(root, file)
            break
    if test_img: break

if test_img:
    print(f"Testing with image: {test_img}")
    extracted_names = extract_medicines_from_image(test_img)
    print(f"EXTRACTED NAMES: {extracted_names}")
    
    print("\nMatching with database...")
    matched, unmatched = match_medicines(extracted_names)
    
    print("\nMATCHED MEDICINES:")
    for m in matched:
        print(f"- {m['name']} (Price: {m['price']}, Confidence: {m['confidence']}%)")
        
    print("\nUNMATCHED NAMES:")
    for u in unmatched:
        print(f"- {u}")
else:
    print("No test images found in static/uploads!")
