
import firebase_admin
from firebase_admin import credentials, db
from pathlib import Path
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
CREDENTIAL_PATH = BASE_DIR / "firebase-credentials.json"

# Inisialisasi Firebase
if not firebase_admin._apps:

    # Jika berjalan di komputer lokal
    if CREDENTIAL_PATH.exists():
        cred = credentials.Certificate(str(CREDENTIAL_PATH))

    # Jika berjalan di Streamlit Cloud
    else:
        service_account_info = dict(
            st.secrets["firebase_service_account"]
        )
        cred = credentials.Certificate(service_account_info)

    firebase_admin.initialize_app(
        cred,
        {
            "databaseURL": "https://detection-project-d5892-default-rtdb.firebaseio.com/"
        }
    )


def simpan_hasil(data):
    ref = db.reference("riwayat_deteksi")
    ref.push(data)


def ambil_riwayat():
    ref = db.reference("riwayat_deteksi")
    return ref.get()
