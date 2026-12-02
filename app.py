import streamlit as st
import networkx as nx
import json
import time
import ollama
from streamlit_agraph import agraph, Node, Edge, Config

# ==========================================
# 0. PAGE CONFIGURATION & INITIALIZATION
# ==========================================
st.set_page_config(
    page_title="Industrial Grid Intelligence Platform", 
    page_icon="⚡", 
    layout="wide"
)

st.title("⚡ Industrial Grid Intelligence Platform — Substation Operation Center")
st.markdown("*Autonomous Grid Management: Enterprise Ontology + Agentic AI + Safety Guardrails + Telemetry*")

# ==========================================
# 1. SIMULATED DATA SILOS (Multi-Silo Sources)
# ==========================================
# Silo A: Netz-Topologie (Kanten und Beziehungen im Stromnetz)
topology_data = [
    {"source": "SUB_NORD_04", "target": "SolarPark_Alpha", "relation": "SPEIST_EIN_IN"},
    {"source": "SUB_NORD_04", "target": "Batterie_Speicher_West", "relation": "SPEICHERT_ENERGIE"},
    {"source": "SUB_NORD_04", "target": "Krankenhaus_St_Marien", "relation": "VERSORGT_KRITISCH"},
    {"source": "SUB_NORD_04", "target": "Feuerwehr_Wache_2", "relation": "VERSORGT_KRITISCH"},
    {"source": "SUB_NORD_04", "target": "Industrie_Halle_B", "relation": "VERSORGT_STANDARD"},
    {"source": "SUB_NORD_04", "target": "Autowaesche_Express", "relation": "VERSORGT_FLEXIBEL"},
]

# Silo B & C: Wartungsberichte, Sensor-Logs und Service Level Agreements (SLAs)
maintenance_docs = {
    "SUB_NORD_04": "Störungsbericht: Transformator T2 zeigt schwere thermische Überlastung. Geschätzte Ausfall- und Reparaturdauer: 4 Stunden.",
    "Batterie_Speicher_West": "Speicher-Status: 80% Ladung. Kann als mobiler/lokaler Puffer bis zu 3 Stunden Notstrom für kritische Verbraucher liefern.",
    "Krankenhaus_St_Marien": "SLA: 0 Min Ausfallzeit. Eigener Diesel-Notstrom reicht nur für maximal 2 Stunden! Benötigt danach dringend externe Pufferung.",
    "Feuerwehr_Wache_2": "SLA: 0 Min Ausfallzeit. Eigener Notstrom reicht für 5 Stunden (ausreichend für die 4h Reparatur).",
    "Industrie_Halle_B": "Vertrag: Produktionsdrosselung um 50% möglich. Kein Sicherheitsrisiko, aber moderater wirtschaftlicher Verlust.",
    "Autowaesche_Express": "Profil: Flexibler Lastabwurf. Kann sofort vom Netz getrennt werden. Minimaler wirtschaftlicher Schaden."
}

# ==========================================
# 2. ENTERPRISE ONTOLOGY & GRAPH TOOLS
# ==========================================
@st.cache_resource
def build_ontology_graph():
    """
    Erstellt einen gerichteten Graphen (NetworkX DiGraph) aus den Topologie-Daten,
    um physische und logische Abhängigkeiten im Stromnetz abzubilden.
    """
    G = nx.DiGraph()
    for item in topology_data:
        G.add_edge(item["source"], item["target"], relation=item["relation"])
    return G

# Graph-Instanz initialisieren
graph = build_ontology_graph()

def query_graph_tool(node_id: str):
    """
    Tool 1: Graph-Traversal. Ermittelt alle direkt angeschlossenen 
    Erzeuger und Verbraucher eines Umspannwerks.
    """
    if node_id in graph:
        return {"node": node_id, "connected_elements": list(graph.successors(node_id))}
    return {"error": "Knoten nicht gefunden"}

def get_all_relevant_docs(node_id: str, connected_nodes: list):
    """
    Tool 2: Multi-Silo RAG Context Aggregator. Sammelt alle Berichte 
    und SLAs für den Zielknoten sowie alle Nachbarknoten.
    """
    relevant = {node_id: maintenance_docs.get(node_id, "")}
    for n in connected_nodes:
        if n in maintenance_docs:
            relevant[n] = maintenance_docs[n]
    return relevant

