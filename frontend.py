import os
import re
import uuid
import streamlit as st
from datetime import datetime
from langchain_core.messages import HumanMessage

# Sync Streamlit secrets to environment variables before importing backend modules
try:
    for key, value in st.secrets.items():
        if isinstance(value, str):
            os.environ.setdefault(key, value)
except Exception:
    pass

from main import app

# Page configuration
st.set_page_config(
    page_title="Sidequest- Your Expedition Planner",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Base styles
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Inter:wght@400;500;600&display=swap');

html, body, .stApp {
    background-color: #f9fafb !important;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    color: #111827 !important;
}

.header-box {
    padding: 1.5rem 0 1.25rem 0;
    border-bottom: 1px solid #e5e7eb;
    margin-bottom: 2rem;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
}

.header-title {
    font-size: 2.25rem;
    font-weight: 800;
    color: #111827;
    letter-spacing: -0.03em;
    margin: 0 0 0.35rem 0;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.5rem;
    text-align: center;
}

.header-subtitle {
    font-size: 0.95rem;
    color: #4b5563;
    margin: 0;
    line-height: 1.5;
    max-width: 580px;
    text-align: center;
}

.section-title {
    font-size: 0.8rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #4b5563;
    margin: 1.25rem 0 0.75rem 0;
}

.dest-card-sharp {
    position: relative;
    height: 230px;
    width: 100%;
    overflow: hidden;
    border-radius: 0px !important;
    border: 1px solid #d1d5db;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.dest-card-sharp:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.1);
    border-color: #111827;
}

.dest-full-img {
    position: absolute;
    top: 0;
    left: 0;
    width: 100% !important;
    height: 100% !important;
    object-fit: cover !important;
    object-position: center !important;
    border-radius: 0px !important;
    display: block !important;
}

.dest-overlay-text {
    position: absolute;
    inset: 0;
    background: linear-gradient(180deg, rgba(0, 0, 0, 0.05) 0%, rgba(0, 0, 0, 0.35) 40%, rgba(17, 24, 39, 0.95) 100%);
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
    padding: 1.1rem 0.95rem;
    border-radius: 0px !important;
    z-index: 2;
}

.dest-sharp-title {
    font-size: 1.05rem;
    font-weight: 800;
    color: #ffffff;
    margin: 0;
    line-height: 1.25;
}

.dest-sharp-subtitle {
    font-size: 0.75rem;
    color: #e5e7eb;
    margin: 4px 0 0 0;
    line-height: 1.35;
}

div[data-testid="stButton"] > button {
    background-color: #111827 !important;
    color: #ffffff !important;
    border: 1px solid #111827 !important;
    border-top: none !important;
    border-radius: 0px !important;
    padding: 0.7rem 0.8rem !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    width: 100% !important;
    box-shadow: none !important;
    transition: background-color 0.15s ease !important;
}

div[data-testid="stButton"] > button:hover {
    background-color: #1f2937 !important;
    border-color: #1f2937 !important;
}

.input-card {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 0px;
    padding: 1.25rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.03);
    margin-top: 1.25rem;
    margin-bottom: 1.5rem;
}

.stTextArea textarea {
    background-color: #ffffff !important;
    border: 1.5px solid #d1d5db !important;
    border-radius: 0px !important;
    color: #111827 !important;
    font-size: 0.98rem !important;
    padding: 0.9rem !important;
    line-height: 1.6 !important;
}

.stTextArea textarea:focus {
    border-color: #111827 !important;
    box-shadow: 0 0 0 1px #111827 !important;
    outline: none !important;
}

.dossier-header {
    background: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 0px;
    padding: 1.25rem 1.5rem;
    margin-top: 1.75rem;
    margin-bottom: 1.25rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.03);
}

.dossier-pill {
    background: #111827;
    color: #ffffff;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 3px 8px;
    border-radius: 0px;
    display: inline-block;
    margin-bottom: 0.35rem;
}

.dossier-title {
    font-size: 1.4rem;
    font-weight: 800;
    color: #111827;
    letter-spacing: -0.02em;
    margin: 0;
}

