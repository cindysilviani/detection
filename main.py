import streamlit as st
from PIL import Image
from datetime import datetime
from utils.detection import detect_apd
from utils.firebase_db import simpan_hasil, ambil_riwayat

# Konfigurasi halaman
st.set_page_config(
    page_title="APD Detection System",
    layout="wide"
)

# Judul aplikasi
st.title("APD Detection System")
st.write("Sistem Deteksi Kelengkapan Alat Pelindung Diri")

st.divider()

# Daftar APD wajib
APD_WAJIB = ["helmet", "vest", "idcard", "gloves", "boots"]

# Upload foto
uploaded_file = st.file_uploader(
    "Upload foto pekerja",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:

    image = Image.open(uploaded_file).convert("RGB")

    st.subheader("Foto yang Di-upload")
    st.image(image, use_container_width=True)

    if st.button("Mulai Deteksi APD", type="primary"):

        with st.spinner("Sedang mendeteksi APD..."):

            result = detect_apd(image)

            annotated_image = result["results"][0].plot()

            st.subheader("Hasil Deteksi")

            st.image(
                annotated_image[:, :, ::-1],
                use_container_width=True
            )

            st.subheader("Status Kelengkapan APD")

            if result["status"] == "APD LENGKAP":
                st.success("APD LENGKAP")
            else:
                st.error("APD TIDAK LENGKAP")

            # Normalisasi nama kelas
            detected = set()

            for item in result["detected"]:
                nama = item.lower()

                if nama == "id_card":
                    nama = "idcard"

                if nama in APD_WAJIB:
                    detected.add(nama)

            missing = [
                item for item in APD_WAJIB
                if item not in detected
            ]

            st.write("### APD Terdeteksi")

            for item in APD_WAJIB:
                if item in detected:
                    st.write(f"✅ {item.upper()}")

            st.write("### APD Belum Terdeteksi")

            if missing:
                for item in missing:
                    st.write(f"❌ {item.upper()}")
            else:
                st.success("Semua APD wajib terdeteksi!")

            # Data yang akan disimpan ke Firebase
            data = {
                "nama": uploaded_file.name,
                "waktu": datetime.now().isoformat(timespec="seconds"),
                "status": "Lengkap" if not missing else "Tidak Lengkap",
                "helmet": "helmet" in detected,
                "vest": "vest" in detected,
                "idcard": "idcard" in detected,
                "gloves": "gloves" in detected,
                "boots": "boots" in detected,
                "detected": list(detected),
                "missing": missing
            }

            # Simpan hasil deteksi
            try:
                simpan_hasil(data)
                st.success("Hasil deteksi berhasil disimpan ke Firebase!")
            except Exception as e:
                st.error(f"Gagal menyimpan ke Firebase: {e}")

else:
    st.info("Silakan upload foto pekerja untuk memulai pemeriksaan.")

# Riwayat deteksi
st.divider()
st.header("Riwayat Deteksi APD")

try:
    riwayat = ambil_riwayat()

    if riwayat:
        for key, data in reversed(list(riwayat.items())):
            with st.expander(
                f"{data.get('nama', 'Foto')} - {data.get('status', '-')}"
            ):
                st.write("**Waktu:**", data.get("waktu", "-"))
                st.write("**Status:**", data.get("status", "-"))

                st.write("**Kelengkapan APD:**")

                for item in APD_WAJIB:
                    status = data.get(item, False)
                    tanda = "✅" if status else "❌"
                    st.write(f"{tanda} {item.upper()}")

    else:
        st.info("Belum ada riwayat deteksi.")

except Exception as e:
    st.error(f"Gagal mengambil riwayat Firebase: {e}")
