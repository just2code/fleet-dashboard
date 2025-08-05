import sqlite3

def init_db():
    with sqlite3.connect('fleet.db') as conn:
        conn.execute('''
        CREATE TABLE IF NOT EXISTS checklists (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle TEXT,
            driver TEXT,
            week TEXT,
            odo_start INTEGER,
            odo_end INTEGER,
            issues INTEGER,
            status TEXT
        )
        ''')

def insert_checklist_data(data):
    with sqlite3.connect('fleet.db') as conn:
        conn.execute('''
        INSERT INTO checklists (vehicle, driver, week, odo_start, odo_end, issues, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)''',
            (data['vehicle'], data['driver'], data['week'], data['odo_start'],
             data['odo_end'], data['issues'], data['status']))

def fetch_all_data():
    with sqlite3.connect('fleet.db') as conn:
        cursor = conn.execute('SELECT * FROM checklists ORDER BY id DESC')
        return cursor.fetchall()