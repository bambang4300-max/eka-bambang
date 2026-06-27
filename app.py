"""
Website Restoran Nusantara Rasa - Single File Streamlit App
Jalankan lokal: streamlit run app.py
Semua "halaman" (Beranda, Dashboard, Menu, Transaksi, Tim, Tentang)
ada dalam satu file ini, dipilih lewat menu navigasi di sidebar.
"""

import pandas as pd
import plotly.express as px
import streamlit as st

# ============================================================================
# KONFIGURASI HALAMAN & TEMA
# ============================================================================
st.set_page_config(
    page_title="Restoran Nusantara Rasa",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_FILE = "Data_Restoran_Tahun_2025.xlsx"

BULAN_ORDER = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
BULAN_ID = {
    "January": "Januari", "February": "Februari", "March": "Maret",
    "April": "April", "May": "Mei", "June": "Juni", "July": "Juli",
    "August": "Agustus", "September": "September", "October": "Oktober",
    "November": "November", "December": "Desember",
}


# ============================================================================
# LOAD DATA (cached)
# ============================================================================
@st.cache_data
def load_data():
    transaksi = pd.read_excel(DATA_FILE, sheet_name="Transaksi")
    menu = pd.read_excel(DATA_FILE, sheet_name="Menu")
    karyawan = pd.read_excel(DATA_FILE, sheet_name="Karyawan")

    transaksi["Tanggal"] = pd.to_datetime(transaksi["Tanggal"])
    transaksi["Bulan"] = transaksi["Tanggal"].dt.month
    transaksi["Nama Bulan"] = transaksi["Tanggal"].dt.strftime("%B")

    return transaksi, menu, karyawan


try:
    df, menu_df, karyawan_df = load_data()
except FileNotFoundError:
    st.error(
        f"File '{DATA_FILE}' tidak ditemukan. Pastikan file Excel berada di "
        "folder yang sama dengan app.py, dan sudah ikut di-push ke repository GitHub."
    )
    st.stop()


# ============================================================================
# SIDEBAR - NAVIGASI WEBSITE
# ============================================================================
st.sidebar.markdown("## 🍽️ Nusantara Rasa")
halaman = st.sidebar.radio(
    "Navigasi",
    ["🏠 Beranda", "📊 Dashboard", "🍱 Menu", "📋 Data Transaksi", "👥 Tim Kami", "ℹ️ Tentang Kami"],
)
st.sidebar.markdown("---")
st.sidebar.caption("Website dibangun dengan Streamlit • Data tahun 2025")


# ============================================================================
# HALAMAN: BERANDA
# ============================================================================
def halaman_beranda():
    col_logo, col_title = st.columns([1, 5])
    with col_logo:
        st.markdown("<div style='font-size:70px; text-align:center;'>🍽️</div>", unsafe_allow_html=True)
    with col_title:
        st.title("Restoran Nusantara Rasa")
        st.markdown("##### Cita rasa autentik Nusantara, disajikan dengan data yang transparan")

    st.markdown(
        """
        Selamat datang di website resmi **Restoran Nusantara Rasa** 🇮🇩 — tempat kami
        menyajikan menu Nusantara terbaik, sekaligus membagikan transparansi data
        operasional kami sepanjang tahun **2025**.

        Gunakan menu navigasi di **sidebar kiri** untuk menjelajahi Dashboard,
        Menu, Data Transaksi, Tim Kami, dan Tentang Kami.
        """
    )
    st.markdown("---")

    st.subheader("✨ Sekilas Performa Tahun 2025")
    total_pendapatan = df["Total Harga (Rp)"].sum()
    total_transaksi = df["ID Transaksi"].nunique()
    total_menu = menu_df.shape[0]
    menu_terlaris = df.groupby("Nama Menu")["Jumlah"].sum().idxmax()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("💰 Total Pendapatan 2025", f"Rp {total_pendapatan:,.0f}")
    c2.metric("🧾 Total Transaksi", f"{total_transaksi:,}")
    c3.metric("🍱 Jumlah Menu", f"{total_menu}")
    c4.metric("🏆 Menu Terlaris", menu_terlaris)

    st.markdown("---")
    st.subheader("🍴 Menu Unggulan")
    top_menu = (
        df.groupby(["Nama Menu", "Kategori"])["Jumlah"]
        .sum().sort_values(ascending=False).head(4).reset_index()
    )
    icons = ["🍛", "🍗", "🍢", "🍮"]
    cols = st.columns(4)
    for col, (_, row), icon in zip(cols, top_menu.iterrows(), icons):
        with col:
            st.markdown(
                f"""
                <div style="border:1px solid #E0E0E0; border-radius:12px; padding:16px; text-align:center;">
                    <div style="font-size:40px;">{icon}</div>
                    <b>{row['Nama Menu']}</b><br>
                    <span style="color:#777;">{row['Kategori']}</span><br>
                    <span style="color:#2E5339;">Terjual {int(row['Jumlah'])} porsi</span>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ============================================================================
# HALAMAN: DASHBOARD
# ============================================================================
def halaman_dashboard():
    st.title("📊 Dashboard Analitik Penjualan")
    st.markdown("Ringkasan kinerja penjualan restoran sepanjang tahun 2025.")

    with st.expander("🔍 Filter Data", expanded=True):
        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            bulan_pilihan = st.multiselect(
                "Pilih Bulan", options=list(BULAN_ID.values()), default=list(BULAN_ID.values())
            )
        with col_f2:
            kategori_pilihan = st.multiselect(
                "Kategori Menu", options=sorted(df["Kategori"].unique()),
                default=sorted(df["Kategori"].unique()),
            )
        with col_f3:
            jenis_pilihan = st.multiselect(
                "Jenis Pesanan", options=sorted(df["Jenis Pesanan"].unique()),
                default=sorted(df["Jenis Pesanan"].unique()),
            )

    bulan_eng_pilihan = [k for k, v in BULAN_ID.items() if v in bulan_pilihan]
    df_f = df[
        df["Nama Bulan"].isin(bulan_eng_pilihan)
        & df["Kategori"].isin(kategori_pilihan)
        & df["Jenis Pesanan"].isin(jenis_pilihan)
    ]

    if df_f.empty:
        st.warning("Tidak ada data untuk filter yang dipilih.")
        return

    total_pendapatan = df_f["Total Harga (Rp)"].sum()
    total_hpp = df_f["Total HPP (Rp)"].sum()
    laba_kotor = total_pendapatan - total_hpp
    jumlah_transaksi = df_f["ID Transaksi"].nunique()
    rata_rata = total_pendapatan / jumlah_transaksi if jumlah_transaksi else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("💰 Total Pendapatan", f"Rp {total_pendapatan:,.0f}")
    c2.metric("📈 Laba Kotor", f"Rp {laba_kotor:,.0f}")
    c3.metric("🧾 Jumlah Transaksi", f"{jumlah_transaksi:,}")
    c4.metric("🛒 Rata-rata/Transaksi", f"Rp {rata_rata:,.0f}")

    st.markdown("---")
    st.subheader("📅 Tren Pendapatan Bulanan")
    tren = (
        df_f.groupby("Nama Bulan")["Total Harga (Rp)"].sum()
        .reindex(bulan_eng_pilihan).reset_index()
    )
    tren["Bulan"] = tren["Nama Bulan"].map(BULAN_ID)
    fig_tren = px.line(tren, x="Bulan", y="Total Harga (Rp)", markers=True)
    fig_tren.update_layout(yaxis_title="Pendapatan (Rp)")
    st.plotly_chart(fig_tren, use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("🍱 Pendapatan per Kategori")
        kat = df_f.groupby("Kategori")["Total Harga (Rp)"].sum().reset_index()
        st.plotly_chart(px.pie(kat, names="Kategori", values="Total Harga (Rp)", hole=0.4), use_container_width=True)
    with col_b:
        st.subheader("🛵 Pendapatan per Jenis Pesanan")
        jenis = (
            df_f.groupby("Jenis Pesanan")["Total Harga (Rp)"].sum().reset_index()
            .sort_values("Total Harga (Rp)", ascending=False)
        )
        st.plotly_chart(
            px.bar(jenis, x="Jenis Pesanan", y="Total Harga (Rp)", color="Jenis Pesanan"),
            use_container_width=True,
        )

    col_c, col_d = st.columns(2)
    with col_c:
        st.subheader("🏆 Top 10 Menu Terlaris")
        top_menu = df_f.groupby("Nama Menu")["Jumlah"].sum().sort_values(ascending=False).head(10).reset_index()
        fig_top = px.bar(
            top_menu, x="Jumlah", y="Nama Menu", orientation="h",
            color="Jumlah", color_continuous_scale="Greens",
        )
        fig_top.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_top, use_container_width=True)
    with col_d:
        st.subheader("💳 Metode Pembayaran")
        bayar = df_f["Metode Pembayaran"].value_counts().reset_index()
        bayar.columns = ["Metode Pembayaran", "Jumlah Transaksi"]
        st.plotly_chart(
            px.bar(bayar, x="Metode Pembayaran", y="Jumlah Transaksi", color="Metode Pembayaran"),
            use_container_width=True,
        )


# ============================================================================
# HALAMAN: MENU
# ============================================================================
def halaman_menu():
    st.title("🍱 Menu Kami")
    st.markdown("Jelajahi pilihan menu autentik Nusantara dari Restoran Nusantara Rasa.")

    kategori_list = sorted(menu_df["Kategori"].unique())
    kategori_pilihan = st.radio("Pilih Kategori", ["Semua"] + kategori_list, horizontal=True)
    menu_show = menu_df if kategori_pilihan == "Semua" else menu_df[menu_df["Kategori"] == kategori_pilihan]

    icon_map = {"Makanan Utama": "🍛", "Appetizer": "🥟", "Dessert": "🍮", "Minuman": "🥤"}
    st.markdown("---")

    n_cols = 3
    rows = [menu_show.iloc[i:i + n_cols] for i in range(0, len(menu_show), n_cols)]
    for chunk in rows:
        cols = st.columns(n_cols)
        for col, (_, item) in zip(cols, chunk.iterrows()):
            icon = icon_map.get(item["Kategori"], "🍽️")
            with col:
                st.markdown(
                    f"""
                    <div style="border:1px solid #E0E0E0; border-radius:14px; padding:18px; margin-bottom:14px;">
                        <div style="font-size:38px;">{icon}</div>
                        <h4 style="margin-bottom:2px;">{item['Nama Menu']}</h4>
                        <span style="color:#777; font-size:13px;">{item['Kategori']}</span>
                        <h3 style="color:#2E5339; margin-top:8px;">Rp {item['Harga Jual (Rp)']:,.0f}</h3>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    st.markdown("---")
    st.subheader("📋 Tabel Lengkap Menu")
    st.dataframe(menu_show[["Nama Menu", "Kategori", "Harga Jual (Rp)"]].reset_index(drop=True), use_container_width=True)


# ============================================================================
# HALAMAN: DATA TRANSAKSI
# ============================================================================
def halaman_transaksi():
    st.title("📋 Data Transaksi")
    st.markdown("Data mentah seluruh transaksi penjualan sepanjang tahun 2025.")

    col1, col2, col3 = st.columns(3)
    with col1:
        tgl_mulai = st.date_input("Dari Tanggal", df["Tanggal"].min().date())
    with col2:
        tgl_akhir = st.date_input("Sampai Tanggal", df["Tanggal"].max().date())
    with col3:
        cari = st.text_input("🔎 Cari nama pelanggan / menu")

    df_f = df[(df["Tanggal"].dt.date >= tgl_mulai) & (df["Tanggal"].dt.date <= tgl_akhir)]
    if cari:
        mask = (
            df_f["Nama Pelanggan"].str.contains(cari, case=False, na=False)
            | df_f["Nama Menu"].str.contains(cari, case=False, na=False)
        )
        df_f = df_f[mask]

    st.markdown(f"**{len(df_f):,} baris ditemukan**")
    st.dataframe(
        df_f[
            ["ID Transaksi", "Tanggal", "Jam", "Nama Menu", "Kategori", "Jumlah",
             "Harga Satuan (Rp)", "Total Harga (Rp)", "Nama Pelanggan",
             "Metode Pembayaran", "Jenis Pesanan"]
        ].sort_values("Tanggal", ascending=False),
        use_container_width=True, height=450,
    )

    csv_data = df_f.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Unduh Data Terfilter (CSV)", data=csv_data, file_name="transaksi_filtered.csv", mime="text/csv")


# ============================================================================
# HALAMAN: TIM KAMI
# ============================================================================
def halaman_tim():
    st.title("👥 Tim Kami")
    st.markdown("Tim profesional di balik kelezatan Restoran Nusantara Rasa.")

    divisi_list = ["Semua"] + sorted(karyawan_df["Divisi"].unique())
    divisi_pilihan = st.selectbox("Filter Divisi", divisi_list)
    show = karyawan_df if divisi_pilihan == "Semua" else karyawan_df[karyawan_df["Divisi"] == divisi_pilihan]

    icon_map = {
        "Manajemen": "🧑‍💼", "Dapur": "👨‍🍳", "Kasir": "🧾",
        "Pelayanan": "🧑‍🍽️", "Kebersihan": "🧹", "Keamanan": "🛡️", "Delivery": "🛵",
    }

    n_cols = 4
    chunks = [show.iloc[i:i + n_cols] for i in range(0, len(show), n_cols)]
    for chunk in chunks:
        cols = st.columns(n_cols)
        for col, (_, p) in zip(cols, chunk.iterrows()):
            icon = icon_map.get(p["Divisi"], "🧑")
            with col:
                st.markdown(
                    f"""
                    <div style="border:1px solid #E0E0E0; border-radius:14px; padding:16px; text-align:center; margin-bottom:12px;">
                        <div style="font-size:42px;">{icon}</div>
                        <b>{p['Nama Karyawan']}</b><br>
                        <span style="color:#2E5339;">{p['Posisi']}</span><br>
                        <span style="color:#777; font-size:13px;">{p['Divisi']}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    st.markdown("---")
    st.subheader("📋 Tabel Lengkap Karyawan")
    st.dataframe(show[["Nama Karyawan", "Posisi", "Divisi", "Tanggal Bergabung"]].reset_index(drop=True), use_container_width=True)


# ============================================================================
# HALAMAN: TENTANG KAMI
# ============================================================================
def halaman_tentang():
    st.title("ℹ️ Tentang Kami")
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown(
            """
            ### Restoran Nusantara Rasa

            Didirikan untuk menghadirkan kekayaan rasa kuliner Nusantara dalam satu
            tempat, **Restoran Nusantara Rasa** menyajikan hidangan autentik mulai
            dari Nasi Goreng Spesial, Rendang Sapi, hingga Sop Buntut — dimasak
            dengan resep tradisional dan bahan segar setiap hari.

            Website ini dibangun sebagai bagian dari **tugas analisis & visualisasi
            data**, menampilkan data penjualan, menu, dan tim restoran secara
            transparan dan interaktif menggunakan **Streamlit**.

            #### Jam Operasional
            - Senin – Jumat: 10.00 – 22.00
            - Sabtu – Minggu: 09.00 – 23.00

            #### Kontak
            - 📍 Jl. Nusantara Raya No. 17, Surabaya
            - 📞 (031) 123-4567
            - ✉️ halo@nusantararasa.id
            """
        )
    with col2:
        st.markdown(
            """
            <div style="border:1px solid #E0E0E0; border-radius:14px; padding:24px; text-align:center;">
                <div style="font-size:80px;">🍽️</div>
                <h4>Nusantara Rasa</h4>
                <p style="color:#777;">Cita rasa autentik, data yang transparan</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ============================================================================
# ROUTER
# ============================================================================
if halaman == "🏠 Beranda":
    halaman_beranda()
elif halaman == "📊 Dashboard":
    halaman_dashboard()
elif halaman == "🍱 Menu":
    halaman_menu()
elif halaman == "📋 Data Transaksi":
    halaman_transaksi()
elif halaman == "👥 Tim Kami":
    halaman_tim()
elif halaman == "ℹ️ Tentang Kami":
    halaman_tentang()

st.markdown("---")
st.caption("Website ini dibuat dengan Streamlit, Pandas, dan Plotly.")