.info-card {
    background-color: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 0px;
    padding: 1.35rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.03);
    height: 100%;
}

.info-card-title {
    font-size: 0.8rem;
    font-weight: 800;
    color: #111827;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 0.6rem;
}

.weather-temp-num {
    font-size: 2.5rem;
    font-weight: 800;
    color: #111827;
    line-height: 1;
    margin: 0.35rem 0 0.5rem 0;
}

.weather-stats-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.5rem;
    margin: 0.75rem 0;
}

.weather-stat-cell {
    background-color: #f9fafb;
    border: 1px solid #e5e7eb;
    border-radius: 0px;
    padding: 0.5rem 0.4rem;
    text-align: center;
}

.weather-stat-cell-val {
    font-size: 0.95rem;
    font-weight: 700;
    color: #111827;
}

.weather-stat-cell-lbl {
    font-size: 0.68rem;
    color: #6b7280;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-top: 2px;
}

.weather-chip-row {
    display: flex;
    gap: 0.45rem;
    margin-top: 0.75rem;
    overflow-x: auto;
}

.weather-chip {
    background-color: #f3f4f6;
    border: 1px solid #e5e7eb;
    border-radius: 0px;
    padding: 0.45rem 0.6rem;
    text-align: center;
    min-width: 65px;
}

.hotel-item {
    background-color: #f9fafb;
    border: 1px solid #e5e7eb;
    border-radius: 0px;
    padding: 0.95rem;
    margin-bottom: 0.75rem;
    transition: border-color 0.15s ease;
}

.hotel-item:hover {
    border-color: #111827;
}

.hotel-item:last-child {
    margin-bottom: 0;
}

.hotel-title-text {
    font-weight: 700;
    font-size: 0.92rem;
    color: #111827;
}

.hotel-link-btn {
    background-color: #111827;
    color: #ffffff !important;
    font-size: 0.75rem;
    padding: 0.35rem 0.75rem;
    border-radius: 0px;
    text-decoration: none;
    font-weight: 600;
    display: inline-block;
}

.hotel-link-btn:hover {
    background-color: #1f2937;
}

.flight-card {
    background-color: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 0px;
    padding: 1.35rem;
    margin-top: 1rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.03);
}

.itinerary-box {
    background-color: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 0px;
    padding: 2.25rem;
    margin-top: 1.25rem;
    line-height: 1.8;
    color: #1f2937;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.03);
}

.itinerary-box h1 {
    font-size: 1.5rem;
    font-weight: 800;
    color: #111827;
    border-bottom: 2px solid #111827;
    padding-bottom: 0.5rem;
    margin-top: 1.5rem;
    margin-bottom: 1rem;
}

.itinerary-box h2 {
    font-size: 1.25rem;
    font-weight: 700;
    color: #111827;
    border-bottom: 1px solid #e5e7eb;
    padding-bottom: 0.4rem;
    margin-top: 1.75rem;
    margin-bottom: 0.85rem;
}

.itinerary-box h3 {
    font-size: 1.05rem;
    font-weight: 700;
    color: #111827;
    margin-top: 1.25rem;
    margin-bottom: 0.5rem;
}

.itinerary-box table {
    width: 100%;
    border-collapse: collapse;
    margin: 1.5rem 0;
    font-size: 0.92rem;
}

.itinerary-box th, .itinerary-box td {
    border: 1px solid #e5e7eb;
    padding: 0.75rem 0.95rem;
    line-height: 1.5;
}

.itinerary-box th {
    background-color: #f3f4f6;
    color: #111827;
    font-weight: 700;
    text-transform: uppercase;
    font-size: 0.75rem;
    letter-spacing: 0.04em;
}

.itinerary-box tr:nth-child(even) td {
    background-color: #f9fafb;
}

.itinerary-box blockquote {
    border-left: 3px solid #111827;
    background-color: #f9fafb;
    padding: 0.85rem 1.2rem;
    margin: 1.25rem 0;
    color: #374151;
    font-style: normal;
}

section[data-testid="stSidebar"] {
    background-color: #ffffff !important;
    border-right: 1px solid #e5e7eb !important;
}

