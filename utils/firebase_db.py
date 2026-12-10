import firebase_admin
from firebase_admin import credentials, db
from pathlib import Path
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
CREDENTIAL_PATH = BASE_DIR / "firebase-credentials.json"

if not firebase_admin._apps:

    if CREDENTIAL_PATH.exists():
        cred = credentials.Certificate(str(CREDENTIAL_PATH))

    else:
        service_account_info = dict(
            st.secrets["firebase_service_account"]
        )

        # Perbaiki format baris baru pada private key
        service_account_info["private_key"] = (
            service_account_info["private_key"]
            .replace("\\n", "\n")
            .strip() + "\n"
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
