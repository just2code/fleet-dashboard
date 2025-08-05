from email_fetcher import fetch_weekly_checklist_images
from checklist_processor import process_checklist_image

if __name__ == "__main__":
    images = fetch_weekly_checklist_images()
    if images:
        for image_path in images:
            process_checklist_image(image_path)
    else:
        print("⚠️ No checklist emails found.")