section[data-testid="stSidebar"] * {
    color: #374151 !important;
}

[data-testid="stStatusWidget"] {
    background-color: #ffffff !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 0px !important;
}

[data-testid="stStatusWidget"] * {
    color: #374151 !important;
}

#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# Data parsing utilities
def parse_weather(raw_text: str):
    current = {}
    forecast = []
    if not raw_text or not isinstance(raw_text, str):
        return current, forecast
    try:
        temp_m = re.search(r'[\'"]temperature_c[\'"]:\s*([-\d\.]+)', raw_text)
        feels_m = re.search(r'[\'"]feels_like_c[\'"]:\s*([-\d\.]+)', raw_text)
        hum_m = re.search(r'[\'"]humidity[\'"]:\s*([-\d\.]+)', raw_text)
        cond_m = re.search(r'[\'"]condition[\'"]:\s*[\'"]([^\'"]+)[\'"]', raw_text)
        wind_m = re.search(r'[\'"]wind_speed[\'"]:\s*([-\d\.]+)', raw_text)
        city_m = re.search(r'[\'"]city[\'"]:\s*[\'"]([^\'"]+)[\'"]', raw_text)

        if temp_m:
            current['temp'] = float(temp_m.group(1))
            current['feels_like'] = float(feels_m.group(1)) if feels_m else current['temp']
            current['humidity'] = int(float(hum_m.group(1))) if hum_m else 50
            current['condition'] = cond_m.group(1) if cond_m else "Clear"
            current['wind'] = float(wind_m.group(1)) if wind_m else 0.0
            current['city'] = city_m.group(1) if city_m else "Destination"

        pattern = r'[\'"]datetime[\'"]:\s*[\'"](?P<dt>[^\'"]+)[\'"],\s*[\'"]temperature[\'"]:\s*(?P<temp>[-\d\.]+),\s*[\'"]weather[\'"]:\s*[\'"](?P<weather>[^\'"]+)[\'"]'
        for fm in re.finditer(pattern, raw_text):
            dt = fm.group('dt')
            time_str = dt.split(" ")[-1][:5] if " " in dt else dt
            forecast.append({
                "time": time_str,
                "temp": f"{float(fm.group('temp')):.0f}°C",
                "weather": fm.group('weather')
            })
    except Exception:
        pass
    return current, forecast


def parse_hotels(raw_text: str):
    items = []
    if not raw_text or not isinstance(raw_text, str):
        return items
    pattern = r'[\'"]url[\'"]:\s*[\'"](?P<url>https?://[^\'"]+)[\'"],\s*[\'"]title[\'"]:\s*[\'"](?P<title>[^\'"]+)[\'"](?:,\s*[\'"]score[\'"]:\s*(?P<score>[\d\.]+))?(?:,\s*[\'"]content[\'"]:\s*[\'"](?P<content>.*?)[\'"])?'
    for m in re.finditer(pattern, raw_text):
        content = (m.group('content') or '').replace('\\n', ' ').replace('\\"', '"').strip()
        items.append({
            "url": m.group('url'),
            "title": m.group('title').strip(),
            "snippet": content[:180] + ("..." if len(content) > 180 else "")
        })
    return items


# Session state
if "user_query" not in st.session_state:
    st.session_state["user_query"] = ""

if "thread_id" not in st.session_state:
    st.session_state["thread_id"] = str(uuid.uuid4())[:8]

if "current_plan" not in st.session_state:
    st.session_state["current_plan"] = None


# Sidebar navigation and saved history
with st.sidebar:
    st.markdown("### Settings")
    st.session_state["thread_id"] = st.text_input(
        "Session ID",
        value=st.session_state["thread_id"],
        help="Tracks conversation history in database"
    )

    if st.button("New Session", use_container_width=True):
        st.session_state["thread_id"] = str(uuid.uuid4())[:8]
        st.session_state["user_query"] = ""
        st.session_state["current_plan"] = None
        st.rerun()

    st.markdown("---")
    st.markdown("### Saved Plans")
    save_dir = os.path.join(os.path.dirname(__file__), "travel_plans")
    os.makedirs(save_dir, exist_ok=True)
    saved_files = sorted([f for f in os.listdir(save_dir) if f.endswith(".md")], reverse=True)

    if saved_files:
        for sf in saved_files[:5]:
            display_lbl = sf.replace("expedition_plan_", "").replace("travel_plan_", "").replace(".md", "")
            if st.button(f"📁 {display_lbl}", key=f"hist_{sf}", use_container_width=True):
                with open(os.path.join(save_dir, sf), "r", encoding="utf-8") as f:
                    content = f.read()
                    st.session_state["current_plan"] = {"itinerary": content}
                    st.rerun()
    else:
        st.caption("No saved plans yet.")


