import numpy as np
import matplotlib.pyplot as plt
import streamlit as st


st.title("🔍 Sleep Apnea")
st.write("Unggah file CSV")

# Upload File CSV 
uploaded_file = st.file_uploader("Unggah file CSV", type=["csv"])

if uploaded_file is not None:
    try:
        # Baca file CSV
        dataset = np.genfromtxt(uploaded_file, delimiter=';', skip_header=1)
        st.success("✅ File berhasil dibaca.")
    except Exception as err:
        st.error(f"❌ Gagal membaca file CSV: {eror}")
        st.stop()

    # Ambil kolom sinyal
    if dataset.ndim > 1:
        try:
            sinyal = dataset[:, 1]  # kolom ke-2 sinyal
        except IndexError:
            sinyal = dataset[:, 0]
    else:
        sinyal = dataset

    # Bersihkan data
    sinyal = np.array(sinyal, dtype=float)
    sinyal = sinyal[~np.isnan(sinyal)]
    N_total = len(sinyal)

    if N_total == 0:
        st.error("❌ Tidak ada data sinyal valid di file ini.")
        st.stop()

    # Input parameter dari user
    FSAMP = st.number_input("Frekuensi Sampling (Hz)", value=1000)
    st.subheader("🧩 Segmentasi Manual")
    col1, col2, col3 = st.columns(3)
    with col1:
        P_awal = st.number_input("P Start", value=200)
        QRS_awal = st.number_input("QRS Start", value=210)
        T_awal = st.number_input("T Start", value=220)
    with col2:
        P_akhir = st.number_input("P End", value=220)
        QRS_akhir = st.number_input("QRS End", value=230)
        T_akhir = st.number_input("T End", value=250)
    with col3:
        zoom_awal = st.number_input("Zoom Start", value=200)
        zoom_akhir = st.number_input("Zoom End", value=300)

    # --- Fungsi DFT Manual ---
    def dft_manual(sinyal):
        N = len(sinyal)
        real_part = np.zeros(N)
        imag_part = np.zeros(N)
        for k in range(N):
            for n in range(N):
                real_part[k] += sinyal[n] * np.cos(2 * np.pi * k * n / N)
                imag_part[k] -= sinyal[n] * np.sin(2 * np.pi * k * n / N)
        return real_part + 1j * imag_part

    def spektrum_dft(segmen, fs):
        N = len(segmen)
        if N < 2:
            return np.array([]), np.array([])
        X = dft_manual(segmen)
        magnitude = np.abs(X)
        mag_half = magnitude[:N // 2 + 1]
        mag_half[0] = mag_half[0] / N
        mag_half[1:] = mag_half[1:] / (N / 2)
        frek = np.arange(N // 2 + 1) * fs / N
        return frek, mag_half

    # --- Segmentasi manual ---
    seg_P = sinyal[P_awal:P_akhir]
    seg_QRS = sinyal[QRS_awal:QRS_akhir]
    seg_T = sinyal[T_awal:T_akhir]

    # --- DFT masing-masing segmen ---
    f_P, mag_P = spektrum_dft(seg_P, FSAMP)
    f_QRS, mag_QRS = spektrum_dft(seg_QRS, FSAMP)
    f_T, mag_T = spektrum_dft(seg_T, FSAMP)

    # --- Buat vektor waktu ---
    t_total = np.arange(N_total) / FSAMP
    t_P = np.arange(len(seg_P)) / FSAMP + P_awal / FSAMP
    t_QRS = np.arange(len(seg_QRS)) / FSAMP + QRS_awal / FSAMP
    t_T = np.arange(len(seg_T)) / FSAMP + T_awal / FSAMP

    # --- Plot menggunakan Matplotlib ---
    fig, axs = plt.subplots(3, 1, figsize=(12, 10))

    # (1) Sinyal ECG Asli
    axs[0].plot(t_total, sinyal, 'k', linewidth=1)
    axs[0].set_title("Sinyal ECG Asli (Tanpa Filter)")
    axs[0].set_ylabel("Amplitudo (V)")
    axs[0].grid(True)

    # (2) Segmentasi P-QRS-T
    axs[1].plot(t_P, seg_P, 'b', linewidth=2, label='P Wave')
    axs[1].plot(t_QRS, seg_QRS, 'r', linewidth=2, label='QRS Complex')
    axs[1].plot(t_T, seg_T, 'g', linewidth=2, label='T Wave')
    axs[1].set_title("Segmentasi Sinyal ECG: P (Biru), QRS (Merah), T (Hijau)")
    axs[1].set_ylabel("Amplitudo (V)")
    axs[1].legend(loc='upper right')
    axs[1].grid(True)

    # (3) Spektrum DFT
    if len(mag_P) > 0:
        axs[2].plot(f_P, mag_P, 'b', linewidth=2, label='P Wave')
    if len(mag_QRS) > 0:
        axs[2].plot(f_QRS, mag_QRS, 'r', linewidth=2, label='QRS Complex')
    if len(mag_T) > 0:
        axs[2].plot(f_T, mag_T, 'g', linewidth=2, label='T Wave')

    axs[2].set_title("Spektrum DFT: P (Biru), QRS (Merah), T (Hijau)")
    axs[2].set_xlabel("Frekuensi (Hz)")
    axs[2].set_ylabel("Magnitudo Normalisasi (V)")
    axs[2].legend(loc='lower right')
    axs[2].grid(True)

    plt.tight_layout()
    st.pyplot(fig)

else:
    st.info("📂 Silakan unggah file CSV terlebih dahulu.")
