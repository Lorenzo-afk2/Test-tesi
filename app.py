import streamlit as st        # Framework per l'interfaccia web interattiva
import pandas as pd        # Gestione tabelle e analisi dei dati
import numpy as np        # Statistica e calcoli numerici
import math        # Funzioni matematiche 
import os        # Controllo presenza file locali, style.css
import plotly.express as px        # Creazione grafici interattivi dello storico consumi

# 1. SETUP INIZIALE E COLLEGAMENTO CSS
# Configura titolo della scheda, layout a schermo intero e sidebar aperta all'avvio
st.set_page_config(page_title="HAVIConnect - Store", layout="wide", initial_sidebar_state="expanded")

# Carica il file style.css, se presente nella directory del progetto
if os.path.exists("style.css"):
    with open("style.css") as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)


# 2. SISTEMA DI AUTENTICAZIONE E MEMORIA (Carrello & Inventario)
# Inizializzazione delle variabili di sessione per mantenere lo stato tra i caricamenti
if 'autenticato' not in st.session_state:
    st.session_state['autenticato'] = False        # Stato di accesso dell'utente

if 'carrello' not in st.session_state:
    st.session_state['carrello'] = []        # Lista degli articoli aggiunti all'ordine

if 'mostra_carrello' not in st.session_state:
    st.session_state['mostra_carrello'] = False        # Visibilità del riepilogo carrello

if 'mostra_add_prodotto' not in st.session_state:
    st.session_state['mostra_add_prodotto'] = False        # Visibilità del modulo aggiunta prodotto

if 'mostra_del_prodotto' not in st.session_state:
    st.session_state['mostra_del_prodotto'] = False        # Visibilità del modulo eliminazione prodotto

# Funzioni di callback, collegate ai relativi pulsanti tramite il parametro on_click
def toggle_carrello():
    # Apre o chiude il pannello di riepilogo del carrello
    st.session_state['mostra_carrello'] = not st.session_state['mostra_carrello']

def toggle_add_prodotto():
    # Apre o chiude il pannello di inserimento e chiude automaticamente quello di cancellazione
    st.session_state['mostra_add_prodotto'] = not st.session_state['mostra_add_prodotto']
    st.session_state['mostra_del_prodotto'] = False

def toggle_del_prodotto():
    # Apre o chiude il pannello di cancellazione e chiude automaticamente quello di inserimento
    st.session_state['mostra_del_prodotto'] = not st.session_state['mostra_del_prodotto']
    st.session_state['mostra_add_prodotto'] = False

# Inizializzazione Inventario modificabile
# Salva in sessione il database iniziale delle giacenze, diviso in 4 DataFrame Pandas
# Uno per reparto, così da mantenere in memoria le modifiche effettuate dall'utente
if 'inventario' not in st.session_state:
    st.session_state['inventario'] = {
        # Reparto prodotti surgelati
        "❄️ Congelato": pd.DataFrame({
            "Prodotto": ["Hamburger di Manzo 4:1", "Hamburger di Manzo 7:1", "Hamburger di manzo 10:1", "Mc Fries", "McNugget di pollo"],
            "Scatole": [45, 32, 50, 80, 20],
            "Interni": [2, 1, 0, 4, 1],
            "Stato": ["🟢 Regolare", "🟢 Regolare", "🟢 Regolare", "🟢 Regolare", "🟡 Attenzione"]
        }),
        # Reparto prodotti freschi ad alta deperibilità
        "🥬 Fresco": pd.DataFrame({
            "Prodotto": ["Insalata Iceberg", "Insalata Batavia", "Mela", "Ananas", "Actimel"],
            "Scatole": [5, 8, 12, 4, 10],
            "Interni": [3, 0, 2, 1, 0],
            "Stato": ["🔴 Critico", "🟡 Attenzione", "🟢 Regolare", "🔴 Critico", "🟢 Regolare"]
        }),
        # Reparto packaging e materiale secco non deperibile
        "📦 Secco": pd.DataFrame({
            "Prodotto": ["Buste Manici", "Buste A", "Bicchieri 0.5", "Bicchieri 0.4", "Box Happy Meal"],
            "Scatole": [80, 120, 25, 40, 60],
            "Interni": [10, 5, 2, 8, 1],
            "Stato": ["🟢 Regolare", "🟢 Regolare", "🟢 Regolare", "🟢 Regolare", "🟢 Regolare"]
        }),
        # Reparto materiale di pulizia e consumabili operativi
        "🧹 Operativo": pd.DataFrame({
            "Prodotto": ["Filtri friggitrici", "Guanti in nitrile", "Sgrassatore Superfici", "Sgrassatore Pavimenti", "Stracci Banda Rossa"],
            "Scatole": [8, 2, 5, 4, 15],
            "Interni": [0, 1, 0, 1, 2],
            "Stato": ["🟢 Regolare", "🔴 Critico", "🟡 Attenzione", "🟡 Attenzione", "🟢 Regolare"]
        })
    }

