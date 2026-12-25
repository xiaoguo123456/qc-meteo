# qc-meteo — Free China Weather, Real-Time Warnings, NWP & ERA5 API / CLI / Agent Skill / Remote MCP

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![PyPI version](https://img.shields.io/pypi/v/qc-meteo.svg)](https://pypi.org/project/qc-meteo/)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776AB.svg)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen.svg)](#)
[![Remote MCP](https://img.shields.io/badge/MCP-Streamable%20HTTP-165DFF.svg)](https://meteo.weishenai.cn/ai-skill/?from=github-en)
[![Qingchuan Meteo MCP connector](https://glama.ai/mcp/connectors/cn.weishenai.meteo/qingchuan-meteo/badges/score.svg)](https://glama.ai/mcp/connectors/cn.weishenai.meteo/qingchuan-meteo)
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-xiaoguo123456-qc-meteo-e27ebae5/badge.svg)](https://www.tensorblock.co/mcp/servers/github-xiaoguo123456-qc-meteo-e27ebae5)
[![中文文档](https://img.shields.io/badge/Docs-%E4%B8%AD%E6%96%87-blue.svg)](./README.md)

![Qingchuan Meteo — Free China Weather, Warnings, NWP & ERA5 API](./assets/weather-warnings-cover.jpg)

**Qingchuan Meteo ([meteo.weishenai.cn](https://meteo.weishenai.cn/weather-api/?from=github-en))** is a free, developer-friendly & AI-native weather and renewable energy data platform (free personal API key, no credit card required) providing **REST APIs** (with OpenAPI 3.1 at `/api/openapi.json`), a **zero-dependency Python CLI (`qc-meteo`)**, an **AI Agent `SKILL.md`**, and a **Streamable HTTP Remote MCP Server** (`https://meteo.weishenai.cn/api/mcp`) with 9 built-in read-only tools.

## Highlights

- **China 3,577-City Fuzzy Search & Commercial-Grade Weather API**: Supports Chinese names (including all 117 ethnic autonomous counties/prefectures), province+city combos, pinyin, 6-digit GB/T 2260 `adcode`, and suffix disambiguation. Returns real-time weather, Steadman feels-like temperature, Beaufort wind scale, 7–14 day daily forecasts (`hours=0` supported), 24–72h hourly forecasts, 5 life indices, and active meteorological warnings.
- **Nationwide China Real-Time Meteorological Warnings API**: Syncs 1,100+ active county/city/province warnings every 5 minutes from NMC (`nmc.cn`) with automatic WMO SWIC CMA CAP RSS fallback, including full warning text and defense guides.
- **4 Global NWP Models Side-by-Side**: ECMWF IFS (`0.25°`), ECMWF AIFS AI model (`0.25°`), NOAA GFS (`0.25°`), and CMA GRAPES (`0.125°`), including 10m/80m/100m wind speed and GHI/DNI/DHI solar radiation up to 14–16 days.
- **51-Member ECMWF IFS Ensemble Forecast (China Domain)**: Direct ECMWF Open Data (CC-BY-4.0) quantiles (`mean`, `p10`, `p50`, `p90`, `min`, `max`).
- **Multi-Year ERA5 Historical Reanalysis Archive**: Hourly global historical data from 1940 to present without CDS queuing; `qc-meteo archive` automatically chunks multi-year ranges and merges them into one CSV.
- **China 29-Province Electricity Spot Prices & 17,842 Renewable Power Forecasts (New in v1.3.0)**: Query day-ahead & real-time electricity clearing prices (`/api/v1/meteo/spot-price`), search 17,842 wind/solar stations (`/api/v1/meteo/stations`), and retrieve single-station 14-day or nationwide 7-region power forecasts & ramp alerts (`/api/v1/meteo/power-forecast`).
- **AI-Native**: Works out of the box with Claude Code, Cursor, Antigravity, OpenClaw, Windsurf, Cline, Cherry Studio, WorkBuddy, Dify, and Coze via `SKILL.md` + CLI or Remote MCP (9 tools).

---

## Live Preview

| Commercial City Weather & Warnings (3,577 Cities) | 4-Model Global NWP Comparison |
| :---: | :---: |
| ![City Weather](./assets/shot-weather.png) | ![NWP Forecast](./assets/shot-forecast.png) |

| ECMWF 51-Member Ensemble (China) | AI Integration (CLI + SKILL.md + Remote MCP) |
| :---: | :---: |
| ![Ensemble](./assets/shot-ensemble.png) | ![AI Integration](./assets/shot-ai.png) |

---

## Quick Start

### 1. Get a Free Personal API Token

Sign up with email at [meteo.weishenai.cn/#api-ai](https://meteo.weishenai.cn/#api-ai?from=github-en) to receive an instant personal token (`qc_live_...`). No credit card or business verification required.

### 2. Direct REST API (cURL / Python / Node.js)

```bash
# Public city fuzzy search (no auth required)
curl "https://meteo.weishenai.cn/api/v1/meteo/cities?q=beijing"

# City weather (current + 7d daily + 24h hourly + life indices + active warnings)
curl -H "Authorization: Bearer qc_live_YOUR_TOKEN" \
  "https://meteo.weishenai.cn/api/v1/meteo/weather?city=Beijing&days=7&hours=24"

# Real-time China meteorological warnings
curl -H "Authorization: Bearer qc_live_YOUR_TOKEN" \
  "https://meteo.weishenai.cn/api/v1/meteo/warnings?level=orange&limit=10"
```

**Python (zero dependencies)**:

```python
import json, urllib.parse, urllib.request

TOKEN = "qc_live_YOUR_TOKEN"
url = "https://meteo.weishenai.cn/api/v1/meteo/weather?" + urllib.parse.urlencode(
    {"city": "Beijing", "days": 7, "hours": 24}
)
req = urllib.request.Request(url, headers={"Authorization": f"Bearer {TOKEN}"})
with urllib.request.urlopen(req, timeout=20) as resp:
    data = json.loads(resp.read().decode("utf-8"))

print(data["location"]["display_name"], data["now"]["text"], f'{data["now"]["temp"]}°C')
```

**Node.js / TypeScript**:

```js
const res = await fetch(
  "https://meteo.weishenai.cn/api/v1/meteo/weather?city=Shanghai&days=7&hours=24",
  { headers: { Authorization: "Bearer qc_live_YOUR_TOKEN" } }
);
const data = await res.json();
console.log(data.location.display_name, data.now.text, `${data.now.temp}°C`);
```

### 3. CLI & Agent Skill (`qc-meteo`, Zero Dependencies)

```bash
# Install from PyPI (recommended, zero third-party dependencies)
pip install qc-meteo

# Or install CLI + Agent Skill (~/.agents/skills/qingchuan-meteo/SKILL.md)
curl -fsSL "https://meteo.weishenai.cn/api/v1/cli/install.sh" | sh

# Save your free personal token
qc-meteo auth login --token "qc_live_YOUR_TOKEN"

# Query city weather, warnings, NWP comparison, multi-year ERA5, spot prices, or power forecasts
qc-meteo cities beijing
qc-meteo weather --city 北京 --format text
qc-meteo warnings --level orange --limit 10
qc-meteo forecast --city 上海 --model ifs,aifs,gfs,grapes --days 7 --format csv -o shanghai.csv
qc-meteo archive --city 酒泉 --start 2023-01-01 --end 2025-12-31 --format csv -o era5_3yr.csv
qc-meteo spot-price --province 江苏 --format text
qc-meteo stations --q 张北 --type wind --limit 10
qc-meteo power-forecast --station-id zhangbei-wind --model ifs --format text
```

### 4. Zero-Install Remote MCP Server (Streamable HTTP)

**Claude Code**:

```bash
claude mcp add --transport http qingchuan-meteo https://meteo.weishenai.cn/api/mcp \
  --header "Authorization: Bearer qc_live_YOUR_TOKEN"
```

**Cursor / Claude Desktop / Windsurf / Cline / Cherry Studio / Dify / Coze** ([`mcp.json`](./mcp.json)):

```json
{
  "mcpServers": {
    "qingchuan-meteo": {
      "url": "https://meteo.weishenai.cn/api/mcp",
      "headers": {
        "Authorization": "Bearer qc_live_YOUR_TOKEN"
      }
    }
  }
}
```

Built-in read-only MCP tools (9): `search_china_cities`, `get_city_weather`, `get_weather_warnings`, `get_weather_forecast`, `compare_nwp_models`, `get_spot_price`, `get_power_forecast`, `search_station`, `list_meteo_catalog`.

**Local stdio MCP proxy / Docker (for stdio-only MCP clients)**:

```bash
# Option A: via installed CLI (zero dependencies; initialize & tools/list work without credentials)
QINGCHUAN_API_KEY=qc_live_YOUR_TOKEN qc-meteo mcp

# Option B: via included Dockerfile
docker build -t qc-meteo-mcp .
docker run --rm -i -e QINGCHUAN_API_KEY=qc_live_YOUR_TOKEN qc-meteo-mcp
```

---

## REST API Endpoints

| Endpoint | Auth | Capabilities |
| :--- | :---: | :--- |
| `GET /api/v1/meteo/cities` | None | Fuzzy search across 3,577 Chinese provinces, cities & counties (name, pinyin, 6-digit `adcode`) |
| `GET /api/v1/meteo/weather` | `apiKey` | Current weather, feels-like temp, 7–14d daily, 24–72h hourly, 5 life indices & active warnings |
| `GET /api/v1/meteo/warnings` | `apiKey` | Nationwide real-time China NMC warnings (synced every 5 min, WMO CAP fallback) |
| `GET /api/v1/meteo/forecast` | `apiKey` | 4 global NWP models (ECMWF IFS / AIFS / GFS / GRAPES) hourly forecast |
| `GET /api/v1/meteo/compare` | `apiKey` | Multi-model comparison with ensemble mean & spread |
| `GET /api/v1/meteo/ensemble` | `apiKey` | 51-member ECMWF IFS ensemble forecast over China (`mean / p10 / p50 / p90 / min / max`) |
| `GET /api/v1/meteo/archive` | `apiKey` | Hourly ERA5 historical climate reanalysis (1940–present, parallel quarterly chunking + 7d cache) |
| `GET /api/v1/meteo/elevation` | `apiKey` | High-resolution DEM elevation query (up to 100 points per batch) |
| `GET /api/v1/meteo/spot-price` | `apiKey` | China 29-province day-ahead & real-time electricity spot clearing prices (CNY/MWh) |
| `GET /api/v1/meteo/spot-price/dates` | None | Available electricity spot price trading dates & 29-province directory |
| `GET /api/v1/meteo/stations` | None | Search 17,842 China wind & solar renewable power stations |
| `GET /api/v1/meteo/power-forecast` | `apiKey` | Single-station 14-day or nationwide 7-region renewable power forecast & ramp alerts |
| `GET /api/openapi.json` | None | Full OpenAPI 3.1 schema (Swagger UI at `/api/docs`) |
| `POST /api/mcp` | `apiKey` | Streamable HTTP Remote MCP Server (9 LLM-optimized read-only tools) |

## Links

- [Interactive API Playground & Docs](https://meteo.weishenai.cn/weather-api/?from=github-en)
- [China Real-Time Warnings API](https://meteo.weishenai.cn/warnings/?from=github-en)
- [Global NWP & ERA5 Historical API](https://meteo.weishenai.cn/nwp-api/?from=github-en)
- [AI Agent Skill & Remote MCP Guide](https://meteo.weishenai.cn/ai-skill/?from=github-en)
- [Renewable Power Forecast & Satellite Imagery](https://meteo.weishenai.cn/power-forecast/?from=github-en)

## License

MIT