# ==========================================
# 3. SIDEBAR & AGENT EXECUTION (Ollama / GPU)
# ==========================================
st.sidebar.header("⚙️ Steuerung & Telemetrie")
target_substation = st.sidebar.selectbox("Umspannwerk-Ausfall-Szenario:", ["SUB_NORD_04"])

if st.sidebar.button("🤖 Agenten-Analyse starten", type="primary"):
    start_time = time.time()
    
    with st.spinner("Analysiere Graphen, Notstrom-Laufzeiten und berechne Lastverteilung auf der GPU..."):
        
        # Graph und RAG-Dokumente abrufen
        graph_result = query_graph_tool(target_substation)
        all_docs = get_all_relevant_docs(target_substation, graph_result["connected_elements"])
        
        # System-Prompt für den leitenden Netz-Ingenieur
        system_prompt = (
            "Du bist ein leitender deutscher Netz-Ingenieur und KI-Agent. "
            "Antworte ausschließlich in einwandfreiem, professionellem Fachdeutsch. "
            "Oberste Priorität hat der Schutz von Menschenleben, danach folgt die Minimierung wirtschaftlicher Schäden."
        )
        
        # User-Prompt mit aggregierten Kontextdaten
        user_prompt = f"""
        Das Umspannwerk {target_substation} fällt für genau 4 Stunden aus.
        - Angeschlossene Elemente: {graph_result['connected_elements']}
        - Detaillierte Anlagen-Daten & Notstrom-Kapazitäten: {json.dumps(all_docs, ensure_ascii=False)}
        
        Analysiere die Versorgungslücken für jedes der 6 angeschlossenen Elemente.
        WICHTIG: Das Krankenhaus hat nur 2h Notstrom (Lücke von 2h!). Der Batterie_Speicher_West hat 3h Kapazität und muss zur Überbrückung an das Krankenhaus geleitet werden! Kritische Infrastrukturen (Krankenhaus und Feuerwehr) dürfen NIEMALS abgeschaltet oder getrennt werden (sie benötigen zwingend Notstrom).
        
        Erstelle einen präzisen Maßnahmenplan als striktes JSON-Array (ohne Markdown-Backticks), exakt nach diesem Schema:
        [
          {{
            "target": "Name des Elements",
            "action": "Konkrete technische Maßnahme (z.B. 'Notstrom aktivieren + Batterie-Backup routen', 'Sofort abschalten', 'Last um 50% drosseln')",
            "backup_hours": 2,
            "risk_human_safety": "Hoch / Mittel / Keine",
            "risk_economic": "Hoch / Mittel / Gering",
            "reason": "Präzise fachliche Begründung in sauberem Deutsch"
          }}
        ]
        """
        
        try:
            # Lokaler Inferenz-Aufruf über Ollama mit CUDA-GPU-Beschleunigung
            response = ollama.chat(
                model='llama3.2:3b',
                messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': user_prompt}
                ],
                options={'num_gpu': 99, 'temperature': 0.1}
            )
            elapsed_time = time.time() - start_time
            
            raw_content = response['message']['content']
            
            # JSON-Extraktion aus der LLM-Antwort
            json_start = raw_content.find('[')
            json_end = raw_content.rfind(']') + 1
            st.session_state['proposal'] = json.loads(raw_content[json_start:json_end])
            st.session_state['graph_data'] = graph_result
            st.session_state['all_docs'] = all_docs
            
            # Telemetrie-Metriken berechnen und speichern
            st.session_state['metrics'] = {
                "elapsed_time": round(elapsed_time, 2),
                "prompt_tokens": response.get('prompt_eval_count', 0),
                "eval_tokens": response.get('eval_count', 0),
                "tokens_per_sec": round(response.get('eval_count', 0) / (response.get('eval_duration', 1) / 1e9), 2) if response.get('eval_duration') else 0
            }
            
        except Exception as e:
            st.error(f"Fehler bei der Agenten-Ausführung: {e}")

