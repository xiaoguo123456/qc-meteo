# qc-meteo · 晴川观象免费开放气象 API / Agent Skill / Remote MCP

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![PyPI version](https://img.shields.io/pypi/v/qc-meteo.svg)](https://pypi.org/project/qc-meteo/)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776AB.svg)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen.svg)](#)
[![Remote MCP](https://img.shields.io/badge/MCP-Streamable%20HTTP-165DFF.svg)](https://meteo.weishenai.cn/ai-skill/?from=github)
[![Qingchuan Meteo MCP connector](https://glama.ai/mcp/connectors/cn.weishenai.meteo/qingchuan-meteo/badges/score.svg)](https://glama.ai/mcp/connectors/cn.weishenai.meteo/qingchuan-meteo)
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-xiaoguo123456-qc-meteo-e27ebae5/badge.svg)](https://www.tensorblock.co/mcp/servers/github-xiaoguo123456-qc-meteo-e27ebae5)
[![English README](https://img.shields.io/badge/Docs-English-informational.svg)](./README.en.md)

![晴川观象 · 免费城市天气、全国实时预警与数值天气预报 API](./assets/weather-warnings-cover.jpg)

**晴川观象（[meteo.weishenai.cn](https://meteo.weishenai.cn/weather-api/?from=github)）** 是一套面向开发者、AI Agent 与气象/新能源场景的**免费开放气象与能源数据平台**（免信用卡、免企业审核），一套个人 Token 同时打通 **REST API**、**OpenAPI 3.1（`/api/openapi.json`）**、**零依赖命令行 CLI（`qc-meteo`）**、**AI Agent `SKILL.md`** 与 **Remote MCP Server（Streamable HTTP，9 个内置只读 Tool）**：

- **商业级中国城市天气 API**：内置全国 **3,577 个省/市/区县** 离线地理库（含全部 117 个少数民族自治县/州与功能区），支持简称、省+市组合、拼音、6 位国标 `adcode` 与同名消歧（`朝阳市` vs `朝阳区`）；单次请求返回实况中文天气、Steadman 体感温度、中文风向与蒲福风力等级、7–14 天日预报（支持 `hours=0` 纯日预报）、24–72 小时逐时预报、5 项生活指数，并**自动附带当前生效预警**。
- **全国实时气象灾害预警 API**：每 5 分钟同步中央气象台（`nmc.cn`）全国 1,100+ 条省/市/县三级实时预警（WMO SWIC CMA CAP 自动容灾兜底），支持按城市、`adcode`、省份、预警等级（红/橙/黄/蓝）与灾种过滤，返回完整正文与防御指南。
- **4 大全球数值天气预报模型同台对比**：ECMWF IFS（0.25°）、ECMWF AIFS AI 大模型（0.25°）、NOAA GFS（0.25°）、中国 CMA GRAPES（0.125°），涵盖 10m/80m/100m 风速、GHI/DNI/DHI 太阳辐射、高中低云量等 20+ 要素，最长 14–16 天逐时预报。
- **ECMWF 51 成员集合预报（中国全境）**：自主直读 ECMWF Open Data（CC-BY-4.0），直接返回 `mean / p10 / p50 / p90 / min / max` 分位数统计。
- **ERA5 历史气象再分析（支持多年自动分段导出 CSV）**：1940 年至今逐小时历史气象数据，国内节点直连稳定访问，免 CDS 排队；`qc-meteo archive` 支持一次指定多年跨度并自动按年拉取拼接为单个 CSV。
- **29 省电力现货电价 & 17,842 场站风光功率预测（v1.3.0 新增）**：开放 29 个省级/区域电网日前与实时出清电价（`/api/v1/meteo/spot-price`）、全国 17,842 个风电/光伏场站目录检索（`/api/v1/meteo/stations`）以及单站 14 天 / 全国七大区域多模型出力与爬坡预警（`/api/v1/meteo/power-forecast`）。
- **AI 原生接入（CLI + `SKILL.md` + Remote MCP）**：适配 Claude Code、Cursor、Antigravity、OpenClaw、Windsurf、Cline、Cherry Studio、WorkBuddy、Dify、Coze。

---

## 在线效果预览

| 商业级城市天气 + 实时预警（3,577 城） | 4 大数值天气预报模型同台对比 |
| :---: | :---: |
| ![城市天气](./assets/shot-weather.png) | ![数值预报](./assets/shot-forecast.png) |

| ECMWF 51 成员集合预报（中国区） | 一句话接入 AI 助手（CLI + SKILL.md + MCP） |
| :---: | :---: |
| ![集合预报](./assets/shot-ensemble.png) | ![AI 接入](./assets/shot-ai.png) |

---

## 快速开始

### 1. 免费领取专属 API Token

访问 [晴川观象 · AI 接入页](https://meteo.weishenai.cn/#api-ai?from=github)，邮箱注册/登录后系统自动发放个人专属 Token（`qc_live_...`），免企业审核，即领即用。

### 2. 直接调用 REST API（cURL / Python / Node.js）

```bash
# 公开城市模糊搜索（无需 Token）
curl -sG "https://meteo.weishenai.cn/api/v1/meteo/cities" --data-urlencode "q=北京"

# 商业级城市天气（实况 + 7天 + 24h + 生活指数 + 实时预警）
curl -sG "https://meteo.weishenai.cn/api/v1/meteo/weather" \
  --data-urlencode "city=北京" -d "days=7" -d "hours=24" \
  -H "Authorization: Bearer qc_live_YOUR_TOKEN"

# 全国或指定城市实时气象灾害预警
curl -sG "https://meteo.weishenai.cn/api/v1/meteo/warnings" \
  --data-urlencode "city=武汉" -d "include_detail=true" \
  -H "Authorization: Bearer qc_live_YOUR_TOKEN"

# 29 省电力现货出清电价（元/MWh）
curl -sG "https://meteo.weishenai.cn/api/v1/meteo/spot-price" \
  --data-urlencode "province=江苏" \
  -H "Authorization: Bearer qc_live_YOUR_TOKEN"
```

**Python 示例（零第三方依赖）**：

```python
import json, urllib.parse, urllib.request

TOKEN = "qc_live_YOUR_TOKEN"
url = "https://meteo.weishenai.cn/api/v1/meteo/weather?" + urllib.parse.urlencode(
    {"city": "北京", "days": 7, "hours": 24}
)
req = urllib.request.Request(url, headers={"Authorization": f"Bearer {TOKEN}"})
with urllib.request.urlopen(req, timeout=20) as resp:
    data = json.loads(resp.read().decode("utf-8"))

print(data["location"]["display_name"], data["now"]["text"], f'{data["now"]["temp"]}°C')
```

**Node.js / TypeScript 示例（原生 `fetch`）**：

```js
const res = await fetch(
  "https://meteo.weishenai.cn/api/v1/meteo/weather?city=上海&days=7&hours=24",
  { headers: { Authorization: "Bearer qc_live_YOUR_TOKEN" } }
);
const data = await res.json();
console.log(data.location.display_name, data.now.text, `${data.now.temp}°C`);
```

### 3. 安装 `qc-meteo` CLI（零第三方依赖）

```bash
# 方式 A：通过 PyPI 直接安装（推荐，零第三方依赖）
pip install qc-meteo

# 方式 B：一键安装脚本（同时写入 ~/.agents/skills/qingchuan-meteo/SKILL.md）
curl -fsSL "https://meteo.weishenai.cn/api/v1/cli/install.sh" | sh

# 登录保存 Token
qc-meteo auth login --token "qc_live_YOUR_TOKEN"
```

常用命令：

```bash
# 1）模糊搜索中国省市区县
qc-meteo cities 朝阳

# 2）查询商业级城市天气（含实时、7天、24h、生活指数与生效预警）
qc-meteo weather --city 北京 --format text

# 3）查询全国或指定城市/省份/级别实时气象预警
qc-meteo warnings --level orange --limit 20
qc-meteo warnings --city 武汉 --detail

# 4）4 大数值预报模型 100m 风速与辐照度对比并导出 CSV
qc-meteo forecast --city 江苏南通 --model ifs,aifs,gfs,grapes --preset wind_power --days 7 --format csv -o nantong.csv

# 5）查询中国区 ECMWF 51 成员集合预报
qc-meteo ensemble --city 河北张北 --days 7 --format json

# 6）下载 ERA5 历史逐小时气象数据（v1.3.0 支持多年跨度自动按年分段拼接导出单个 CSV）
qc-meteo archive --city 甘肃酒泉 --start 2023-01-01 --end 2025-12-31 --hourly temperature_2m,wind_speed_100m,shortwave_radiation --format csv -o jiuquan_3yr_era5.csv

# 7）查询中国 29 省电力现货日前与实时出清电价（v1.3.0 新增）
qc-meteo spot-price --province 江苏 --format text
qc-meteo spot-price --province 山东 --format csv -o shandong_spot.csv

# 8）检索全国 17,842 个新能源场站并查询风光功率预测（v1.3.0 新增）
qc-meteo stations --q 张北 --type wind --limit 10
qc-meteo power-forecast --station-id zhangbei-wind --model ifs --format text
qc-meteo power-forecast --region 西北 --hours 24 --format text
```

### 4. 零安装 Remote MCP Server（Streamable HTTP）

**Claude Code 一行接入**：

```bash
claude mcp add --transport http qingchuan-meteo https://meteo.weishenai.cn/api/mcp \
  --header "Authorization: Bearer qc_live_YOUR_TOKEN"
```

**Cursor / Claude Desktop / Cherry Studio / WorkBuddy / Windsurf / Dify / Coze**（见 [`mcp.json`](./mcp.json)）：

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

内置 9 个只读 MCP Tools：`search_china_cities`、`get_city_weather`、`get_weather_warnings`、`get_weather_forecast`、`compare_nwp_models`、`get_spot_price`、`get_power_forecast`、`search_station`、`list_meteo_catalog`。

**本地 stdio MCP 代理 / Docker（适用于仅支持 stdio 的 MCP 客户端）**：

```bash
# 方式 A：通过已安装的 CLI（零依赖，通过 QINGCHUAN_API_KEY 传 Token；无 Key 也可完成握手与 tools/list）
QINGCHUAN_API_KEY=qc_live_YOUR_TOKEN qc-meteo mcp

# 方式 B：通过仓库 Dockerfile 运行
docker build -t qc-meteo-mcp .
docker run --rm -i -e QINGCHUAN_API_KEY=qc_live_YOUR_TOKEN qc-meteo-mcp
```

### 5. Agent Skill（Claude Code / OpenClaw / Antigravity / Codex）

仓库同时在根目录 `./SKILL.md` 和 `./skills/qingchuan-meteo/SKILL.md` 提供标准 Skill 定义，支持直接安装或让 Agent 读取 `https://meteo.weishenai.cn/api/v1/cli/SKILL.md`。

---

## REST API 接口一览

| 接口 | 鉴权 | 核心能力 |
| :--- | :---: | :--- |
| `GET /api/v1/meteo/cities` | 公开 | 全国 3,577 省/市/区县模糊搜索（简称、拼音、6 位 `adcode`、重名消歧） |
| `GET /api/v1/meteo/weather` | Token | 商业级城市天气（实况 + 体感 + 7–14 天 + 24–72 小时 + 生活指数 + 实时预警） |
| `GET /api/v1/meteo/warnings` | Token | 全国省/市/县三级实时气象灾害预警（每 5 分钟同步中央气象台 + 详情与防御指南） |
| `GET /api/v1/meteo/forecast` | Token | 4 大全球 NWP 模型（ECMWF IFS / AIFS / GFS / GRAPES）逐时预报 |
| `GET /api/v1/meteo/compare` | Token | 多模型横向对比与最大分歧分析 |
| `GET /api/v1/meteo/ensemble` | Token | 中国区 ECMWF 51 成员集合预报（`mean / p10 / p50 / p90 / min / max`） |
| `GET /api/v1/meteo/archive` | Token | 1940 年至今 ERA5 逐时历史气象再分析（服务端按季度并行分片 + 7 天缓存） |
| `GET /api/v1/meteo/elevation` | Token | 高精度海拔高程查询（单次支持最多 100 个轨迹坐标点） |
| `GET /api/v1/meteo/spot-price` | Token | 29 省电力现货日前与实时出清电价（元/MWh）及峰谷价差摘要 |
| `GET /api/v1/meteo/spot-price/dates` | 公开 | 已留存电力现货电价交易日列表与 29 省目录 |
| `GET /api/v1/meteo/stations` | 公开 | 全国 17,842 个风电/光伏新能源场站目录检索 |
| `GET /api/v1/meteo/power-forecast` | Token | 单站 14 天风光功率预测，或全国 17,842 场站七大区域出力与爬坡预警 |
| `GET /api/openapi.json` | 公开 | OpenAPI 3.1 完整规范（支持 Dify / Coze / Apifox 一键导入，Swagger UI 见 `/api/docs`） |
| `POST /api/mcp` | Token | Streamable HTTP Remote MCP Server（9 个面向 LLM 优化的只读气象与能源工具） |

## 相关页面

- [免费中国城市天气 API 专题](https://meteo.weishenai.cn/weather-api/?from=github)
- [全国气象灾害预警 API 专题](https://meteo.weishenai.cn/warnings/?from=github)
- [数值天气预报与 ERA5 历史数据专题](https://meteo.weishenai.cn/nwp-api/?from=github)
- [AI Agent Skill 与 Remote MCP 接入](https://meteo.weishenai.cn/ai-skill/?from=github)
- [新能源功率预测、葵花-9 卫星云图与电力现货](https://meteo.weishenai.cn/power-forecast/?from=github)

## License

MIT
