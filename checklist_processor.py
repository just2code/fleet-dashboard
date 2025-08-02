import easyocr
from PIL import Image

reader = easyocr.Reader(['en'])

def process_checklist_image(path):
    result = reader.readtext(path, detail=0)
    text = "\n".join(result)

    # Extracting some dummy values for demo purposes
    return {
        'vehicle': 'E30KH',
        'driver': 'Yuri Nogueira Goncalves',
        'week': '30/06/2025 - 06/07/2025',
        'odo_start': 301714,
        'odo_end': 301908,
        'issues': 3,
        'status': 'Flagged'
    }