# Schermata LOGIN
# Mostra il modulo di autenticazione solo finché l'utente non ha effettuato l'accesso
if not st.session_state['autenticato']:
    st.markdown("<br><br>", unsafe_allow_html=True)

    # Costruisce il modulo di login suddiviso in due colonne proporzionate
    with st.form("login_form"):
        col_left, col_right = st.columns([1.2, 2])

        # Colonna sinistra: pannello informativo formattato tramite style.css
        with col_left:
            st.markdown("""
                <div class="login-left-panel">
                    <div class="login-desc">Portale Ottimizzazione Scorte & Riordino Lotti</div>
                </div>
            """, unsafe_allow_html=True)

        # Colonna destra: intestazione, campi credenziali e pulsante di invio
        with col_right:
            st.markdown("""
                <div class="login-right-header">
                    <div class="login-title">Accesso Store Manager</div>
                </div>
            """, unsafe_allow_html=True)
            
            username = st.text_input("Codice Ristorante o ID Utente", value="")
            password = st.text_input("Chiave di Sicurezza (PIN / Password)", type="password", value="")
            
            submitted = st.form_submit_button("Accedi allo store")

        # Verifica delle credenziali alla pressione del pulsante 
        if submitted:
            if username == "IT-07100-SASSARI" and password == "RistoranteSS":
                st.session_state['autenticato'] = True
                st.rerun() # Ricarica la pagina per aprire subito la dashboard 
            else:
                st.error("❌ Credenziali errate. Riprova.")

    # Blocca l'esecuzione del resto del codice finché non vengono inserite le credenziali corrette
    st.stop() 

# 3. DATI IN MEMORIA E RANGE DI CONSUMO
# Catalogo completo degli articoli suddivisi per reparto
catalogo_prodotti = {
    "❄️ Congelato": ["Hamburger di Manzo 4:1", "Hamburger di Manzo 7:1", "Hamburger di manzo 10:1", "Mc Fries", "McNugget di pollo"],
    "🥬 Fresco": ["Insalata Iceberg", "Insalata Batavia", "Mela", "Ananas", "Actimel"],
    "📦 Secco": ["Buste Manici", "Buste A", "Bicchieri 0.5", "Bicchieri 0.4", "Box Happy Meal"],
    "🧹 Operativo": ["Filtri friggitrici", "Guanti in nitrile", "Sgrassatore Superfici", "Sgrassatore Pavimenti", "Stracci Banda Rossa"]
}

# Listino prezzi unitari per singola scatola in €, raggruppati per reparto
prezzi_prodotti = {
    # Congelato
    "Hamburger di Manzo 4:1": 70.00, "Hamburger di Manzo 7:1": 80.00, "Hamburger di manzo 10:1": 85.00, "Mc Fries": 50.00, "McNugget di pollo": 55.00,
    # Fresco
    "Insalata Iceberg": 30.00, "Insalata Batavia": 35.00, "Mela": 15.00, "Ananas": 6.00, "Actimel": 20.00,
    # Secco
    "Buste Manici": 45.00, "Buste A": 35.00, "Bicchieri 0.5": 55.00, "Bicchieri 0.4": 50.00, "Box Happy Meal": 70.00,
    # Operativo
    "Filtri friggitrici": 60.00, "Guanti in nitrile": 15.00, "Sgrassatore Superfici": 55.00, "Sgrassatore Pavimenti": 60.00, "Stracci Banda Rossa": 30.00
}

# Fasce di consumo giornaliero (min, max scatole) usate come base per la simulazione storica
range_consumi = {
    # Congelato
    "Hamburger di Manzo 4:1": (2, 10), "Hamburger di Manzo 7:1": (11, 20), "Hamburger di manzo 10:1": (21, 30), "Mc Fries": (15, 25), "McNugget di pollo": (10, 15),
    # Fresco
    "Insalata Iceberg": (9, 14), "Insalata Batavia": (8, 13), "Mela": (4, 11), "Ananas": (3, 10), "Actimel": (6, 12),
    # Secco
    "Buste Manici": (1, 3), "Buste A": (2, 4), "Bicchieri 0.5": (3, 5), "Bicchieri 0.4": (4, 6), "Box Happy Meal": (5, 10),
    # Operativo
    "Filtri friggitrici": (5, 10), "Guanti in nitrile": (2, 5), "Sgrassatore Superfici": (1, 7), "Sgrassatore Pavimenti": (2, 6), "Stracci Banda Rossa": (3, 8)
}

