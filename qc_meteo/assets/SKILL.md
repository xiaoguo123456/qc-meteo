---
name: qingchuan-meteo
description: 通过晴川观象气象开放平台（qc-meteo CLI 或 REST API）查询中国 3,577 城商业级天气与全国实时气象预警、任意经纬度 4 大全球数值天气预报模型（ECMWF IFS/AIFS、NOAA GFS、CMA GRAPES）、51 成员集合预报、ERA5 历史数据、29 省电力现货电价与 17,842 新能源场站风光功率预测。当用户需要查询天气、气象预警、风光新能源气象/功率曲线、电力现货电价、多模型分歧度或导出 CSV 数据时使用此 Skill。
---

# 晴川观象气象数据 Skill

## 认证检查
首次使用前确认本机是否已配置 Token：
```bash
qc-meteo auth status --format json
```
若未安装 CLI，可一键安装：
```bash
curl -fsSL https://meteo.weishenai.cn/api/v1/cli/install.sh | sh
qc-meteo auth login --token "<YOUR_API_KEY>"
```
也可以通过环境变量 `QINGCHUAN_API_KEY` 临时传入，或直接用 `curl` 访问 `https://meteo.weishenai.cn/api/v1/meteo/forecast`（Header 带 `Authorization: Bearer <YOUR_API_KEY>`）。

## 常用命令（均返回统一 JSON 信封 `{"ok": true, "data": ...}`）

1. **城市模糊搜索与商业级城市天气（推荐日常天气查询）**
```bash
# 搜索全国 3,577 省/市/区县（支持简称、省市组合、拼音、adcode，位置参数与 --q 均可）
qc-meteo cities 朝阳 --format text
qc-meteo cities --q 朝阳 --format json

# 一键查实况 + 生效预警 + 未来 7–14 天 + 逐时 + 生活指数（穿衣/带伞/防晒/运动/洗车）
qc-meteo weather --city 北京 --days 7 --hours 24 --format json
qc-meteo weather --city 江苏南通 --format text

# 查询全国或指定城市/省份的实时气象灾害预警（红/橙/黄/蓝，加 --detail 输出完整正文与防御指南）
qc-meteo warnings --city 南京 --detail --format text
qc-meteo warnings --province 陕西 --level 橙 --format json
```

2. **查看可用模型与要素目录**
```bash
qc-meteo models --format json
```

3. **按城市或坐标查询多模型数值天气预报与导出 CSV**
- 所有命令均支持 `--city 南京`、`--adcode 320100` 或 `--lat 31.98 --lon 121.09`
- 预设：`basic`（常规）、`wind_power`（风电）、`solar_power`（光伏）、`extreme`（极端）
```bash
qc-meteo forecast --city 江苏南通 --model ecmwf_ifs025 --preset solar_power --days 3 --format json

# 导出 CSV 供 Python / Pandas 画图或回测
qc-meteo forecast --lat 41.16 --lon 114.70 --model ifs,gfs --preset wind_power --days 7 --format csv --output ./zhangbei_wind.csv
```

4. **多模型横向对比（评估预报不确定性与分歧度）**
```bash
qc-meteo compare --lat 31.98 --lon 121.09 --variable shortwave_radiation --models ifs,aifs,gfs,grapes --days 3 --format json
```

5. **ERA5 历史气象再分析数据（支持多年自动按年分段合并 CSV）**
```bash
# 查询历史气象再分析（ERA5 约有 5 天发布延迟，跨度超 1 年自动分段拉取并合并）
qc-meteo archive --lat 31.98 --lon 121.09 --start 2023-01-01 --end 2025-12-31 --model era5_seamless --hourly temperature_2m,wind_speed_100m,shortwave_radiation --format csv --output era5_3years.csv

# 查询近几日短期历史分析场 + 未来预报
qc-meteo forecast --lat 31.98 --lon 121.09 --model ifs --past-days 7 --days 7 --format json
```

6. **ECMWF 51 成员集合预报与批量海拔查询（单次支持最多 100 个轨迹点）**
```bash
qc-meteo ensemble --lat 31.98 --lon 121.09 --hourly temperature_2m,wind_speed_100m,shortwave_radiation,precipitation --days 7 --format json
qc-meteo elevation --lat 31.98,32.05 --lon 121.09,118.78 --format text
```

7. **29 省电力现货出清电价 & 新能源场站功率预测**
```bash
# 查看已留存交易日与 29 省目录（免 Token）
qc-meteo spot-price --list-dates --format text

# 查询全国或指定省份最新日前/实时现货电价与峰谷价差，或导出 96 点 CSV
qc-meteo spot-price --province 江苏 --format text
qc-meteo spot-price --province 山东 --format csv -o shandong_spot.csv

# 检索全国风电/光伏场站并查询单站四模型功率预测或全国区域爬坡预警（支持导出 CSV）
qc-meteo stations 张北 --type wind --format text
qc-meteo power-forecast --station-id zhangbei-wind --model all --format text
qc-meteo power-forecast --station-id zhangbei-wind --model ifs --format csv -o zhangbei_power.csv
qc-meteo power-forecast --region 西北 --hours 24 --format text
```

## 最佳实践
- 分析风光出力时，优先同时对比 `ifs`（ECMWF IFS）和 `gfs`（NOAA GFS）以识别模型分歧风险。
- 需要给用户展示趋势分析时，先总结极值、峰值时段和风险窗口，必要时导出 CSV 进一步计算。
