# Sidequest AI — Multi-Agent Travel Planner (LangGraph + MCP)

**Sidequest AI** is a multi-agent travel planning application built with **LangGraph**, **Model Context Protocol (MCP)** servers, **Groq LLMs**, **PostgreSQL** state persistence, and a **Streamlit** web interface. Given a natural-language trip or expedition request, a sequential graph of specialized agents gathers flight guidance, accommodation options, real-time weather/forecasts, and synthesizes a complete itinerary.

---

## Workflow & Architecture

The application orchestrates four specialized LangGraph nodes sharing a typed `TravelState` (`messages`, `user_query`, `flight_results`, `hotel_results`, `weather_results`, `itinerary`, `llm_calls`) with thread-level checkpointing persisted in PostgreSQL (`PostgresSaver`).

```mermaid
flowchart LR
    A([START]) --> B[flight_agent]
    B --> C[hotel_agent]
    C --> D[weather_agent]
    D --> E[itinerary_agent]
    E --> F([END])
```

### Agent Pipeline

1. **`flight_agent`** (`main.py`)
   - Calls the **AviationStack MCP** server (`list_airports`, `list_airlines`) over `stdio`.
   - Prompts the Groq LLM (`ChatGroq`) with the user query plus airport/airline data to generate departure/arrival airport suggestions, serving airlines, typical flight duration, estimated airfare range, peak-season warnings, and booking advice.

2. **`hotel_agent`** (`main.py`)
   - Queries the **Tavily MCP** server (`tavily_search`) over `streamable_http` for accommodation and stay recommendations matching the user's request.

3. **`weather_agent`** (`main.py`)
   - Uses `extract_destination` (via Groq LLM in `mcp_client.py`) to isolate the destination city or country from the user query.
   - Calls the local **Custom Weather MCP** server (`get_current_weather` and `get_forecast` in `custom_weather_mcp_server.py`) over `stdio` using the OpenWeatherMap API.

4. **`itinerary_agent`** (`main.py`)
   - Aggregates `user_query`, `flight_results`, `hotel_results`, and `weather_results` into a final day-by-day travel itinerary using the Groq LLM.
   - Saves completed plans as Markdown dossiers in `travel_plans/` when run via the Streamlit UI.

---

## MCP Integrations

Configured in `mcp_client.py` via `MultiServerMCPClient`:

| Server | Transport | Source / Endpoint | Tools Used |
| :--- | :--- | :--- | :--- |
| **Tavily** | `streamable_http` | `https://mcp.tavily.com/mcp/` | `tavily_search` |
| **AviationStack** | `stdio` | `python -m aviationstack_mcp mcp run` | `list_airports`, `list_airlines` |
| **Weather** | `stdio` | `custom_weather_mcp_server.py` (FastMCP) | `get_current_weather`, `get_forecast` |

---

## Project Structure

```text
.
├── main.py                              # LangGraph state graph, agent nodes, and PostgresSaver setup
├── mcp_client.py                        # MultiServerMCPClient config, tool wrappers, destination extractor
├── custom_weather_mcp_server.py         # FastMCP server wrapping OpenWeatherMap current & forecast APIs
├── frontend.py                          # Streamlit web UI (Sidequest AI) with saved plans & session tracking
├── tesing_weather_mcp_server.py         # Standalone test script for the Weather MCP server
├── testing_aviationstack_mcp_server.py  # Standalone test script for the AviationStack MCP server
├── aviationstack-mcp/                   # Local AviationStack MCP server package
├── travel_plans/                        # Auto-saved Markdown expedition plans generated from the UI
├── requirements.txt                     # Python dependencies
└── .env                                 # API keys and database connection string (not committed)
```

---

## Setup & Installation

### 1. Prerequisites
- **Python 3.10+**
- **PostgreSQL** (local instance or cloud PostgreSQL such as Neon)
- API keys for:
  - [Groq](https://console.groq.com) (`GROQ_API_KEY`)
  - [Tavily](https://tavily.com/) (`TAVILY_API_KEY`)
  - [AviationStack](https://aviationstack.com/) (`AVIATIONSTACK_API_KEY`)
  - [OpenWeatherMap](https://openweathermap.org/) (`OPENWEATHER_API_KEY`)

### 2. Create Virtual Environment & Install Dependencies

```bash
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

Install the local AviationStack MCP package in editable mode:

```bash
pip install -e ./aviationstack-mcp
```

*(If `aviationstack-mcp/` is not present, clone `https://github.com/Pradumnasaraf/aviationstack-mcp.git` first.)*

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
TAVILY_API_KEY=your_tavily_api_key
AVIATIONSTACK_API_KEY=your_aviationstack_api_key
OPENWEATHER_API_KEY=your_openweather_api_key
DATABASE_URL=postgresql://user:password@host:5432/dbname
```

> **Note:** `main.py` connects to PostgreSQL with `autocommit=True` so `PostgresSaver.setup()` can initialize LangGraph checkpoint tables and concurrent indexes automatically.

---

## Running the Application

### Streamlit Web App (Recommended)

```bash
streamlit run frontend.py
```

Open `http://localhost:8501` in your browser. From the UI you can:
- Pick a featured expedition card or enter a custom trip request.
- View parsed weather metrics, forecast timelines, accommodation cards, flight analysis, and the full itinerary.
- Switch or reset `Session ID` threads in the sidebar and reload or download saved `.md` plans from `travel_plans/`.

### CLI Mode

```bash
python main.py
```

Enter your travel request at the prompt to run the full LangGraph pipeline in the terminal with a fresh `thread_id`.

### Verify MCP Servers Independently

```bash
# Test Weather MCP server tool discovery
python tesing_weather_mcp_server.py

# Test AviationStack MCP server tool discovery
python testing_aviationstack_mcp_server.py
```

---

## Example Prompts

- `Plan a 5-day solo expedition riding the Iron Ore Train in the Sahara Desert, Mauritania, including Nouadhibou to Zouérat logistics, survival gear, and budget.`
- `Plan a complete 7-day Japan trip including flights, hotels, and sightseeing under 2 lakhs.`
- `Plan a 10-day trek to K2 Base Camp in Pakistan with Skardu flight guidance, permits, base camps, and weather prep.`
