from flask import Flask, render_template, request, redirect, url_for
from checklist_processor import process_checklist_image
from database import init_db, insert_checklist_data, fetch_all_data
import os

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        file = request.files['checklist']
        if file:
            path = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(path)
            data = process_checklist_image(path)
            insert_checklist_data(data)
            return redirect(url_for('index'))

    records = fetch_all_data()
    return render_template('dashboard.html', records=records)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)