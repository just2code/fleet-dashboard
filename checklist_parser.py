import os
import cv2
from PIL import Image
from paddleocr import PaddleOCR

ocr = PaddleOCR(use_angle_cls=True, lang='en')

def preprocess_image_for_ocr(image_path):
    import numpy as np
    img = cv2.imread(image_path)

    if img is None:
        raise ValueError("Image not found or unreadable: " + image_path)

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Denoise
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # Contrast boost
    contrast = cv2.equalizeHist(blurred)

    # Binary threshold
    _, thresh = cv2.threshold(contrast, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # Resize to improve OCR accuracy
    resized = cv2.resize(thresh, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_LINEAR)

    temp_path = image_path.replace('.jpeg', '_preprocessed.jpeg')
    cv2.imwrite(temp_path, resized)
    return temp_path

def process_checklist_image(image_path):
    try:
        processed_path = preprocess_image_for_ocr(image_path)
    except Exception as e:
        print(f"❌ Preprocessing failed: {e}")
        processed_path = image_path

    print(f"📷 OCR for: {processed_path}")

    result = ocr.ocr(processed_path, cls=True)
    text = "\n".join([line[1][0] for line in result[0]])

    print("\n🧾 RAW OCR TEXT:\n")
    print(text)

    print(f"📝 Extracted Checklist Data:")
    parsed = parse_checklist_text(text)
    print(parsed)
    print("-" * 40)
    return parsed

def parse_checklist_text(text):
    import re
    data = {}

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    joined_text = " ".join(lines)

    reg_match = re.search(r'Registration\s*No[:\s]+([A-Z0-9\-]+)', joined_text, re.IGNORECASE)
    data['vehicle_number'] = reg_match.group(1) if reg_match else "Not Found"

    driver_match = re.search(r'Driver[:\s]+([A-Za-z\s]+?)(?=\s+Check|Date|$)', joined_text, re.IGNORECASE)
    data['driver_name'] = driver_match.group(1).strip() if driver_match else "Not Found"

    odo_start = re.search(r'Odometer\s*Start\s*KM[:\s]*([0-9]{5,6})', joined_text, re.IGNORECASE)
    data['odometer_start'] = odo_start.group(1) if odo_start else "Not Found"

    odo_finish = re.search(r'Finish\s*KM[:\s]*([0-9]{5,6})', joined_text, re.IGNORECASE)
    data['odometer_finish'] = odo_finish.group(1) if odo_finish else "Not Found"

    for line in lines:
        if "brakes" in line.lower():
            if 'y' in line.lower():
                data['brake_status'] = 'OK'
            elif 'n' in line.lower():
                data['brake_status'] = 'NOT OK'
            break
    if 'brake_status' not in data:
        data['brake_status'] = 'Unknown'

    return data
