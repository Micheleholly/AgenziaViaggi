import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
import folium
from streamlit_folium import st_folium
import math

# =============================================================================
# CONFIGURAZIONE PAGINA
# =============================================================================
st.set_page_config(
    layout="wide",
    page_title="🌍 Travel QP Analyzer",
    page_icon="✈️",
    initial_sidebar_state="expanded"
)

# CSS personalizzato per card e badge
st.markdown("""
<style>
    .safe-badge {
        background-color: #28a745;
        color: white;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: bold;
        display: inline-block;
    }
    .card-mese {
        background-color: #f0f2f6;
        border-radius: 15px;
        padding: 15px;
        margin: 5px;
        text-align: center;
        transition: 0.3s;
    }
    .card-mese:hover {
        transform: scale(1.02);
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }
    .metric-green {
        background-color: #d4edda;
        padding: 10px;
        border-radius: 10px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# =============================================================================
# DATABASE DESTINAZIONI (almeno 40 mete, nessuna in zona conflitto)
# =============================================================================
CONFLICT_ZONES = [
    "Russia", "Ucraina", "Sudan", "Somalia", "Yemen", "Siria", "Afghanistan",
    "Myanmar", "Haiti", "Mali", "Niger", "Burkina Faso", "Libia", "Palestina",
    "Israele", "Libano", "Congo", "Etiopia", "Ucraina"
]

destinazioni_raw = [
    # EUROPA
    {"nome": "Algarve", "paese": "Portogallo", "continente": "Europa", "lat": 37.019, "lon": -7.930,
     "costo_volo": 150, "costo_hotel": 80, "costo_pensione": 120, "costo_daily": 40,
     "mesi_migliori": [5,6,7,8,9,10], "sicurezza": 9, "qualita": 9, "infrastrutture": 8, "tipo": "mare", "visto": False, "distanza_volo": 2.5},
    {"nome": "Creta", "paese": "Grecia", "continente": "Europa", "lat": 35.240, "lon": 24.809,
     "costo_volo": 180, "costo_hotel": 90, "costo_pensione": 130, "costo_daily": 45,
     "mesi_migliori": [5,6,7,8,9,10], "sicurezza": 8, "qualita": 9, "infrastrutture": 8, "tipo": "mare", "visto": False, "distanza_volo": 2},
    {"nome": "Riviera Albanese", "paese": "Albania", "continente": "Europa", "lat": 40.081, "lon": 19.750,
     "costo_volo": 120, "costo_hotel": 55, "costo_pensione": 80, "costo_daily": 30,
     "mesi_migliori": [6,7,8,9], "sicurezza": 7, "qualita": 8, "infrastrutture": 6, "tipo": "mare", "visto": False, "distanza_volo": 1.5},
    {"nome": "Budva", "paese": "Montenegro", "continente": "Europa", "lat": 42.285, "lon": 18.842,
     "costo_volo": 140, "costo_hotel": 70, "costo_pensione": 100, "costo_daily": 35,
     "mesi_migliori": [6,7,8,9], "sicurezza": 7.5, "qualita": 8, "infrastrutture": 7, "tipo": "mare", "visto": False, "distanza_volo": 1.5},
    {"nome": "Sunny Beach", "paese": "Bulgaria", "continente": "Europa", "lat": 42.692, "lon": 27.705,
     "costo_volo": 130, "costo_hotel": 50, "costo_pensione": 75, "costo_daily": 25,
     "mesi_migliori": [6,7,8,9], "sicurezza": 7, "qualita": 7, "infrastrutture": 6, "tipo": "mare", "visto": False, "distanza_volo": 1.5},
    {"nome": "Dubrovnik", "paese": "Croazia", "continente": "Europa", "lat": 42.650, "lon": 18.094,
     "costo_volo": 200, "costo_hotel": 110, "costo_pensione": 150, "costo_daily": 50,
     "mesi_migliori": [5,6,7,8,9], "sicurezza": 8.5, "qualita": 9, "infrastrutture": 8, "tipo": "città", "visto": False, "distanza_volo": 2},
    {"nome": "Reykjavik", "paese": "Islanda", "continente": "Europa", "lat": 64.147, "lon": -21.940,
     "costo_volo": 250, "costo_hotel": 180, "costo_pensione": 220, "costo_daily": 100,
     "mesi_migliori": [6,7,8], "sicurezza": 9.5, "qualita": 9.5, "infrastrutture": 9, "tipo": "natura", "visto": False, "distanza_volo": 3.5},
    {"nome": "Krakow", "paese": "Polonia", "continente": "Europa", "lat": 50.064, "lon": 19.945,
     "costo_volo": 100, "costo_hotel": 65, "costo_pensione": 90, "costo_daily": 30,
     "mesi_migliori": [5,6,7,8,9,12], "sicurezza": 8, "qualita": 8.5, "infrastrutture": 8, "tipo": "città", "visto": False, "distanza_volo": 1.8},
    {"nome": "Barcellona", "paese": "Spagna", "continente": "Europa", "lat": 41.385, "lon": 2.173,
     "costo_volo": 120, "costo_hotel": 110, "costo_pensione": 150, "costo_daily": 60,
     "mesi_migliori": [5,6,7,8,9], "sicurezza": 8, "qualita": 9, "infrastrutture": 9, "tipo": "città", "visto": False, "distanza_volo": 1.8},
    {"nome": "Lisbona", "paese": "Portogallo", "continente": "Europa", "lat": 38.722, "lon": -9.139,
     "costo_volo": 140, "costo_hotel": 100, "costo_pensione": 130, "costo_daily": 55,
     "mesi_migliori": [4,5,6,7,8,9,10], "sicurezza": 8.5, "qualita": 9, "infrastrutture": 8, "tipo": "città", "visto": False, "distanza_volo": 2},
    {"nome": "Praga", "paese": "Rep. Ceca", "continente": "Europa", "lat": 50.075, "lon": 14.437,
     "costo_volo": 90, "costo_hotel": 80, "costo_pensione": 110, "costo_daily": 40,
     "mesi_migliori": [5,6,7,8,9,12], "sicurezza": 8.5, "qualita": 9, "infrastrutture": 8, "tipo": "città", "visto": False, "distanza_volo": 1.5},
    {"nome": "Budapest", "paese": "Ungheria", "continente": "Europa", "lat": 47.497, "lon": 19.040,
     "costo_volo": 80, "costo_hotel": 75, "costo_pensione": 100, "costo_daily": 35,
     "mesi_migliori": [5,6,7,8,9,12], "sicurezza": 8, "qualita": 8.5, "infrastrutture": 8, "tipo": "città", "visto": False, "distanza_volo": 1.5},
    # ASIA
    {"nome": "Chiang Mai", "paese": "Thailandia", "continente": "Asia", "lat": 18.788, "lon": 98.985,
     "costo_volo": 750, "costo_hotel": 40, "costo_pensione": 60, "costo_daily": 20,
     "mesi_migliori": [11,12,1,2,3], "sicurezza": 8, "qualita": 9, "infrastrutture": 7, "tipo": "cultura", "visto": True, "distanza_volo": 10},
    {"nome": "Hoi An", "paese": "Vietnam", "continente": "Asia", "lat": 15.880, "lon": 108.338,
     "costo_volo": 700, "costo_hotel": 35, "costo_pensione": 55, "costo_daily": 18,
     "mesi_migliori": [2,3,4,5,8,9], "sicurezza": 7.5, "qualita": 9, "infrastrutture": 6, "tipo": "cultura", "visto": True, "distanza_volo": 11},
    {"nome": "Bali", "paese": "Indonesia", "continente": "Asia", "lat": -8.340, "lon": 115.092,
     "costo_volo": 800, "costo_hotel": 50, "costo_pensione": 80, "costo_daily": 25,
     "mesi_migliori": [4,5,6,7,8,9], "sicurezza": 7, "qualita": 9, "infrastrutture": 7, "tipo": "mare", "visto": True, "distanza_volo": 14},
    {"nome": "Tbilisi", "paese": "Georgia", "continente": "Asia", "lat": 41.715, "lon": 44.827,
     "costo_volo": 250, "costo_hotel": 45, "costo_pensione": 70, "costo_daily": 20,
     "mesi_migliori": [5,6,7,8,9,10], "sicurezza": 7, "qualita": 8, "infrastrutture": 7, "tipo": "città", "visto": False, "distanza_volo": 3.5},
    {"nome": "Osaka", "paese": "Giappone", "continente": "Asia", "lat": 34.693, "lon": 135.502,
     "costo_volo": 900, "costo_hotel": 100, "costo_pensione": 140, "costo_daily": 60,
     "mesi_migliori": [3,4,10,11], "sicurezza": 9.5, "qualita": 9.5, "infrastrutture": 10, "tipo": "città", "visto": True, "distanza_volo": 12},
    {"nome": "Galle", "paese": "Sri Lanka", "continente": "Asia", "lat": 6.053, "lon": 80.221,
     "costo_volo": 750, "costo_hotel": 45, "costo_pensione": 65, "costo_daily": 20,
     "mesi_migliori": [12,1,2,3,7,8], "sicurezza": 6.5, "qualita": 8, "infrastrutture": 6, "tipo": "mare", "visto": True, "distanza_volo": 10},
    {"nome": "Tokyo", "paese": "Giappone", "continente": "Asia", "lat": 35.676, "lon": 139.650,
     "costo_volo": 950, "costo_hotel": 110, "costo_pensione": 150, "costo_daily": 70,
     "mesi_migliori": [3,4,10,11], "sicurezza": 9.5, "qualita": 9.5, "infrastrutture": 10, "tipo": "città", "visto": True, "distanza_volo": 12},
    # AFRICA
    {"nome": "Marrakech", "paese": "Marocco", "continente": "Africa", "lat": 31.629, "lon": -7.981,
     "costo_volo": 180, "costo_hotel": 60, "costo_pensione": 85, "costo_daily": 30,
     "mesi_migliori": [3,4,5,9,10,11], "sicurezza": 6, "qualita": 8, "infrastrutture": 6, "tipo": "città", "visto": False, "distanza_volo": 3},
    {"nome": "Zanzibar", "paese": "Tanzania", "continente": "Africa", "lat": -6.166, "lon": 39.199,
     "costo_volo": 700, "costo_hotel": 90, "costo_pensione": 130, "costo_daily": 45,
     "mesi_migliori": [6,7,8,9,12,1,2], "sicurezza": 6.5, "qualita": 8, "infrastrutture": 5, "tipo": "mare", "visto": True, "distanza_volo": 8},
    {"nome": "Mombasa", "paese": "Kenya", "continente": "Africa", "lat": -4.043, "lon": 39.668,
     "costo_volo": 680, "costo_hotel": 80, "costo_pensione": 120, "costo_daily": 40,
     "mesi_migliori": [1,2,7,8,9,12], "sicurezza": 5.5, "qualita": 8, "infrastrutture": 5, "tipo": "mare", "visto": True, "distanza_volo": 7.5},
    {"nome": "Città del Capo", "paese": "Sudafrica", "continente": "Africa", "lat": -33.924, "lon": 18.424,
     "costo_volo": 800, "costo_hotel": 85, "costo_pensione": 120, "costo_daily": 45,
     "mesi_migliori": [11,12,1,2,3], "sicurezza": 6, "qualita": 9, "infrastrutture": 8, "tipo": "città", "visto": True, "distanza_volo": 11},
    {"nome": "Hurghada", "paese": "Egitto", "continente": "Africa", "lat": 27.257, "lon": 33.812,
     "costo_volo": 220, "costo_hotel": 55, "costo_pensione": 85, "costo_daily": 25,
     "mesi_migliori": [3,4,5,9,10,11], "sicurezza": 6, "qualita": 7, "infrastrutture": 6, "tipo": "mare", "visto": True, "distanza_volo": 3.5},
    # AMERICHE
    {"nome": "Yucatan", "paese": "Messico", "continente": "Americhe", "lat": 20.709, "lon": -89.094,
     "costo_volo": 750, "costo_hotel": 80, "costo_pensione": 110, "costo_daily": 40,
     "mesi_migliori": [11,12,1,2,3,4], "sicurezza": 6.5, "qualita": 9, "infrastrutture": 7, "tipo": "mare", "visto": True, "distanza_volo": 11},
    {"nome": "Cartagena", "paese": "Colombia", "continente": "Americhe", "lat": 10.391, "lon": -75.480,
     "costo_volo": 700, "costo_hotel": 70, "costo_pensione": 100, "costo_daily": 35,
     "mesi_migliori": [12,1,2,3,4], "sicurezza": 6, "qualita": 8.5, "infrastrutture": 6, "tipo": "città", "visto": True, "distanza_volo": 11},
    {"nome": "Cusco", "paese": "Perù", "continente": "Americhe", "lat": -13.531, "lon": -71.967,
     "costo_volo": 850, "costo_hotel": 65, "costo_pensione": 95, "costo_daily": 30,
     "mesi_migliori": [4,5,6,7,8,9,10], "sicurezza": 6.5, "qualita": 9, "infrastrutture": 6, "tipo": "montagna", "visto": True, "distanza_volo": 13},
    {"nome": "Costa Rica", "paese": "Costa Rica", "continente": "Americhe", "lat": 10.274, "lon": -85.570,
     "costo_volo": 800, "costo_hotel": 90, "costo_pensione": 130, "costo_daily": 45,
     "mesi_migliori": [12,1,2,3,4,5,6,7], "sicurezza": 7.5, "qualita": 9, "infrastrutture": 7, "tipo": "natura", "visto": True, "distanza_volo": 11},
    {"nome": "Fortaleza", "paese": "Brasile", "continente": "Americhe", "lat": -3.717, "lon": -38.543,
     "costo_volo": 850, "costo_hotel": 65, "costo_pensione": 95, "costo_daily": 30,
     "mesi_migliori": [8,9,10,11,12,1], "sicurezza": 6, "qualita": 8, "infrastrutture": 6, "tipo": "mare", "visto": True, "distanza_volo": 10},
    # ALTRI (Oceania, extra)
    {"nome": "Sydney", "paese": "Australia", "continente": "Oceania", "lat": -33.868, "lon": 151.209,
     "costo_volo": 1500, "costo_hotel": 140, "costo_pensione": 190, "costo_daily": 80,
     "mesi_migliori": [9,10,11,12,1,2,3], "sicurezza": 9, "qualita": 9, "infrastrutture": 9, "tipo": "città", "visto": True, "distanza_volo": 22},
    {"nome": "Queenstown", "paese": "Nuova Zelanda", "continente": "Oceania", "lat": -45.031, "lon": 168.662,
     "costo_volo": 1600, "costo_hotel": 150, "costo_pensione": 200, "costo_daily": 90,
     "mesi_migliori": [12,1,2,3,6,7,8], "sicurezza": 9, "qualita": 9, "infrastrutture": 8, "tipo": "montagna", "visto": True, "distanza_volo": 24},
    {"nome": "Istanbul", "paese": "Turchia", "continente": "Europa", "lat": 41.008, "lon": 28.978,
     "costo_volo": 180, "costo_hotel": 70, "costo_pensione": 100, "costo_daily": 35,
     "mesi_migliori": [4,5,6,7,8,9,10], "sicurezza": 6.5, "qualita": 8, "infrastrutture": 7, "tipo": "città", "visto": True, "distanza_volo": 2.5},
    {"nome": "Santorini", "paese": "Grecia", "continente": "Europa", "lat": 36.393, "lon": 25.461,
     "costo_volo": 220, "costo_hotel": 140, "costo_pensione": 180, "costo_daily": 60,
     "mesi_migliori": [5,6,7,8,9,10], "sicurezza": 8, "qualita": 9.5, "infrastrutture": 7, "tipo": "mare", "visto": False, "distanza_volo": 2.5},
    {"nome": "Split", "paese": "Croazia", "continente": "Europa", "lat": 43.508, "lon": 16.440,
     "costo_volo": 190, "costo_hotel": 100, "costo_pensione": 140, "costo_daily": 45,
     "mesi_migliori": [6,7,8,9], "sicurezza": 8, "qualita": 8.5, "infrastrutture": 8, "tipo": "mare", "visto": False, "distanza_volo": 2},
    {"nome": "Malta", "paese": "Malta", "continente": "Europa", "lat": 35.937, "lon": 14.375,
     "costo_volo": 100, "costo_hotel": 90, "costo_pensione": 120, "costo_daily": 45,
     "mesi_migliori": [4,5,6,7,8,9,10], "sicurezza": 8.5, "qualita": 8, "infrastrutture": 8, "tipo": "mare", "visto": False, "distanza_volo": 1.8},
    {"nome": "Namibia (Swakopmund)", "paese": "Namibia", "continente": "Africa", "lat": -22.679, "lon": 14.528,
     "costo_volo": 1000, "costo_hotel": 85, "costo_pensione": 120, "costo_daily": 40,
     "mesi_migliori": [5,6,7,8,9,10], "sicurezza": 7, "qualita": 8.5, "infrastrutture": 6, "tipo": "natura", "visto": True, "distanza_volo": 11},
    {"nome": "Quito", "paese": "Ecuador", "continente": "Americhe", "lat": -0.180, "lon": -78.467,
     "costo_volo": 900, "costo_hotel": 60, "costo_pensione": 90, "costo_daily": 30,
     "mesi_migliori": [6,7,8,9,10], "sicurezza": 6.5, "qualita": 8, "infrastrutture": 6, "tipo": "montagna", "visto": True, "distanza_volo": 13},
    {"nome": "Seoul", "paese": "Corea del Sud", "continente": "Asia", "lat": 37.566, "lon": 126.978,
     "costo_volo": 850, "costo_hotel": 85, "costo_pensione": 120, "costo_daily": 50,
     "mesi_migliori": [4,5,6,9,10,11], "sicurezza": 9, "qualita": 9, "infrastrutture": 9, "tipo": "città", "visto": True, "distanza_volo": 11},
    {"nome": "Vancouver", "paese": "Canada", "continente": "Americhe", "lat": 49.282, "lon": -123.120,
     "costo_volo": 700, "costo_hotel": 130, "costo_pensione": 170, "costo_daily": 70,
     "mesi_migliori": [6,7,8,9], "sicurezza": 9.5, "qualita": 9, "infrastrutture": 9, "tipo": "natura", "visto": True, "distanza_volo": 10},
    {"nome": "Bangkok", "paese": "Thailandia", "continente": "Asia", "lat": 13.736, "lon": 100.523,
     "costo_volo": 720, "costo_hotel": 50, "costo_pensione": 75, "costo_daily": 25,
     "mesi_migliori": [11,12,1,2], "sicurezza": 7, "qualita": 8.5, "infrastrutture": 7, "tipo": "città", "visto": True, "distanza_volo": 11},
]

# Esclusione zone di conflitto
destinazioni = [d for d in destinazioni_raw if d["paese"] not in CONFLICT_ZONES]
df = pd.DataFrame(destinazioni)
df.rename(columns={
    "costo_volo": "costo_medio_volo_da_italia",
    "costo_hotel": "costo_medio_hotel_notte",
    "costo_pensione": "costo_pensione_completa_notte",
    "costo_daily": "costo_vita_quotidiano",
    "sicurezza": "score_sicurezza",
    "qualita": "score_qualita_esperienze",
    "infrastrutture": "score_infrastrutture",
    "tipo": "tipo_destinazione",
    "visto": "richiede_visto_EU",
    "distanza_volo": "distanza_da_italia_ore_volo",
}, inplace=True)

# =============================================================================
# FUNZIONI DI SUPPORTO
# =============================================================================
def calcola_costo_totale(row, notti, include_volo, pensione_completa):
    """Calcola il costo totale stimato per una destinazione"""
    if pensione_completa:
        costo_alloggio_giorno = row["costo_pensione_completa_notte"]
        costo_vitto = 0  # già incluso
    else:
        costo_alloggio_giorno = row["costo_medio_hotel_notte"]
        costo_vitto = row["costo_vita_quotidiano"]
    totale_alloggio_vitto = (costo_alloggio_giorno + costo_vitto) * notti
    volo = row["costo_medio_volo_da_italia"] if include_volo else 0
    return totale_alloggio_vitto + volo

def calcola_qp_score(row, costo_totale, min_cost, max_cost, mese_partenza):
    """Calcola score qualità/prezzo secondo formula"""
    if max_cost == min_cost:
        costo_norm = 1.0
    else:
        costo_norm = (costo_totale - min_cost) / (max_cost - min_cost)
    # bonus stagione
    if mese_partenza in row["mesi_migliori"]:
        bonus_stagione = 1.5
    else:
        bonus_stagione = 0
    numerator = (row["score_qualita_esperienze"] * 0.35 +
                 row["score_sicurezza"] * 0.30 +
                 row["score_infrastrutture"] * 0.20 +
                 bonus_stagione * 0.15)
    # evitare divisione per zero
    if costo_norm == 0:
        return numerator / 0.001
    return numerator / costo_norm

@st.cache_data
def get_filtered_df(notti, include_volo, pensione_completa, budget, tipi_selezionati, continente, solo_senza_visto, mese_partenza):
    """Applica tutti i filtri tranne budget (che richiede costo) e restituisce df arricchito con costo e qp score"""
    df_f = df.copy()
    # Filtri base
    if tipi_selezionati:
        df_f = df_f[df_f["tipo_destinazione"].isin(tipi_selezionati)]
    if continente != "Tutti":
        df_f = df_f[df_f["continente"] == continente]
    if solo_senza_visto:
        df_f = df_f[df_f["richiede_visto_EU"] == False]
    
    if df_f.empty:
        return df_f
    # Calcolo costo totale
    df_f["costo_totale"] = df_f.apply(lambda r: calcola_costo_totale(r, notti, include_volo, pensione_completa), axis=1)
    # Filtro budget
    df_f = df_f[df_f["costo_totale"] <= budget]
    if df_f.empty:
        return df_f
    # Normalizzazione costi e calcolo QP
    min_c = df_f["costo_totale"].min()
    max_c = df_f["costo_totale"].max()
    df_f["qp_score"] = df_f.apply(lambda r: calcola_qp_score(r, r["costo_totale"], min_c, max_c, mese_partenza), axis=1)
    return df_f.sort_values("qp_score", ascending=False)

def get_best_for_month(df_base, mese, notti, include_volo, pensione_completa, budget, tipi_selezionati, continente, solo_senza_visto):
    """Trova la destinazione migliore per un dato mese"""
    # Ricostruisce filtro con mese specifico per il bonus
    df_mese = df_base.copy()
    if tipi_selezionati:
        df_mese = df_mese[df_mese["tipo_destinazione"].isin(tipi_selezionati)]
    if continente != "Tutti":
        df_mese = df_mese[df_mese["continente"] == continente]
    if solo_senza_visto:
        df_mese = df_mese[df_mese["richiede_visto_EU"] == False]
    if df_mese.empty:
        return None
    df_mese["costo_totale"] = df_mese.apply(lambda r: calcola_costo_totale(r, notti, include_volo, pensione_completa), axis=1)
    df_mese = df_mese[df_mese["costo_totale"] <= budget]
    if df_mese.empty:
        return None
    min_c = df_mese["costo_totale"].min()
    max_c = df_mese["costo_totale"].max()
    df_mese["qp_score"] = df_mese.apply(lambda r: calcola_qp_score(r, r["costo_totale"], min_c, max_c, mese), axis=1)
    best = df_mese.loc[df_mese["qp_score"].idxmax()]
    return best

# =============================================================================
# INTERFACCIA STREAMLIT
# =============================================================================
st.title("🌍 Travel Quality-Price Analyzer")
st.markdown("Scopri la destinazione perfetta per i prossimi 12 mesi ottimizzando qualità/prezzo ed evitando zone a rischio geopolitico.")

oggi = date.today()

# SIDEBAR FILTRI
with st.sidebar:
    st.header("⚙️ Filtri di ricerca")
    budget_totale = st.slider("💰 Budget totale (€)", 500, 10000, 3000, 100)
    tipo_dest = st.multiselect("🏝️ Tipo destinazione", options=["mare", "montagna", "città", "natura", "cultura"], default=[])
    continente_sel = st.selectbox("🌎 Continente", ["Tutti", "Europa", "Asia", "Africa", "Americhe", "Oceania"])
    include_volo = st.toggle("✈️ Includi volo da Italia", value=True)
    solo_pensione = st.toggle("🍽️ Solo pensione completa", value=False)
    solo_senza_visto = st.toggle("🛂 Solo paesi senza visto per EU", value=False)
    data_partenza = st.date_input("📅 Partenza prevista", oggi)
    durata_notti = st.slider("🏨 Durata soggiorno (notti)", 3, 21, 7)
    
    # estrai mese di partenza
    mese_partenza_int = data_partenza.month

# Applica filtri principali (senza budget? lo fa get_filtered_df)
df_filtrato = get_filtered_df(durata_notti, include_volo, solo_pensione, budget_totale, tipo_dest, continente_sel, solo_senza_visto, mese_partenza_int)

# =============================================================================
# MAIN PANEL - 4 TAB
# =============================================================================
tab1, tab2, tab3, tab4 = st.tabs(["🏆 Top Destinazioni", "🗺️ Mappa Interattiva", "📅 Calendario 12 Mesi", "📊 Confronta Destinazioni"])

with tab1:
    st.subheader("Classifica delle migliori destinazioni per il tuo viaggio")
    if df_filtrato.empty:
        st.warning("Nessuna destinazione trovata con i filtri selezionati. Prova ad aumentare il budget o rilassare i filtri.")
    else:
        col1, col2, col3 = st.columns(3)
        best_qp = df_filtrato.iloc[0]
        cheapest = df_filtrato.loc[df_filtrato["costo_totale"].idxmin()]
        safest = df_filtrato.loc[df_filtrato["score_sicurezza"].idxmax()]
        col1.metric("🏅 Miglior QP Score", f"{best_qp['qp_score']:.2f}", best_qp["nome"])
        col2.metric("💶 Più economica", f"{cheapest['costo_totale']:.0f} €", cheapest["nome"])
        col3.metric("🛡️ Più sicura", f"Score {safest['score_sicurezza']}/10", safest["nome"])
        
        # Tabella top10
        top10 = df_filtrato.head(10).copy()
        top10["badge_sicurezza"] = top10["score_sicurezza"].apply(lambda x: "🟢 Zona sicura ✓" if x >= 7 else "🟡 Sicurezza media")
        top10["costo_formattato"] = top10["costo_totale"].apply(lambda x: f"{x:.0f} €")
        top10["qp_formattato"] = top10["qp_score"].apply(lambda x: f"{x:.2f}")
        
        # Colori condizionali per colonne
        def color_qp(val):
            if val >= 8: return "background-color: #28a745; color: white"
            elif val >= 5: return "background-color: #ffc107; color: black"
            else: return "background-color: #dc3545; color: white"
        
        st.dataframe(
            top10[["nome", "paese", "tipo_destinazione", "costo_formattato", "qp_formattato", "score_sicurezza", "badge_sicurezza"]],
            column_config={
                "nome": "Destinazione",
                "paese": "Paese",
                "tipo_destinazione": "Tipo",
                "costo_formattato": "Costo totale",
                "qp_formattato": "QP Score",
                "score_sicurezza": "Sicurezza",
                "badge_sicurezza": "Sicurezza Badge"
            },
            hide_index=True,
            use_container_width=True
        )
        for _, row in top10.iterrows():
            st.markdown(f"**{row['nome']}** - {row['badge_sicurezza']}")

with tab2:
    st.subheader("Mappa interattiva delle destinazioni consigliate")
    if not df_filtrato.empty:
        # Preparazione mappa Folium
        mappa = folium.Map(location=[20, 0], zoom_start=2, tiles="CartoDB positron")
        # Aggiungi marker per ogni destinazione con colore basato su QP score
        min_qp = df_filtrato["qp_score"].min()
        max_qp = df_filtrato["qp_score"].max()
        for _, row in df_filtrato.iterrows():
            # Colore: verde alto, rosso basso
            ratio = (row["qp_score"] - min_qp) / (max_qp - min_qp) if max_qp != min_qp else 0.5
            color = "#{:02x}{:02x}{:02x}".format(int(255 * (1-ratio)), int(255 * ratio), 0)
            popup_text = f"""
            <b>{row['nome']}</b><br>
            Paese: {row['paese']}<br>
            QP Score: {row['qp_score']:.2f}<br>
            Costo stimato: {row['costo_totale']:.0f}€<br>
            Sicurezza: {row['score_sicurezza']}/10
            """
            folium.Marker(
                location=[row["lat"], row["lon"]],
                popup=folium.Popup(popup_text, max_width=250),
                tooltip=row["nome"],
                icon=folium.Icon(color="green" if ratio > 0.66 else "orange" if ratio > 0.33 else "red", icon="plane", prefix="fa")
            ).add_to(mappa)
        st_folium(mappa, width=1000, height=500)
    else:
        st.info("Nessuna destinazione da mostrare sulla mappa. Modifica i filtri.")

with tab3:
    st.subheader("Calendario dinamico: miglior destinazione per ogni mese (prossimi 12 mesi)")
    oggi_dt = datetime.today()
    mesi_futuri = [(oggi_dt + timedelta(days=30*i)).replace(day=1) for i in range(1, 13)]
    cols = st.columns(4)
    for idx, mese_ref in enumerate(mesi_futuri):
        mese_num = mese_ref.month
        best = get_best_for_month(df, mese_num, durata_notti, include_volo, solo_pensione, budget_totale, tipo_dest, continente_sel, solo_senza_visto)
        with cols[idx % 4]:
            if best is not None:
                st.markdown(f"""
                <div class="card-mese">
                    <h4>{mese_ref.strftime('%B')}</h4>
                    <b>{best['nome']}</b><br>
                    {best['paese']}<br>
                    💶 {best['costo_totale']:.0f} €<br>
                    ⭐ QP {best['qp_score']:.2f}<br>
                    🏷️ {best['tipo_destinazione']}
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="card-mese">
                    <h4>{mese_ref.strftime('%B')}</h4>
                    <i>Nessuna meta disponibile<br>con i filtri attuali</i>
                </div>
                """, unsafe_allow_html=True)

with tab4:
    st.subheader("Confronto dettagliato tra destinazioni")
    if not df_filtrato.empty:
        opzioni_confronto = df_filtrato["nome"].tolist()
        selezionate = st.multiselect("Scegli 2-5 destinazioni da confrontare", opzioni_confronto, default=opzioni_confronto[:min(3, len(opzioni_confronto))])
        if len(selezionate) >= 2:
            df_compare = df_filtrato[df_filtrato["nome"].isin(selezionate)].copy()
            # Radar chart: normalizza valori 0-1
            attributi = ["score_qualita_esperienze", "score_sicurezza", "score_infrastrutture", "qp_score"]
            df_radar = df_compare[["nome"] + attributi].copy()
            for attr in attributi:
                max_val = df_radar[attr].max()
                if max_val > 0:
                    df_radar[attr] = df_radar[attr] / max_val
            fig = go.Figure()
            for _, row in df_radar.iterrows():
                fig.add_trace(go.Scatterpolar(
                    r=[row["score_qualita_esperienze"], row["score_sicurezza"], row["score_infrastrutture"], row["qp_score"]],
                    theta=["Qualità", "Sicurezza", "Infrastrutture", "QP Score"],
                    fill='toself',
                    name=row["nome"]
                ))
            fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0,1])), showlegend=True, title="Confronto normalizzato")
            st.plotly_chart(fig, use_container_width=True)
            
            # Tabella comparativa costi
            st.subheader("Breakdown costi stimati")
            df_costi = df_compare[["nome", "costo_totale", "costo_medio_volo_da_italia", "costo_medio_hotel_notte", "costo_pensione_completa_notte", "costo_vita_quotidiano"]].copy()
            df_costi.rename(columns={
                "costo_medio_volo_da_italia": "Volo A/R (€)",
                "costo_medio_hotel_notte": "Hotel/notte (€)",
                "costo_pensione_completa_notte": "Pensione completa/notte (€)",
                "costo_vita_quotidiano": "Spese giornaliere (€)"
            }, inplace=True)
            st.dataframe(df_costi, hide_index=True, use_container_width=True)
        else:
            st.info("Seleziona almeno 2 destinazioni per iniziare il confronto.")
    else:
        st.warning("Nessuna destinazione disponibile con i filtri correnti.")

# =============================================================================
# NOTE FINALI
# =============================================================================
st.sidebar.markdown("---")
st.sidebar.success("✅ Destinazioni geopoliticamente sicure (escluse zone di conflitto attivo secondo fonte Farnesina 2024-2025)")

# REQUIREMENTS:
# streamlit>=1.32
# pandas>=2.0
# numpy>=1.24
# plotly>=5.18
# folium>=0.14
# streamlit-folium>=0.15