# Header
st.markdown("""
<div class="header-box">
    <div class="header-title">⚡ Sidequest- Your Expedition Planner</div>
    <div class="header-subtitle">
        Pick your wildest sidequest. Autonomous AI agents map your flights, survival stays, terrain weather, and entire itinerary.
    </div>
</div>
""", unsafe_allow_html=True)


# Featured destinations
st.markdown('<div class="section-title">Expeditions · Select to Plan</div>', unsafe_allow_html=True)

POPULAR_DESTINATIONS = [
    {
        "name": "🇲🇷 Sahara Iron Ore Train",
        "subtitle": "Mauritania · 700km Open-Car Desert Crossing",
        "btn_label": "Plan Sahara Train Trek →",
        "query": "Plan an extreme adventure expedition to Mauritania to ride the Sahara Iron Ore train from Zouérat to Nouadhibou, including desert gear, flights to Nouakchott, 4x4 transfers, and survival essentials.",
        "img": "https://res.cloudinary.com/dz3yaj24a/image/upload/v1796027635/WhatsApp_Image_2026-11-30_at_13.56.11_snhn8c.jpg"
    },
    {
        "name": "🇧🇷 Amazon Deep Jungle",
        "subtitle": "Brazil · Remote River Survival & Canopy Trek",
        "btn_label": "Plan Amazon Expedition →",
        "query": "Plan an extreme adventure expedition into the deep Amazon rainforest from Manaus, including river expedition, guided jungle survival trekking, flights to Manaus, and eco-expedition gear.",
        "img": "https://images.unsplash.com/photo-1516026672322-bc52d61a55d5?w=700&auto=format&fit=crop&q=85"
    },
    {
        "name": "🇵🇰 K2 Base Camp",
        "subtitle": "Karakoram · Baltoro Glacier & Savage Mountain",
        "btn_label": "Plan K2 Trek →",
        "query": "Plan an extreme high-altitude trekking expedition to K2 Base Camp and Concordia via the Baltoro Glacier, including flights to Islamabad and Skardu, trekking permits, local guides, and gear logistics.",
        "img": "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?w=700&auto=format&fit=crop&q=85"
    },
    {
        "name": "🇪🇹 Danakil Depression",
        "subtitle": "Ethiopia · Erta Ale Lava Lake & Acid Springs",
        "btn_label": "Plan Danakil Expedition →",
        "query": "Plan an extreme adventure expedition to the Danakil Depression and Erta Ale active lava lake in Ethiopia, including armed Afar escort, 4x4 desert convoy, flights to Semera/Addis Ababa, and extreme heat prep.",
        "img": "https://images.unsplash.com/photo-1508739773434-c26b3d09e071?w=700&auto=format&fit=crop&q=85"
    },
    {
        "name": "🇧🇴 Death Road Descent",
        "subtitle": "Bolivia · 3,500m Sheer Cliff Andes Biking",
        "btn_label": "Plan Death Road Trek →",
        "query": "Plan an extreme adventure trip to Bolivia to bike the North Yungas Death Road from La Paz to Coroico, including flights to El Alto (La Paz), certified downhill bike guides, and acclimatization days.",
        "img": "https://images.unsplash.com/photo-1506744038136-46273834b3fb?w=700&auto=format&fit=crop&q=85"
    }
]