# Funzione di simulazione storico vendite
@st.cache_data  # salva il risultato in cache per evitare ricalcoli a ogni interazione
def genera_database_simulato(nome_prodotto):
    # Genera un DataFrame con 3 anni di consumi giornalieri simulati per il prodotto scelto
    # Crea un calendario di 1.095 giorni / 3 anni fino alla data odierna
    date_storiche = pd.date_range(end=pd.Timestamp.today(), periods=1095, freq="D")

    # Fissa un seed legato al nome del prodotto per ottenere dati sempre riproducibili
    np.random.seed(len(nome_prodotto) * 42) 

    # Recupera il range di consumo giornaliero, predefinito 10-20 scatole se assente
    min_val, max_val = range_consumi.get(nome_prodotto, (10, 20))
    media = (min_val + max_val) / 2
    deviazione = (max_val - min_val) / 4 

    # Simula la domanda giornaliera tramite una distribuzione normale
    vendite = np.random.normal(loc=media, scale=deviazione, size=len(date_storiche))

    # Organizza date e domanda in un DataFrame e applica la stagionalità del fine settimana, +40%
    df = pd.DataFrame({'Data': date_storiche, 'Domanda_Scatole': vendite})
    df['Giorno_Num'] = df['Data'].dt.dayofweek 
    df.loc[df['Giorno_Num'] >= 5, 'Domanda_Scatole'] *= 1.40 

    # Arrotonda a numeri interi e mantiene i valori entro limiti realistici
    df['Domanda_Scatole'] = np.maximum(df['Domanda_Scatole'].round(), min_val).astype(int)
    max_weekend = int(max_val * 1.40)
    df['Domanda_Scatole'] = np.minimum(df['Domanda_Scatole'], max_weekend)
    
    return df

# 4. SIDEBAR - MENU DI NAVIGAZIONE
st.sidebar.title("Menu Principale")

# Menù a scelta singola per navigare tra le quattro sezioni dell'applicativo
pagina_selezionata = st.sidebar.radio(
    "",
    ["🏠 Home Page", "📦 Compilazione Ordine", "📋 Inventario", "📊 Consumazioni Effettuate"]
)

st.sidebar.markdown("---")

# Pulsante di disconnessione: azzera lo stato di accesso e riporta alla schermata di login
if st.sidebar.button("🚪 Log out"):
    st.session_state['autenticato'] = False
    st.rerun()


# 5. ROUTING: PAGINA HOME
if pagina_selezionata == "🏠 Home Page":
    st.title("Dashboard Direzionale | IT-07100-SASSARI")
    st.markdown("#### Benvenuto nel sistema di gestione logistica. Seleziona un modulo dal menu laterale per iniziare.")
    st.markdown("---")
    
    # Calcola il livello di servizio medio dagli articoli presenti nel carrello
    # se il carrello è vuoto, imposta il valore standard predefinito del 95.0%
    if len(st.session_state['carrello']) > 0:
        livelli_salvati = [item.get("Livello_Servizio", 95) for item in st.session_state['carrello']]
        livello_medio = sum(livelli_salvati) / len(livelli_salvati)
    else:
        livello_medio = 95.0

    st.subheader("Stato Operativo Ristorante")
    
    # Centra la scheda KPI usando tre colonne uguali, laterali vuote e KPI al centro
    col_vuota_sx, col_centro, col_vuota_dx = st.columns([1, 1, 1])
    
    with col_centro:
        st.markdown(f"""
            <div class="card-kpi">
                <div class="kpi-titolo">Livello Servizio Medio Ristorante</div>
                <div class="kpi-valore">{livello_medio:.1f}%</div>
            </div>
        """, unsafe_allow_html=True)


