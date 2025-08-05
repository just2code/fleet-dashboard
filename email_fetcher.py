from imapclient import IMAPClient
import email
import os

EMAIL = 'kujomiracle@gmail.com'
APP_PASSWORD = 'dwruvjwswqglcrzc'  # 16-character Gmail App Password
SAVE_DIR = 'uploads'

def fetch_weekly_checklist_images():
    image_paths = []
    with IMAPClient('imap.gmail.com') as client:
        client.login(EMAIL, APP_PASSWORD)
        client.select_folder('INBOX', readonly=False)

        # Adjust subject filter as needed
        messages = client.search(['SUBJECT', 'Vehicle - Operation Checklist'])
        print(f"✅ Found {len(messages)} matching emails.")

        for uid in messages[-5:]:  # Process latest 5 emails
            raw_message = client.fetch([uid], ['BODY[]'])[uid][b'BODY[]']
            msg = email.message_from_bytes(raw_message)

            for part in msg.walk():
                content_disposition = part.get("Content-Disposition")
                if content_disposition and "attachment" in content_disposition:
                    filename = part.get_filename()
                    if filename and filename.lower().endswith(('.jpg', '.png', '.pdf','jpeg')):
                        if not os.path.exists(SAVE_DIR):
                            os.makedirs(SAVE_DIR)
                        filepath = os.path.join(SAVE_DIR, filename)
                        with open(filepath, 'wb') as f:
                            f.write(part.get_payload(decode=True))
                        print(f"📎 Downloaded: {filepath}")
                        image_paths.append(filepath)
    return image_paths