dest_cols = st.columns(len(POPULAR_DESTINATIONS))
for idx, (col, d) in enumerate(zip(dest_cols, POPULAR_DESTINATIONS)):
    with col:
        st.markdown(f"""
        <div class="dest-card-sharp">
            <img src="{d['img']}" class="dest-full-img" />
            <div class="dest-overlay-text">
                <div class="dest-sharp-title">{d['name']}</div>
                <div class="dest-sharp-subtitle">{d['subtitle']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button(d["btn_label"], key=f"dest_btn_{idx}", use_container_width=True):
            st.session_state["user_query"] = d["query"]
            st.rerun()


# Query input form
st.markdown('<div class="section-title" style="margin-top:1.75rem;">Trip Request</div>', unsafe_allow_html=True)

query_input = st.text_area(
    "Trip Details",
    value=st.session_state["user_query"],
    placeholder="e.g. Plan an expedition to ride the Mauritania Sahara Iron Ore Train from Zouérat, or trek to K2 Base Camp with permits and gear logistics.",
    height=100,
    label_visibility="collapsed"
)

action_col1, action_col2 = st.columns([1, 4])
with action_col1:
    submit_btn = st.button("Generate Plan ✈️", use_container_width=True)
with action_col2:
    st.caption("Coordinates live routes, accommodations, and climate data through LangGraph.")


# Pipeline execution
AGENT_INFO = {
    "flight_agent": ("✈️", "Flight Agent", "Querying airport routes & airline schedules"),
    "hotel_agent": ("🏨", "Hotel Agent", "Fetching vetted properties via Tavily MCP"),
    "weather_agent": ("🌤️", "Weather Agent", "Checking temperature & 5-day forecast"),
    "itinerary_agent": ("🗓️", "Itinerary Agent", "Structuring complete daily itinerary & budget"),
}

if submit_btn:
    if not query_input.strip():
        st.warning("Please enter your travel details or select an expedition above.")
    else:
        st.session_state["user_query"] = query_input
        config = {"configurable": {"thread_id": st.session_state["thread_id"]}}
        collected = {
            "flight_results": "",
            "hotel_results": "",
            "weather_results": "",
            "itinerary": "",
            "llm_calls": 0,
        }

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("**Agent Progress:**")

        try:
            for chunk in app.stream(
                {
                    "messages": [HumanMessage(content=query_input)],
                    "user_query": query_input,
                    "flight_results": "",
                    "hotel_results": "",
                    "weather_results": "",
                    "itinerary": "",
                    "llm_calls": 0,
                },
                config=config,
                stream_mode="updates",
            ):
                for node_name, state_update in chunk.items():
                    icon, label, desc = AGENT_INFO.get(node_name, ("⚙️", node_name, "Processing"))
                    with st.status(f"{icon} {label} — {desc}", state="complete", expanded=False):
                        if node_name == "flight_agent":
                            collected["flight_results"] = state_update.get("flight_results", "")
                            st.markdown(collected["flight_results"] or "Flight analysis completed.")
                        elif node_name == "hotel_agent":
                            collected["hotel_results"] = str(state_update.get("hotel_results", ""))
                            st.markdown("Hotel results retrieved.")
                        elif node_name == "weather_agent":
                            collected["weather_results"] = str(state_update.get("weather_results", ""))
                            st.markdown("Weather and forecast gathered.")
                        elif node_name == "itinerary_agent":
                            collected["itinerary"] = state_update.get("itinerary", "")
                            st.markdown("Itinerary synthesis complete.")

                        collected["llm_calls"] = state_update.get("llm_calls", collected["llm_calls"])

            st.session_state["current_plan"] = collected
        except Exception as e:
            st.error(f"Could not complete trip planning: {str(e)}")


# Render results
plan = st.session_state.get("current_plan")

if plan and plan.get("itinerary"):
    st.markdown("""
    <div class="dossier-header">
        <div class="dossier-title">Custom Itinerary & Logistics</div>
    </div>
    """, unsafe_allow_html=True)

    cur_weather, forecast_list = parse_weather(plan.get("weather_results", ""))
    hotels_list = parse_hotels(plan.get("hotel_results", ""))

    if cur_weather or hotels_list:
        card_col1, card_col2 = st.columns([1, 1])

        with card_col1:
            if cur_weather:
                st.markdown(f"""
                <div class="info-card">
                    <div class="info-card-title">Climate · {cur_weather.get('city', 'Destination')}</div>
                    <div class="weather-temp-num">{cur_weather.get('temp', '--')}°C</div>
                    <div style="font-size:0.88rem; color:#4b5563; text-transform:capitalize; margin-bottom:0.6rem;">
                        {cur_weather.get('condition', 'Clear')}
                    </div>
                    <div class="weather-stats-grid">
                        <div class="weather-stat-cell">
                            <div class="weather-stat-cell-val">{cur_weather.get('feels_like', '--')}°C</div>
                            <div class="weather-stat-cell-lbl">Feels Like</div>
                        </div>
                        <div class="weather-stat-cell">
                            <div class="weather-stat-cell-val">{cur_weather.get('humidity', '--')}%</div>
                            <div class="weather-stat-cell-lbl">Humidity</div>
                        </div>
                        <div class="weather-stat-cell">
                            <div class="weather-stat-cell-val">{cur_weather.get('wind', '--')} m/s</div>
                            <div class="weather-stat-cell-lbl">Wind</div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)

                if forecast_list:
                    st.markdown("<div style='font-size:0.72rem; color:#4b5563; margin-top:0.6rem; font-weight:700; text-transform:uppercase; letter-spacing:0.04em;'>Forecast Timeline:</div>", unsafe_allow_html=True)
                    f_html = '<div class="weather-chip-row">'
                    for f in forecast_list[:4]:
                        f_html += f"""
                        <div class="weather-chip">
                            <div style="font-size:0.7rem; color:#4b5563;">{f['time']}</div>
                            <div style="font-size:0.9rem; font-weight:800; color:#111827;">{f['temp']}</div>
                        </div>
                        """
                    f_html += '</div></div>'
                    st.markdown(f_html, unsafe_allow_html=True)
                else:
                    st.markdown("</div>", unsafe_allow_html=True)

        with card_col2:
            if hotels_list:
                st.markdown("""
                <div class="info-card">
                    <div class="info-card-title">Accommodations</div>
                """, unsafe_allow_html=True)

                for h in hotels_list[:3]:
                    st.markdown(f"""
                    <div class="hotel-item">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:0.5rem;">
                            <div class="hotel-title-text">{h['title'][:44]}...</div>
                            <a href="{h['url']}" target="_blank" class="hotel-link-btn">View ↗</a>
                        </div>
                        <div style="font-size:0.8rem; color:#4b5563; margin-top:0.3rem; line-height:1.4;">{h['snippet'][:125]}...</div>
                    </div>
                    """, unsafe_allow_html=True)

                st.markdown("</div>", unsafe_allow_html=True)

    if plan.get("flight_results"):
        st.markdown("""
        <div class="flight-card">
            <div class="info-card-title">Flight Routing & Airfare</div>
        </div>
        """, unsafe_allow_html=True)
        with st.expander("Flight Routes & Carrier Guidance", expanded=True):
            st.markdown(plan["flight_results"])

    st.markdown(f"""
    <div class="itinerary-box">
        {plan['itinerary']}
    </div>
    """, unsafe_allow_html=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"expedition_plan_{timestamp}.md"
    save_path = os.path.join(save_dir, filename)

    full_markdown = f"""# Expedition Dossier
**Query:** {st.session_state.get('user_query', '')}
**Date:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**Session:** {st.session_state.get('thread_id', '')}

---

{plan['itinerary']}

---

## Flight Analysis
{plan.get('flight_results', 'N/A')}

---

## Accommodations
{plan.get('hotel_results', 'N/A')}

---

## Weather
{plan.get('weather_results', 'N/A')}
"""
    with open(save_path, "w", encoding="utf-8") as f:
        f.write(full_markdown)

    st.markdown("<br>", unsafe_allow_html=True)
    d_col1, d_col2 = st.columns([1, 2])
    with d_col1:
        st.download_button(
            "Download (.md)",
            data=full_markdown,
            file_name=filename,
            mime="text/markdown",
            use_container_width=True
        )
    with d_col2:
        st.caption(f"Saved locally to `travel_plans/{filename}`")