# 6. ROUTING: COMPILAZIONE ORDINE (MODELLO EOQ ACCADEMICO PURO)
elif pagina_selezionata == "📦 Compilazione Ordine":
    
    st.markdown("## Compilazione ordine - Modello EOQ, ROP & SAFETY STOCK")
    
    # Parametri contrattuali di base fissati dalla Direzione
    L = 3.0  # Lead Time di consegna del fornitore (giorni)
    costo_ordine = 50.0 # Costo fisso trasporto per singolo ordine in euro

    # 6.0 Parametri contrattuali bloccati, riquadro richiudibile in cima
    with st.expander("📊 Parametri Logistici (Bloccati da Direzione)", expanded=False):
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            st.markdown(f"""<div class="contract-box"><div class="contract-title">Lead Time di Trasporto (L)</div><div class="contract-value">🔒 {int(L)} Giorni</div></div>""", unsafe_allow_html=True)
        with col_c2:
            st.markdown(f"""<div class="contract-box"><div class="contract-title">Costo Singolo Ordine / Trasporto (S)</div><div class="contract-value">🔒 {costo_ordine} €</div></div>""", unsafe_allow_html=True)

    st.markdown("---")

    #6.1 Selezione reparto e prodotto da analizzare
    st.markdown("### 1. Seleziona l'articolo da analizzare")
    
    col_rep, col_prod = st.columns(2)
    with col_rep:
        reparto_scelto = st.selectbox("Seleziona il Reparto", list(catalogo_prodotti.keys()))
    with col_prod:
        # Il secondo menù si aggiorna dinamicamente in base al reparto scelto
        prodotto_scelto = st.selectbox("Seleziona il Prodotto", catalogo_prodotti[reparto_scelto])

    prezzo_base = prezzi_prodotti[prodotto_scelto] # prezzo unitario a scatola

    #6.2 Estrazione statistiche storiche e lettura giacenza attuale
    df_storico = genera_database_simulato(prodotto_scelto)
    calc_d_media = df_storico['Domanda_Scatole'].mean()    # Domanda media giornaliera
    calc_sigma = df_storico['Domanda_Scatole'].std()    # Deviazione standard della domanda 
    calc_D_annua = calc_d_media * 365    # Domanda annua stimata

    # Interroga l'inventario in memoria per recuperare le scatole disponibili del prodotto
    df_inventario_reparto = st.session_state['inventario'][reparto_scelto]
    riga_prodotto = df_inventario_reparto[df_inventario_reparto['Prodotto'] == prodotto_scelto]
    giacenza_attuale = int(riga_prodotto['Scatole'].values[0]) if not riga_prodotto.empty else 0


    #6.3 Pannello parametri del modello matematico
    st.markdown("---")
    st.markdown("### 2. Parametri del Modello Matematico")
    st.info("💡 **Modalità Analitica:** Per calcolare un lotto economico realistico sui prodotti deperibili, il sistema applica il **Vincolo della Shelf Life**: l'EOQ teorico viene ridotto matematicamente se i giorni di copertura dell'ordine superano i giorni di vita utile del prodotto.")
    
    col_in1, col_in2, col_in3 = st.columns(3)

    # Colonna 1: Variabili di domanda, precompilate dallo storico ma modificabili per simulazioni
    with col_in1:
        st.markdown("**Variabili di Domanda**")
        input_D = st.number_input("Domanda Annua (D)", value=int(calc_D_annua), step=50)
        input_d = st.number_input("Domanda Media (d) [al giorno]", value=float(round(calc_d_media, 2)), step=1.0)

    # Colonna 2: Variabili di costo, ordine fisso, mantenimento e rischio scadenza/smaltimento
    with col_in2:
        st.markdown("**Variabili di Costo**")
        input_S = st.number_input("Costo di Setup/Ordine (S) [€]", value=50.0, step=5.0, disabled=True)

        # Costo di mantenimento (H): 25% del prezzo per il congelato, 10% per gli altri reparti
        tasso_H = 0.25 if reparto_scelto == "❄️ Congelato" else 0.10
        costo_mantenimento_default = float(round(prezzo_base * tasso_H, 2))
        input_H = st.number_input("Costo Mantenimento (H) [€/scatola/anno]", value=costo_mantenimento_default, step=0.5)

        # Rischio scarto/smaltimento predefinito: 25% Fresco, 2% Congelato, 0% non deperibili 
        tasso_spoilage_perc = 25.0 if reparto_scelto == "🥬 Fresco" else (2.0 if reparto_scelto == "❄️ Congelato" else 0.0)
        input_spoilage_perc = st.number_input("Rischio Scadenza e Smaltimento [% sul prezzo]", value=tasso_spoilage_perc, step=1.0)

    # Colonna 3: Variabili logistiche, variabilità e vincolo di shelf life
    with col_in3:
        st.markdown("**Variabili Logistiche e Variabilità**")
        input_L = st.number_input("Lead Time (L) [giorni]", value=3.0, step=1.0, disabled=True)
        input_sigma = st.number_input("Variabilità Domanda (σ)", value=float(round(calc_sigma, 2)), step=0.1)
        livello_servizio = st.selectbox("Livello di Servizio per Z-Score", [90, 95, 99], index=1) # predefinito: 95%

        # Applica il campo shelf life solo ai reparti deperibili, 5 gg fresco, 90 gg congelato
        if reparto_scelto in ["🥬 Fresco", "❄️ Congelato"]:
            shelf_life_default = 5 if reparto_scelto == "🥬 Fresco" else 90
            input_shelf_life = st.number_input("Scadenza Massima [Giorni]", value=int(shelf_life_default), step=1)
        else:
            input_shelf_life = 99999 # valore fittizio per disattivare il vincolo sui non deperibili


    #6.4. Calcoli algoritmo EOQ & ROP con vincolo di SHELF LIFE
    # Associa il livello di servizio scelto al rispettivo coefficiente statistico z-score
    z_scores = {90: 1.28, 95: 1.65, 99: 2.33}
    z = z_scores[livello_servizio]

    # Calcola la Scorta di Sicurezza (SS) e Livello di Riordino (ROP)
    scorta_sicurezza = z * input_sigma * math.sqrt(input_L)
    rop = (input_d * input_L) + scorta_sicurezza

    # Converte il rischio scarto (%) in costo unitario in € e lo somma al costo di mantenimento (H)
    valore_spoilage_euro = prezzo_base * (input_spoilage_perc / 100.0)
    H_totale = input_H + valore_spoilage_euro

    # Calcola l'EOQ teorico evitando possibili divisioni per zero
    if H_totale > 0:
        eoq_teorico = math.sqrt((2 * input_D * input_S) / H_totale)
    else:
        eoq_teorico = 0

    # Verifica se i giorni di copertura dell'EOQ superano la scadenza massima (Shelf Life) 
    giorni_copertura_eoq = eoq_teorico / input_d if input_d > 0 else 0
    vincolo_applicato = False

    if giorni_copertura_eoq > input_shelf_life:
        eoq_corretto = input_d * input_shelf_life # riduce il lotto alla quantità smaltibile prima della scadenza
        vincolo_applicato = True
    else:
        eoq_corretto = eoq_teorico

    # Confronta giacenza attuale e ROP per generare il suggerimento operativo  
    if giacenza_attuale <= rop:
        ordine_suggerito = int(eoq_corretto)
        stato_giacenza = "inferiore" if giacenza_attuale < int(rop) else "uguale"
            
        messaggio_ordine = f"⚠️ **ATTENZIONE:** La giacenza ({giacenza_attuale}) è {stato_giacenza} al Livello di Riordino ({int(rop)}). Si suggerisce di ordinare **{ordine_suggerito} scatole**."
    else:
        ordine_suggerito = 0
        messaggio_ordine = f"✅ **REGOLARE:** La giacenza attuale ({giacenza_attuale}) è superiore al Livello di Riordino ({int(rop)}). Nessun ordine necessario."


    #6.5 Visualizzazione risultati matematici (Schede KPI)
    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("Risultati Algoritmo EOQ, ROP & SAFETY STOCK")
    
    col_kpi1, col_kpi2, col_kpi3 = st.columns(3)
    with col_kpi1:
        # Mostra l'EOQ finale e segnala nel sottotitolo l'eventuale riduzione dovuta alla scadenza
        st.markdown(f"""<div class="card-kpi card-kpi-green"><div class="kpi-titolo">Lotto Economico (EOQ)</div><div class="kpi-valore">{int(eoq_corretto)}</div><div class="kpi-dettaglio">{"(Limitato dalla Scadenza)" if vincolo_applicato else "Quantità ottimale d'ordine"}</div></div>""", unsafe_allow_html=True)
    with col_kpi2:
        st.markdown(f"""<div class="card-kpi"><div class="kpi-titolo">Scorta Sicurezza (SS)</div><div class="kpi-valore">{int(scorta_sicurezza)}</div><div class="kpi-dettaglio">Copertura variabilità</div></div>""", unsafe_allow_html=True)
    with col_kpi3:
        st.markdown(f"""<div class="card-kpi card-kpi-yellow"><div class="kpi-titolo">Livello Riordino (ROP)</div><div class="kpi-valore">{int(rop)}</div><div class="kpi-dettaglio">Formula: d · L + SS</div></div>""", unsafe_allow_html=True)

    st.markdown("---")

    #6.6 Compilazione ordine finale e aggiunta al carrello
    st.markdown("### 3. Azione e Carrello")

    # Mostra l'avviso operativo con stile giallo (allerta) o blu (situazione regolare)
    if giacenza_attuale <= rop:
        st.warning(messaggio_ordine)
    else:
        st.info(messaggio_ordine)

    # Campi per confermare o modificare la quantità suggerita, prezzo unitario bloccato
    col_qta, col_prz = st.columns(2)
    with col_qta:
        quantita_ordine = st.number_input("Quantità definitiva da ordinare (Scatole)", min_value=0, value=ordine_suggerito, step=1)
    with col_prz:
        prezzo_unitario = st.number_input("Prezzo Unitario Prodotto (€)", value=prezzo_base, step=1.0, disabled=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col_add, col_view = st.columns(2)

    # Aggiunge l'articolo alla distinta in sessione e apre automaticamente il riepilogo
    with col_add:
        if st.button("AGGIUNGI ALL'ORDINE", type="primary"):
            if quantita_ordine > 0:
                st.session_state['carrello'].append({
                    "Reparto": reparto_scelto,
                    "Prodotto": prodotto_scelto,
                    "Quantità": quantita_ordine,
                    "Prezzo Unit.": f"{prezzo_unitario:.2f} €",
                    "Totale": quantita_ordine * prezzo_unitario,
                    "Livello_Servizio": livello_servizio # Salvato per il calcolo del KPI medio in HomePage
                })
                st.session_state['mostra_carrello'] = True
                st.success(f"Dato acquisito. {quantita_ordine} scatole di '{prodotto_scelto}' in distinta.")
            else:
                st.warning("La quantità da ordinare è 0. Impossibile aggiungere al carrello.")

    # Pulsante di apertura/chiusura manuale del carrello tramite callback
    with col_view:
        st.button("RIEPILOGO ORDINE E CARRELLO", on_click=toggle_carrello)


    #6.7 Riepilogo carrello e gestione trasmissione ordine
    # Mostra la distinta solo quando il flag di visibilità in sessione è attivo
    if st.session_state['mostra_carrello']:
        st.markdown("---")
        st.markdown("## Riepilogo Ordine in Corso")

        # Verifica che il carrello contenga almeno un articolo prima di generare la tabella
        if len(st.session_state['carrello']) > 0:

            # Intestazione della tabella riepilogativa suddivisa in 6 colonne proporzionate
            c_h1, c_h2, c_h3, c_h4, c_h5, c_h6 = st.columns([0.5, 1.8, 2.8, 1.2, 1.4, 1.8])
            c_h1.markdown("**N.**")
            c_h2.markdown("**Reparto**")
            c_h3.markdown("**Prodotto**")
            c_h4.markdown("**Quantità**")
            c_h5.markdown("**Prezzo Unit.**")
            c_h6.markdown("**Azione**")
            st.markdown("<hr style='margin-top: 5px; margin-bottom: 5px; border-color: #334155;'>", unsafe_allow_html=True)

            # Genera una riga per ciascun articolo salvato in sessione
            for i, item in enumerate(st.session_state['carrello']):
                c1, c2, c3, c4, c5, c6 = st.columns([0.5, 1.8, 2.8, 1.2, 1.4, 1.8])
                c1.markdown(f"<div style='margin-top: 10px;'>{i + 1}</div>", unsafe_allow_html=True)
                c2.markdown(f"<div style='margin-top: 10px;'>{item['Reparto']}</div>", unsafe_allow_html=True)
                c3.markdown(f"<div style='margin-top: 10px;'>{item['Prodotto']}</div>", unsafe_allow_html=True)
                c4.markdown(f"<div style='margin-top: 10px;'>{item['Quantità']}</div>", unsafe_allow_html=True)
                c5.markdown(f"<div style='margin-top: 10px;'>{item['Prezzo Unit.']}</div>", unsafe_allow_html=True)

                # Pulsante di rimozione singola voce 
                with c6:
                    if st.button("🗑️ Rimuovi", key=f"del_cart_row_{i}"):
                        st.session_state['carrello'].pop(i)
                        st.rerun() # Ricarica subito la pagina per aggiornare tabella e totale
                st.markdown("<hr style='margin-top: 0px; margin-bottom: 5px; border-color: #1a2533;'>", unsafe_allow_html=True)

            # Calcola il totale complessivo della distinta e lo mostra nel box riepilogativo
            totale_complessivo = sum([item["Totale"] for item in st.session_state['carrello']])

            st.markdown(f"""
                <div class="cart-total-box">
                    <div class="cart-total-label">Totale Provvisorio Ordine:</div>
                    <div class="cart-total-value">{totale_complessivo:,.2f} €</div>
                </div>
            """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # Pulsanti finali per svuotare la distinta e simulare l'invio dell'ordine
            col_btn_clear, col_btn_submit = st.columns(2)

            with col_btn_clear:
                if st.button("CANCELLA TUTTO L'ORDINE"):
                    st.session_state['carrello'] = [] 
                    st.rerun()

            with col_btn_submit:
                if st.button("TRASMETTI ORDINE AD HAVI", type="primary"):
                    st.success("Protocollo approvato. Ordine trasmesso con successo ai sistemi HAVI.")
                    st.session_state['carrello'] = [] # Azzera il carrello dopo la trasmissione
        else:
            st.info("La distinta d'ordine è attualmente vuota. Seleziona i prodotti in alto per iniziare.")


# 7. ROUTING: INVENTARIO INTERATTIVO
elif pagina_selezionata == "📋 Inventario":
    st.title("📋 Inventario di Magazzino")
    st.markdown("Visualizza, cerca e aggiorna le giacenze attuali in tempo reale.")

    # Barra di ricerca rapida posizionata nella parte sinistra della schermata 
    col_search, _ = st.columns([1.5, 3])
    with col_search:
        ricerca = st.text_input("🔍 Cerca prodotto nell'inventario...")

    # Modalità ricerca: filtra gli articoli in tutti i reparti 
    if ricerca:
        st.markdown("#### Risultati della Ricerca")
        trovati = 0

        # Scorre i DataFrame di ciascun reparto e cerca corrispondenze ignorando maiuscole/minuscole 
        for reparto, df_rep in st.session_state['inventario'].items():
            mask = df_rep['Prodotto'].str.contains(ricerca, case=False, na=False)
            df_filtrato = df_rep[mask]
            if not df_filtrato.empty:
                trovati += len(df_filtrato)
                st.markdown(f"**{reparto}**")
                st.dataframe(df_filtrato, use_container_width=True, hide_index=True)

        # Mostra il conteggio dei risultati trovati oppure un avviso se la ricerca è vuota
        if trovati == 0:
            st.warning("Nessun prodotto trovato con questo nome.")
        else:
            st.info(f"Trovati {trovati} prodotti. (Cancella il testo dalla barra per tornare a modificare l'inventario).")

    # Modalità gestione completa: tabelle modificabili divise per reparto 
    else:
        st.markdown("**Fai doppio clic sulle celle per modificare Scatole, Interni o lo Stato.**")
        tab1, tab2, tab3, tab4 = st.tabs(["❄️ Congelato", "🥬 Fresco", "📦 Secco", "🧹 Operativo"])

        # Regole di validazione per le colonne (nome bloccato, numeri >=0, stato da elenco fisso)
        configurazione_colonne = {
            "Prodotto": st.column_config.TextColumn("Nome Prodotto", disabled=True),
            "Scatole": st.column_config.NumberColumn("Scatole", min_value=0, step=1),
            "Interni": st.column_config.NumberColumn("Interni", min_value=0, step=1),
            "Stato": st.column_config.SelectboxColumn("Stato", options=["🟢 Regolare", "🟡 Attenzione", "🔴 Critico"], required=True)
        }

        # Tabelle interattive: ogni modifica aggiorna direttamente il DataFrame in session_state
        with tab1:
            st.session_state['inventario']["❄️ Congelato"] = st.data_editor(st.session_state['inventario']["❄️ Congelato"], use_container_width=True, hide_index=True, column_config=configurazione_colonne, key="edit_congelato")
        with tab2:
            st.session_state['inventario']["🥬 Fresco"] = st.data_editor(st.session_state['inventario']["🥬 Fresco"], use_container_width=True, hide_index=True, column_config=configurazione_colonne, key="edit_fresco")
        with tab3:
            st.session_state['inventario']["📦 Secco"] = st.data_editor(st.session_state['inventario']["📦 Secco"], use_container_width=True, hide_index=True, column_config=configurazione_colonne, key="edit_secco")
        with tab4:
            st.session_state['inventario']["🧹 Operativo"] = st.data_editor(st.session_state['inventario']["🧹 Operativo"], use_container_width=True, hide_index=True, column_config=configurazione_colonne, key="edit_operativo")
            
        st.markdown("<br>", unsafe_allow_html=True)

        # Pulsantiera operazioni: aggiunta articolo, rimozione articolo e conferma salvataggio
        col_btn_add, col_btn_del, col_btn_save, _ = st.columns([1.2, 1.2, 1.5, 1.5])
        
        with col_btn_add:
            st.button("➕ AGGIUNGI PRODOTTO", on_click=toggle_add_prodotto)
            
        with col_btn_del:
            st.button("🗑️ CANCELLA PRODOTTO", on_click=toggle_del_prodotto)
            
        with col_btn_save:
            if st.button("💾 SALVA MODIFICHE", type="primary"):
                st.success("✅ Database inventario aggiornato con successo sui server centrali.")

        # Pannello inserimento nuovo articolo
        if st.session_state.get('mostra_add_prodotto', False):
            st.markdown("---")
            col_form, _ = st.columns([2, 3])
            with col_form:
                st.markdown("#### 📝 Inserimento Nuovo Articolo")
                nuovo_reparto = st.selectbox("Reparto di destinazione", list(st.session_state['inventario'].keys()), key="add_rep")
                nuovo_nome = st.text_input("Nome Prodotto", key="add_nome")
                
                col_q1, col_q2 = st.columns(2)
                with col_q1:
                    nuove_scatole = st.number_input("Scatole", min_value=0, step=1, key="add_sca")
                with col_q2:
                    nuovi_interni = st.number_input("Interni", min_value=0, step=1, key="add_int")
                
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("AGGIUNGI AL DATABASE"):
                    # Verifica che il nome inserito non sia vuoto o composto solo da spazi
                    if nuovo_nome.strip() == "":
                        st.error("Inserisci il nome del prodotto.")
                    else:
                        # Crea una nuova riga con stato iniziale Regolare e la accoda al reparto scelto
                        nuova_riga = pd.DataFrame({
                            "Prodotto": [nuovo_nome],
                            "Scatole": [nuove_scatole],
                            "Interni": [nuovi_interni],
                            "Stato": ["🟢 Regolare"]  
                        })
                        st.session_state['inventario'][nuovo_reparto] = pd.concat([st.session_state['inventario'][nuovo_reparto], nuova_riga], ignore_index=True)
                        st.success("✅ Prodotto aggiunto. Ricorda di salvare le modifiche.")
                        st.session_state['mostra_add_prodotto'] = False
                        st.rerun() # Richiude il pannello e aggiorna subito la tabella

        # Pannello cancellazione articolo
        if st.session_state.get('mostra_del_prodotto', False):
            st.markdown("---")
            col_form_del, _ = st.columns([2, 3])
            with col_form_del:
                st.markdown("#### 🗑️ Cancellazione Articolo")
                rep_da_cancellare = st.selectbox("1. Seleziona Reparto", list(st.session_state['inventario'].keys()), key="del_rep")
                lista_prodotti = st.session_state['inventario'][rep_da_cancellare]['Prodotto'].tolist()
                
                if len(lista_prodotti) > 0:
                    prod_da_cancellare = st.selectbox("2. Seleziona Prodotto da rimuovere", lista_prodotti, key="del_nome")
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("CONFERMA CANCELLAZIONE"):
                        # Rimuove la riga filtrando il DataFrame e rigenera gli indici progressivi
                        df_temp = st.session_state['inventario'][rep_da_cancellare]
                        df_temp = df_temp[df_temp['Prodotto'] != prod_da_cancellare].reset_index(drop=True)
                        st.session_state['inventario'][rep_da_cancellare] = df_temp
                        st.success(f"✅ Prodotto rimosso dal database. Ricorda di salvare le modifiche.")
                        st.session_state['mostra_del_prodotto'] = False
                        st.rerun()
                else:
                    st.warning("Questo reparto è vuoto.")



# 8. ROUTING: CONSUMAZIONI EFFETTUATE
elif pagina_selezionata == "📊 Consumazioni Effettuate":
    st.title("📊 Storico Consumazioni Effettuate")
    st.markdown("Analizza le vendite e i consumi elaborati dal sistema. I dati mostrano l'andamento degli ultimi **3 anni** (1095 giorni).")
    
    st.markdown("---")

    # Selezione articolo e calcolo KPI storici 
    col_rep, col_prod = st.columns(2)
    with col_rep:
        reparto_analisi = st.selectbox("Seleziona il Reparto", list(catalogo_prodotti.keys()), key="rep_analisi")
    with col_prod:
        prodotto_analisi = st.selectbox("Seleziona il Prodotto", catalogo_prodotti[reparto_analisi], key="prod_analisi")

    # Recupera lo storico triennale simulato e calcola media e picco massimo giornaliero
    df_consumi = genera_database_simulato(prodotto_analisi)
    media_giornaliera = df_consumi['Domanda_Scatole'].mean()
    picco_massimo = df_consumi['Domanda_Scatole'].max()

    st.markdown("<br>", unsafe_allow_html=True)

    # Schede KPI affiancate, formattate tramite la classe .metric-box in style.css
    col_m1, col_m2 = st.columns(2)
    with col_m1:
        st.markdown(f"""
            <div class="metric-box">
                <div class="metric-title">Media Giornaliera</div>
                <div class="metric-value">{int(media_giornaliera)}</div>
                <div class="metric-subtitle">Scatole al giorno</div>
            </div>
        """, unsafe_allow_html=True)
    with col_m2:
        st.markdown(f"""
            <div class="metric-box">
                <div class="metric-title">Picco Massimo Rilevato</div>
                <div class="metric-value">{int(picco_massimo)}</div>
                <div class="metric-subtitle">Scatole in un singolo giorno</div>
            </div>
        """, unsafe_allow_html=True)
        
    st.markdown("---")

    # Ricerca dei consumi per singola data
    st.markdown("### 🗓️ Ricerca Consumi per Singola Data")
    st.markdown(f"Verifica quante scatole di **{prodotto_analisi}** sono state consumate in un giorno specifico.")

    # Calendario vincolato all'intervallo degli ultimi 1.095 giorni/3 anni
    col_data, col_btn_cerca, _ = st.columns([1, 1, 2])
    with col_data:
        data_ricerca = st.date_input("Seleziona la data:", 
                                     value=pd.Timestamp.today().date(),
                                     min_value=(pd.Timestamp.today() - pd.Timedelta(days=1095)).date(),
                                     max_value=pd.Timestamp.today().date())
    
    with col_btn_cerca:
        st.markdown("<br>", unsafe_allow_html=True) 
        cerca_giorno = st.button("🔍 CERCA CONSUMAZIONI")

    # Filtra il DataFrame sulla data scelta e mostra il consumo rilevato
    if cerca_giorno:
        data_match = pd.to_datetime(data_ricerca)
        risultato = df_consumi[df_consumi['Data'].dt.date == data_match.date()]
        
        if not risultato.empty:
            scatole_vendute = risultato.iloc[0]['Domanda_Scatole']
            st.success(f"📌 Il giorno **{data_ricerca.strftime('%d/%m/%Y')}** sono state consumate **{scatole_vendute} scatole** di {prodotto_analisi}.")
        else:
            st.error(f"⚠️ Nessun dato disponibile per il giorno {data_ricerca.strftime('%d/%m/%Y')}.")

    st.markdown("---")

    # Grafico interattivo dell'andamento temporale (Plotly)
    st.markdown("### 📈 Andamento Temporale (Trend Vendite)")
    
    fig = px.line(df_consumi, x='Data', y='Domanda_Scatole', title=f"Trend Consumazioni: {prodotto_analisi}")
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",     # Sfondo trasparente per integrarsi con il tema scuro 
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#ffffff", 
        margin=dict(l=20, r=20, t=40, b=20),
        xaxis_title="Data", 
        yaxis_title="Quantità (Scatole)"
    )
    fig.update_traces(line_color="#DA291C", line_width=2)    # Linea rossa
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # Registro giornaliero completo (tabella grezza richiudibile)
    st.markdown("### 🗄️ Database Grezzo (Registro Giornaliero)")

    # Ordina i record dal giorno più recente e converte la data nel formato italiano (gg/mm/aaaa)
    df_ordinato = df_consumi[['Data', 'Domanda_Scatole']].sort_values(by="Data", ascending=False)
    df_ordinato['Data'] = df_ordinato['Data'].dt.strftime('%d/%m/%Y')
    
    with st.expander("Mostra i dati grezzi giorno per giorno"):
        st.dataframe(df_ordinato, use_container_width=True, hide_index=True)