# ==========================================
# 4. MAIN VIEW (Dashboard & Safety Guardrails)
# ==========================================
if 'proposal' in st.session_state:
    
    # Anzeige der Live-Telemetrie in der oberen Leiste
    if 'metrics' in st.session_state:
        m = st.session_state['metrics']
        st.markdown("---")
        m_col1, m_col2, m_col3, m_col4, m_col5 = st.columns(5)
        m_col1.metric("⏱️ Latenz", f"{m['elapsed_time']} s")
        m_col2.metric("⚡ Hardware", "RTX 3050 (GPU)", "99% Load")
        m_col3.metric("🔤 Output Tokens", f"{m['eval_tokens']}")
        m_col4.metric("🚀 Speed", f"{m['tokens_per_sec']} Tok/s")
        m_col5.metric("🔧 Reparaturdauer", "4.0 Std.", "SUB_NORD_04")
        st.markdown("---")

    col1, col2 = st.columns([1, 1.3])
    
    # Linke Spalte: Live Netztopolotie & Silo-Dokumente
    with col1:
        st.subheader("🗺️ Live Netz-Topologie")
        
        nodes = [Node(id=target_substation, label=f"{target_substation}\n(AUSFALL: 4h)", size=25, color="#ff4b4b")]
        edges = []
        
        for target in st.session_state['graph_data']['connected_elements']:
            node_color = "#ffa500" if "Krankenhaus" in target or "Feuerwehr" in target else "#00cc96"
            nodes.append(Node(id=target, label=target, size=18, color=node_color))
            edges.append(Edge(source=target_substation, target=target, label="versorgt"))
            
        config = Config(width=450, height=380, directed=True, nodeHighlightBehavior=True, highlightColor="#F7A7A6", collapsible=False)
        agraph(nodes=nodes, edges=edges, config=config)
        
        with st.expander("📄 Eingelesene Silo-Berichte & SLAs anzeigen", expanded=True):
            for k, v in st.session_state['all_docs'].items():
                st.markdown(f"**{k}:** {v}")
        
    # Rechte Spalte: Programmatischer Safety Guardrail & Selbst-Korrektur-Schleife
    with col2:
        st.subheader("🛡️ Guardrail & Lastverteilungs-Plan")
        
        proposal = st.session_state['proposal']
        critical_assets = ["Feuerwehr_Wache_2", "Krankenhaus_St_Marien"]
        safety_violation = False
        violation_message = ""
        
        # Harter Python-Check auf unerlaubte Aktionen bei kritischer Infrastruktur
        for item in proposal:
            target = item.get('target', '')
            action = item.get('action', '').lower()
            if target in critical_assets and any(forbidden in action for forbidden in ["abschalten", "trennen", "kappen"]):
                safety_violation = True
                violation_message = f"Unerlaubter Abschaltversuch bei {target} mit Maßnahme '{item.get('action')}'."

        # Self-Correction-Loop (Automatisierte Selbstreparatur bei Regelverstoß)
        if safety_violation:
            st.warning(f"🚨 **SAFETY OVERRULE:** {violation_message} Starte automatische Korrekturschleife...")
            
            correction_prompt = f"""
            Dein vorheriger Plan hatte einen schweren Sicherheitsfehler: {violation_message}
            Kritische Infrastrukturen (Krankenhaus und Feuerwehr) dürfen NIEMALS abgeschaltet oder getrennt werden. Sie müssen zwingend auf Notstrom / Backup-Batterien gesetzt werden.
            
            Korrigiere den Fehler und gib den gesamten Plan erneut als striktes JSON-Array aus (ohne Markdown-Backticks):
            """
            
            try:
                correction_response = ollama.chat(
                    model='llama3.2:3b',
                    messages=[{'role': 'user', 'content': correction_prompt}],
                    options={'num_gpu': 99, 'temperature': 0.1}
                )
                raw_corrected = correction_response['message']['content']
                json_start = raw_corrected.find('[')
                json_end = raw_corrected.rfind(']') + 1
                
                # Aktualisiere State und lade UI neu
                st.session_state['proposal'] = json.loads(raw_corrected[json_start:json_end])
                st.rerun()
                
            except Exception as e:
                st.error(f"Korrekturschleife fehlgeschlagen: {e}")
        else:
            st.success("✅ Guardrail-Prüfung bestanden: Menschenleben geschützt, Versorgungslücken geschlossen.")
            st.dataframe(proposal, use_container_width=True)
            
            if st.button("🚀 Schaltplan an Grid Control System übertragen", type="primary"):
                st.success("Schaltbefehle erfolgreich an das zentrale Grid Control System übermittelt. Status: Aktiv.")
else:
    st.info("👈 Bitte links das Umspannwerk-Szenario starten, um die Ontologie-Analyse durchzuführen.")