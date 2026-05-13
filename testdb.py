import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text  # Tambahkan import ini
from dotenv import load_dotenv

# Load variabel dari file .env
load_dotenv()

app = Flask(__name__)

# Konfigurasi URI Database
username = os.getenv('DB_USERNAME')
password = os.getenv('DB_PASSWORD')
host = os.getenv('DB_HOST')
dbname = os.getenv('DB_NAME')

app.config['SQLALCHEMY_DATABASE_URI'] = f"mysql+pymysql://{username}:{password}@{host}/{dbname}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

def test_connection():
    with app.app_context():
        try:
            # Perbaikan: Gunakan text() untuk membungkus query string
            db.session.execute(text('SELECT 1'))
            print("✅ Koneksi MariaDB Berhasil!")
        except Exception as e:
            print(f"❌ Koneksi Gagal: {e}")

if __name__ == "__main__":
    test_connection()