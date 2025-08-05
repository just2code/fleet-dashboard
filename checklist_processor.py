import os
import cv2
from PIL import Image
import easyocr

reader = easyocr.Reader(['en'], gpu=False)

def preprocess_image_for_ocr(image_path):
    import numpy as np
    img = cv2.imread(image_path)

    if img is None:
        raise ValueError("Image not found or unreadable: " + image_path)

    # Grayscale + upscale + blur
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(gray, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
    cleaned = cv2.GaussianBlur(resized, (3, 3), 0)

    temp_path = image_path.replace('.jpeg', '_preprocessed.jpeg')
    cv2.imwrite(temp_path, cleaned)
    return temp_path

def process_checklist_image(image_path):
    try:
        processed_path = preprocess_image_for_ocr(image_path)
    except Exception as e:
        print(f"❌ Preprocessing failed: {e}")
        processed_path = image_path

    print(f"📷 OCR for: {processed_path}")

    results = reader.readtext(processed_path, detail=0)
    text = "\n".join(results)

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

    # Vehicle number
    reg_match = re.search(r'Registration\s*No[:\s]+([A-Z0-9\-]+)', joined_text, re.IGNORECASE)
    data['vehicle_number'] = reg_match.group(1) if reg_match else "Not Found"

    # Driver name
    driver_match = re.search(r'Driver[:\s]+([A-Za-z\s]+?)(?=\s+Check|Date|$)', joined_text, re.IGNORECASE)
    data['driver_name'] = driver_match.group(1).strip() if driver_match else "Not Found"

    # Checked By
    checked_by_match = re.search(r'Check By Name[:\s]+([A-Za-z\s]+?)(?=\s+Check|Date|$)', joined_text, re.IGNORECASE)
    data['checked_by_name'] = checked_by_match.group(1).strip() if checked_by_match else "Not Found"

    # Date
    date = re.search(r'Date[:\s]+([\d/]{8,10})', joined_text, re.IGNORECASE)
    data['date'] = date.group(1) if date else "Not Found"

    # Week Commencing
    week_commencing = re.search(r'Week\s*Commencing[:\s]+([\d/]{8,10})', joined_text, re.IGNORECASE)
    data['week_commencing'] = week_commencing.group(1) if week_commencing else "Not Found"

    # Week End
    week_end = re.search(r'Week\s*End[:\s]+([\d/]{8,10})', joined_text, re.IGNORECASE)
    data['week_end'] = week_end.group(1) if week_end else "Not Found"

    # Odometer Start
    odo_start = re.search(r'Odometer\s*Start\s*KM[:\s]*([0-9]{5,6})', joined_text, re.IGNORECASE)
    data['odometer_start'] = odo_start.group(1) if odo_start else "Not Found"

    # Odometer Finish
    odo_finish = re.search(r'Finish\s*KM[:\s]*([0-9]{5,6})', joined_text, re.IGNORECASE)
    data['odometer_finish'] = odo_finish.group(1) if odo_finish else "Not Found"

    # Next Service Due KM
    next_service_km = re.search(r'Next\s*Service\s*due[:\s]+([0-9]{5,6})', joined_text, re.IGNORECASE)
    data['next_service_due'] = next_service_km.group(1) if next_service_km else "Not Found"

    # Next Service Date
    next_service_date = re.search(r'Next\s*Se[rv]ice\s*date[:\s]+([\d/]{8,10})', joined_text, re.IGNORECASE)
    data['next_service_date'] = next_service_date.group(1) if next_service_date else "Not Found"

    # Horns
    for line in lines:
        if "horn" in line.lower():
            if 'y' in line.lower():
                data['horn_status'] = 'OK'
            elif 'n' in line.lower():
                data['horn_status'] = 'NOT OK'
            break
    if 'horn_status' not in data:
        data['horn_status'] = 'Unknown'

    return data
