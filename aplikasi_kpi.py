import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import requests
import io
import os

st.set_page_config(page_title="Facility Dashboard", layout="wide")

# ── CSS Custom Sidebar ──────────────────────────────────────────
st.markdown("""
    <style>
        [data-testid="stSidebar"] {
            background-color: #1e2a3a;
            min-width: 250px !important;
            max-width: 250px !important;
            resize: none !important;
        }
        [data-testid="stSidebar"] > div:first-child {
            min-width: 250px !important;
            max-width: 250px !important;
        }
        [data-testid="stSidebar"] * {
            color: #ffffff !important;
        }
        .sidebar-title {
            font-size: 13px;
            color: #aab4c4 !important;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 8px;
            padding-left: 4px;
        }
        div[data-testid="stRadio"] label {
            font-size: 15px !important;
            padding: 6px 10px;
            border-radius: 8px;
            display: block;
        }
        div[data-testid="stRadio"] label:hover {
            background-color: #2e3f55;
        }
    </style>
""", unsafe_allow_html=True)

# ── SIDEBAR ─────────────────────────────────────────────────────
with st.sidebar:
    if os.path.exists("logo.png"):
        st.image("logo.png", use_container_width=True)
    else:
        st.markdown("""
            <div style='text-align:center; padding: 16px 0 8px 0;'>
                <span style='font-size:40px;'>⚙️</span><br>
                <span style='font-size:14px; font-weight:bold; color:#aab4c4;'>HRM Electrical</span>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr style='border-color:#2e3f55; margin: 8px 0 16px 0;'>", unsafe_allow_html=True)
    st.markdown("<div class='sidebar-title'>Navigation</div>", unsafe_allow_html=True)

    menu = st.radio(
        label="",
        options=[
            "🏠  Home / Overview",
            "🔍  Equipment Breakdown Search",
            "📋  Data Log",
            "⚙️  Setting"
        ],
        index=0,
        label_visibility="collapsed"
    )

    st.markdown("<hr style='border-color:#2e3f55; margin: 16px 0 8px 0;'>", unsafe_allow_html=True)
    st.markdown("<div style='font-size:11px; color:#5a6a7a; text-align:center;'>v1.0 · Data realtime</div>", unsafe_allow_html=True)


# ── Helper: Load Data ────────────────────────────────────────────
@st.cache_data(ttl=5)
def muat_data_baru():
    st.write(df.columns.tolist())
    tautan_resmi = "https://docs.google.com/spreadsheets/d/1AWMk2xCkLc9_AqjbZQ6DvkGnxiQSVVf9PHMuXM56j50/export?format=csv&gid=0"
    response = requests.get(tautan_resmi, verify=False)
    response.raise_for_status()
    df = pd.read_csv(io.StringIO(response.text))

    df.columns = (
        df.columns
        .str.strip()
        .str.replace(r'[\n\r\t\xa0]', ' ', regex=True)
        .str.replace(r'\s+', ' ', regex=True)
        .str.strip()
    )
    df = df.dropna(subset=['No.'])

    for col in ['Facility', 'Equipment']:
        df[col] = (
            df[col].astype(str)
            .str.replace(r'[\n\r\t\xa0]', ' ', regex=True)
            .str.replace(r'\s+', ' ', regex=True)
            .str.strip().str.upper()
        )

    def bersihkan_waktu(nilai):
        if pd.isna(nilai): return 0
        try:
            potong = str(nilai).strip().split(':')
            if len(potong) >= 2:
                return int(potong[0]) * 60 + int(potong[1])
            return 0
        except:
            return 0

    df['Stop_Minutes'] = df['Stop time'].apply(bersihkan_waktu)
    return df


# ── Helper: Bar Chart ────────────────────────────────────────────
def buat_bar(x_vals, y_vals, title, y_label):
    warna = px.colors.qualitative.Plotly
    fig = go.Figure()
    for i, (x, y) in enumerate(zip(x_vals, y_vals)):
        fig.add_trace(go.Bar(
            x=[x], y=[y],
            name=str(x),
            marker_color=warna[i % len(warna)],
            text=[y], textposition='outside',
            showlegend=False
        ))
    fig.update_layout(
        title=title, yaxis_title=y_label,
        xaxis_tickangle=-30, bargap=0.2
    )
    return fig


# ── Load Data ────────────────────────────────────────────────────
try:
    df = muat_data_baru()

    kolom_wajib = ['No.', 'Date', 'Start time', 'End time', 'Stop time', 'Facility', 'Equipment']
    kolom_extra = [c for c in df.columns if c not in kolom_wajib and c != 'Stop_Minutes']
    kolom = kolom_wajib + kolom_extra


    # ════════════════════════════════════════════════════════════
    # 🏠 HOME / OVERVIEW
    # ════════════════════════════════════════════════════════════
    if menu == "🏠  Home / Overview":
        st.title("⚙️ HRM Electrical Facility Abnormality & Maintenance Dashboard")
        st.markdown("Data diperbarui secara *real-time* dari Google Spreadsheet.")
        st.markdown("---")

        total_kasus = len(df)
        total_menit = df['Stop_Minutes'].sum()
        downtime_teks = f"{total_menit // 60} hour {total_menit % 60} Minutes"

        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Total Breakdown Cases", f"{total_kasus} cases")
        c2.metric("Total Accumulated Downtime", downtime_teks)

        modus_fac = df['Facility'].mode()[0] if not df['Facility'].empty else "-"
        c3.metric("Most Frequent Problem Facility", modus_fac)

        modus_eqp = df['Equipment'].mode()[0] if not df['Equipment'].empty else "-"
        c4.metric("Most Frequent Problem Equipment", modus_eqp)

        if not df.empty:
            df_stop = df.groupby('Facility')['Stop_Minutes'].sum()
            longest_fac   = df_stop.idxmax()
            longest_menit = int(df_stop.max())
            longest_teks  = f"{longest_menit // 60}h {longest_menit % 60}m"
        else:
            longest_fac, longest_teks = "-", "-"
        c5.metric("Longest Stop Facility", longest_fac, delta=longest_teks, delta_color="inverse")

        st.markdown("---")

        g1, g2 = st.columns(2)
        with g1:
            st.subheader("📊 Total Downtime by Facility")
            df_fac = df.groupby('Facility')['Stop_Minutes'].sum().reset_index()
            df_fac.columns = ['Facility', 'Stop_Minutes']
            fig_bar = buat_bar(
                df_fac['Facility'].tolist(), df_fac['Stop_Minutes'].tolist(),
                title="Total Downtime by Facility", y_label="Downtime (Minutes)"
            )
            st.plotly_chart(fig_bar, use_container_width=True)

        with g2:
            st.subheader("🏭 Cases Based on Facility")
            df_fac_count = df['Facility'].value_counts().reset_index()
            df_fac_count.columns = ['Facility', 'Total']
            fig_pie = px.pie(
                df_fac_count, names='Facility', values='Total',
                hole=0.4, color_discrete_sequence=px.colors.qualitative.Plotly
            )
            st.plotly_chart(fig_pie, use_container_width=True)

        st.markdown("---")

        st.subheader("📈 Breakdown Trend per Facility (Over Time)")
        col_toggle1, _ = st.columns([1, 3])
        with col_toggle1:
            granularitas = st.radio("Tampilkan per:", options=["Daily", "Weekly", "Monthly"], horizontal=True)

        df_trend = df.copy()
        df_trend['Date'] = pd.to_datetime(df_trend['Date'], dayfirst=True, errors='coerce')
        df_trend = df_trend.dropna(subset=['Date'])

        if granularitas == "Daily":
            df_trend['Periode'] = df_trend['Date'].dt.to_period('D').dt.to_timestamp()
        elif granularitas == "Weekly":
            df_trend['Periode'] = df_trend['Date'].dt.to_period('W').dt.to_timestamp()
        else:
            df_trend['Periode'] = df_trend['Date'].dt.to_period('M').dt.to_timestamp()

        daftar_fac = sorted(df_trend['Facility'].unique().tolist())
        warna = px.colors.qualitative.Plotly

        tab1, tab2 = st.tabs(["📦 Number of Cases", "⏱️ Total Downtime (Minutes)"])
        with tab1:
            fig_cases = go.Figure()
            for i, fac in enumerate(daftar_fac):
                df_fac_trend = (
                    df_trend[df_trend['Facility'] == fac]
                    .groupby('Periode', as_index=False).size()
                    .rename(columns={'size': 'Cases'})
                )
                fig_cases.add_trace(go.Scatter(
                    x=df_fac_trend['Periode'], y=df_fac_trend['Cases'],
                    mode='lines+markers', name=fac,
                    line=dict(color=warna[i % len(warna)])
                ))
            fig_cases.update_layout(
                title=f"Breakdown Cases per Facility ({granularitas})",
                xaxis_title='Date', yaxis_title='Number of Cases',
                legend_title='Facility', hovermode='x unified'
            )
            st.plotly_chart(fig_cases, use_container_width=True)

        with tab2:
            fig_downtime = go.Figure()
            for i, fac in enumerate(daftar_fac):
                df_fac_down = (
                    df_trend[df_trend['Facility'] == fac]
                    .groupby('Periode', as_index=False)['Stop_Minutes'].sum()
                )
                fig_downtime.add_trace(go.Scatter(
                    x=df_fac_down['Periode'], y=df_fac_down['Stop_Minutes'],
                    mode='lines+markers', name=fac,
                    line=dict(color=warna[i % len(warna)])
                ))
            fig_downtime.update_layout(
                title=f"Total Downtime per Facility ({granularitas})",
                xaxis_title='Date', yaxis_title='Downtime (Minutes)',
                legend_title='Facility', hovermode='x unified'
            )
            st.plotly_chart(fig_downtime, use_container_width=True)


    # ════════════════════════════════════════════════════════════
    # 🔍 EQUIPMENT BREAKDOWN SEARCH
    # ════════════════════════════════════════════════════════════
    elif menu == "🔍  Equipment Breakdown Search":
        st.title("🔍 Equipment Breakdown Search by Facility")
        st.markdown("Pilih facility untuk melihat detail breakdown per equipment.")
        st.markdown("---")

        daftar_facility = sorted(df['Facility'].dropna().unique().tolist())
        pilihan_facility = st.selectbox(
            "Pilih atau ketik nama Facility:",
            options=["-- Pilih Facility --"] + daftar_facility,
            index=0
        )

        if pilihan_facility != "-- Pilih Facility --":
            df_filtered = df[df['Facility'] == pilihan_facility]

            total_kasus_fac   = len(df_filtered)
            total_menit_fac   = df_filtered['Stop_Minutes'].sum()
            downtime_fac_teks = f"{total_menit_fac // 60}h {total_menit_fac % 60}m"

            k1, k2, k3 = st.columns(3)
            k1.metric("Total Cases", f"{total_kasus_fac} cases")
            k2.metric("Total Downtime", downtime_fac_teks)
            k3.metric(
                "Most Problematic Equipment",
                df_filtered['Equipment'].mode()[0] if not df_filtered.empty else "-"
            )

            st.markdown("")
            ch1, ch2 = st.columns(2)
            with ch1:
                st.markdown(f"**📦 Cases per Equipment — {pilihan_facility}**")
                df_eqp_count = df_filtered['Equipment'].value_counts().reset_index()
                df_eqp_count.columns = ['Equipment', 'Cases']
                fig_count = buat_bar(
                    df_eqp_count['Equipment'].tolist(), df_eqp_count['Cases'].tolist(),
                    title=f"Number of Cases per Equipment ({pilihan_facility})", y_label="Cases"
                )
                st.plotly_chart(fig_count, use_container_width=True)

            with ch2:
                st.markdown(f"**⏱️ Total Downtime per Equipment — {pilihan_facility}**")
                df_eqp_down = (
                    df_filtered.groupby('Equipment', as_index=False)['Stop_Minutes']
                    .sum().sort_values('Stop_Minutes', ascending=False)
                )
                fig_down = buat_bar(
                    df_eqp_down['Equipment'].tolist(), df_eqp_down['Stop_Minutes'].tolist(),
                    title=f"Total Downtime per Equipment ({pilihan_facility})", y_label="Downtime (Minutes)"
                )
                st.plotly_chart(fig_down, use_container_width=True)

            st.markdown(f"**📋 Detail Log — {pilihan_facility}**")
            kolom_hapus = ['Failure Registration', 'Safety Gear', 'Column 1']
            kolom_detail = [c for c in kolom if c not in kolom_hapus]
            df_detail = df_filtered[kolom_detail].copy()
            df_detail['No.'] = df_detail['No.'].astype(str).str.replace('.0', '', regex=False)
            st.dataframe(df_detail, use_container_width=True, hide_index=True)


    # ════════════════════════════════════════════════════════════
    # 📋 DATA LOG
    # ════════════════════════════════════════════════════════════
    elif menu == "📋  Data Log":
        st.title("📋 Facility Breakdowns — Full Data Log")
        st.markdown("Tabel lengkap seluruh data breakdown dari Google Spreadsheet.")
        st.markdown("---")

        col_f1, col_f2 = st.columns(2)
        with col_f1:
            filter_facility = st.multiselect(
                "Filter by Facility:",
                options=sorted(df['Facility'].dropna().unique().tolist()),
                default=[]
            )
        with col_f2:
            filter_equipment = st.multiselect(
                "Filter by Equipment:",
                options=sorted(df['Equipment'].dropna().unique().tolist()),
                default=[]
            )

        df_log = df.copy()
        if filter_facility:
            df_log = df_log[df_log['Facility'].isin(filter_facility)]
        if filter_equipment:
            df_log = df_log[df_log['Equipment'].isin(filter_equipment)]

        st.markdown(f"**Total data ditampilkan: {len(df_log)} baris**")

        df_tampil = df_log[kolom].copy()
        df_tampil['No.'] = df_tampil['No.'].astype(str).str.replace('.0', '', regex=False)
        st.dataframe(
            df_tampil,
            use_container_width=True,
            hide_index=True,
            column_config={
                'No.': st.column_config.TextColumn('No.', width='small'),
            }
        )


    # ════════════════════════════════════════════════════════════
    # ⚙️ SETTING
    # ════════════════════════════════════════════════════════════
    elif menu == "⚙️  Setting":
        st.title("⚙️ Setting & Informasi Aplikasi")
        st.markdown("---")

        st.subheader("📌 Informasi Aplikasi")
        st.info("""
        **HRM Electrical Facility Abnormality & Maintenance Dashboard**
        - Versi         : 1.0
        - Sumber Data   : Google Spreadsheet (realtime)
        - Cache Refresh : setiap 5 detik
        - Framework     : Streamlit + Plotly
        """)

        st.subheader("🔗 Sumber Data")
        st.markdown("Data diambil dari Google Spreadsheet berikut:")
        st.code("https://docs.google.com/spreadsheets/d/1AWMk2xCkLc9_AqjbZQ6DvkGnxiQSVVf9PHMuXM56j50/export?format=csv&gid=0")

        st.subheader("🖼️ Logo")
        st.markdown("Letakkan file **`logo.png`** di folder yang sama dengan `app.py` untuk menampilkan logo di sidebar.")
        uploaded_logo = st.file_uploader("Upload Logo (PNG/JPG)", type=["png", "jpg", "jpeg"])
        if uploaded_logo:
            with open("logo.png", "wb") as f:
                f.write(uploaded_logo.read())
            st.success("✅ Logo berhasil disimpan! Restart Streamlit untuk melihat perubahan.")

        st.subheader("ℹ️ Panduan Menu")
        st.markdown("""
        | Menu | Fungsi |
        |------|--------|
        | 🏠 Home / Overview | KPI, chart downtime, pie chart, trend line |
        | 🔍 Equipment Breakdown Search | Analisis breakdown per facility & equipment |
        | 📋 Data Log | Tabel lengkap dengan filter facility & equipment |
        | ⚙️ Setting | Informasi aplikasi & upload logo |
        """)


except Exception as e:
    st.error(f"Gagal memproses data. Error: {e}")
    import traceback
    st.code(traceback.format_exc())
