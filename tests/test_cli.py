from __future__ import annotations

import csv
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from qc_meteo import cli


class TestCliParsingAndFormatting(unittest.TestCase):
    def _run_cli(self, argv: list[str], fake_response: dict | list[dict]):
        captured_urls: list[str] = []
        responses = fake_response if isinstance(fake_response, list) else [fake_response]
        idx = {"n": 0}

        def fake_http_get(url: str, token: str, *, timeout: int = 30):
            captured_urls.append(url)
            resp = responses[min(idx["n"], len(responses) - 1)]
            idx["n"] += 1
            return resp

        buf = io.StringIO()
        with mock.patch.object(cli, "_http_get", side_effect=fake_http_get):
            with mock.patch.object(sys, "argv", ["qc-meteo"] + argv):
                with redirect_stdout(buf):
                    cli.main()
        return buf.getvalue(), captured_urls

    def test_cities_positional_and_text_format(self):
        payload = {
            "query": "朝阳",
            "count": 2,
            "cities": [
                {
                    "adcode": "110105",
                    "display_name": "北京市 · 朝阳",
                    "latitude": 39.9215,
                    "longitude": 116.4864,
                    "pinyin": "Chaoyang",
                },
                {
                    "adcode": "211300",
                    "display_name": "辽宁省 · 朝阳市",
                    "latitude": 41.5768,
                    "longitude": 120.4512,
                    "pinyin": "Chaoyang",
                },
            ],
        }
        out, urls = self._run_cli(["cities", "朝阳", "--format", "text"], payload)
        self.assertIn("q=%E6%9C%9D%E9%98%B3", urls[0])
        self.assertIn("匹配城市 2 个", out)
        self.assertIn("110105 | 北京市 · 朝阳", out)

        # --q flag still works and overrides positional
        _, urls2 = self._run_cli(["cities", "--q", "北京", "--limit", "5"], payload)
        self.assertIn("q=%E5%8C%97%E4%BA%AC", urls2[0])
        self.assertIn("limit=5", urls2[0])

    def test_warnings_detail_flag_and_defense_guide(self):
        long_desc = "大雾红色预警信号：" + ("能见度小于50米，请注意安全。" * 15)
        payload = {
            "source": "nmc",
            "total_active": 100,
            "matched": 1,
            "warnings": [
                {
                    "level": "红色",
                    "type": "大雾",
                    "title": "辽阳市气象台发布大雾红色预警信号",
                    "issue_time": "2026-12-23T08:45:00+08:00",
                    "description": long_desc,
                    "defense_guide": "1. 做好防雾工作；\n2. 驾驶人员控制车速。",
                }
            ],
        }
        out, urls = self._run_cli(
            ["--token", "qc_live_test", "warnings", "--city", "武汉", "--detail", "--format", "text"],
            payload,
        )
        self.assertIn("include_detail=true", urls[0])
        self.assertIn(long_desc, out)
        self.assertIn("防御指南:", out)
        self.assertIn("2. 驾驶人员控制车速。", out)

    def test_weather_text_includes_warnings_and_indices(self):
        payload = {
            "location": {"display_name": "北京市"},
            "now": {
                "text": "晴",
                "temp": -6.5,
                "feels_like": -11.3,
                "wind_dir": "西北风",
                "wind_scale": "2级",
                "humidity": 38,
            },
            "warnings": [
                {
                    "level": "黄色",
                    "type": "大风",
                    "title": "北京市气象台发布大风黄色预警",
                    "issue_time": "2026-12-23T08:00:00+08:00",
                }
            ],
            "daily": [
                {
                    "date": "2026-12-23",
                    "text": "晴",
                    "temp_min": -10,
                    "temp_max": -3,
                    "wind_dir": "北风",
                    "wind_scale_max": "3级",
                    "precipitation": 0.0,
                }
            ],
            "indices": [
                {"name": "穿衣", "level": "寒冷"},
                {"name": "带伞", "level": "不带伞"},
            ],
        }
        out, _ = self._run_cli(["--token", "qc_live_test", "weather", "--city", "北京", "--format", "text"], payload)
        self.assertIn("生效预警 (1 条):", out)
        self.assertIn("[黄色·大风]", out)
        self.assertIn("生活指数: 穿衣: 寒冷 | 带伞: 不带伞", out)

    def test_forecast_csv_file_preserves_record_boundaries(self):
        payload = {"hourly": {"time": ["08:00", "09:00"], "temperature_2m": [0, 1]}}
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / "forecast.csv"
            self._run_cli(["--token", "qc_live_test", "forecast", "--city", "北京", "-o", str(csv_path)], payload)
            with csv_path.open(encoding="utf-8", newline="") as f:
                self.assertEqual(list(csv.reader(f)), [
                    ["time", "temperature_2m"],
                    ["08:00", "0"],
                    ["09:00", "1"],
                ])

    def test_spot_price_csv_export_and_list_dates(self):
        payload = {
            "date": "2026-12-22",
            "unit": "元/MWh",
            "provinces": [
                {
                    "area_code": "370000000000",
                    "name": "山东",
                    "summary": {
                        "day_ahead_avg": 371.68,
                        "real_time_avg": 372.27,
                        "day_ahead_min": 271.95,
                        "day_ahead_max": 470.55,
                        "day_ahead_spread": 198.6,
                    },
                    "slots": [
                        {"start": 0, "end": 15, "label": "00:15", "day_ahead": 341.5, "real_time": 358.25},
                        {"start": 15, "end": 30, "label": "00:30", "day_ahead": 341.5, "real_time": 368.75},
                    ],
                }
            ],
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / "sub" / "shandong_spot.csv"
            out, urls = self._run_cli(
                ["--token", "qc_live_test", "spot-price", "--province", "山东", "--format", "csv", "-o", str(csv_path)],
                payload,
            )
            self.assertIn("include_slots=true", urls[0])
            res = json.loads(out)
            self.assertTrue(res["ok"])
            self.assertEqual(res["data"]["rows"], 2)
            rows = list(csv.reader(csv_path.read_text(encoding="utf-8").splitlines()))
            self.assertEqual(len(rows), 1 + res["data"]["rows"])
            self.assertEqual(rows[0], ["date", "area_code", "province", "slot_start", "slot_end", "time", "day_ahead", "real_time", "unit"])
            self.assertEqual(rows[1][2], "山东")
            self.assertEqual(rows[1][5], "00:15")
            self.assertEqual(rows[1][6], "341.5")

        # summary-only CSV
        summary_payload = {
            "date": "2026-12-22",
            "unit": "元/MWh",
            "provinces": [
                {
                    "area_code": "370000000000",
                    "name": "山东",
                    "solar_mechanism_price": 394.9,
                    "wind_mechanism_price": 394.9,
                    "summary": {
                        "day_ahead_avg": 371.68,
                        "real_time_avg": 372.27,
                        "day_ahead_min": 271.95,
                        "day_ahead_max": 470.55,
                        "day_ahead_spread": 198.6,
                        "day_ahead_peak_time": "16:45",
                        "day_ahead_valley_time": "12:15",
                    },
                }
            ],
        }
        csv_out, urls_sum = self._run_cli(
            ["--token", "qc_live_test", "spot-price", "--province", "山东", "--summary-only", "--format", "csv"],
            summary_payload,
        )
        self.assertIn("include_slots=false", urls_sum[0])
        rows_sum = list(csv.reader(csv_out.splitlines()))
        self.assertIn("day_ahead_spread", rows_sum[0])
        self.assertEqual(rows_sum[1][2], "山东")
        self.assertEqual(rows_sum[1][7], "198.6")

        # --list-dates works without API token
        dates_payload = {
            "latest_date": "2026-12-24",
            "total_dates": 2,
            "dates": [{"date": "2026-12-24", "has_curve": False, "has_average": True}],
            "provinces": [{"area_code": "320000000000", "name": "江苏"}],
        }
        with mock.patch.object(cli, "_load_cfg", return_value={}):
            with mock.patch.dict("os.environ", {}, clear=False):
                out_dates, urls_dates = self._run_cli(["spot-price", "--list-dates", "--format", "text"], dates_payload)
        self.assertTrue(urls_dates[0].endswith("/api/v1/meteo/spot-price/dates"))
        self.assertIn("最新: 2026-12-24", out_dates)
        self.assertIn("江苏", out_dates)

    def test_power_forecast_all_models_and_regional_text_and_csv(self):
        all_payload = {
            "mode": "station_all_models",
            "station": {"id": "zhangbei-wind", "name": "张北风电", "province": "河北省", "type": "wind"},
            "forecasts": {
                "ifs": {
                    "model": "ifs",
                    "model_name": "ECMWF IFS",
                    "days": [{"date": "2026-12-23", "power_peak_kw": 12000, "energy_kwh": 180000}],
                    "hourly": [{"time": "2026-12-23T00:00+08:00", "power_kw": 8000, "wind_speed": 9.2}],
                },
                "gfs": {
                    "model": "gfs",
                    "model_name": "NOAA GFS",
                    "days": [{"date": "2026-12-23", "power_peak_kw": 11500, "energy_kwh": 170000}],
                    "hourly": [{"time": "2026-12-23T00:00+08:00", "power_kw": 7500, "wind_speed": 8.9}],
                },
            },
            "errors": {},
        }
        out_txt, _ = self._run_cli(
            ["--token", "qc_live_test", "power-forecast", "--station-id", "zhangbei-wind", "--model", "all", "--format", "text"],
            all_payload,
        )
        self.assertIn("[ECMWF IFS]", out_txt)
        self.assertIn("[NOAA GFS]", out_txt)
        self.assertIn("峰值 12000 kW", out_txt)

        out_csv, _ = self._run_cli(
            ["--token", "qc_live_test", "power-forecast", "--station-id", "zhangbei-wind", "--model", "all", "--format", "csv"],
            all_payload,
        )
        rows = list(csv.reader(out_csv.splitlines()))
        self.assertEqual(rows[0][:5], ["station_id", "station_name", "model", "time", "power_kw"])
        self.assertEqual(len(rows), 3)

        reg_payload = {
            "mode": "regional_outlook",
            "station_count": 17855,
            "totals": {
                "capacity_mw": 1164247.4,
                "current_mw": 23318.8,
                "peak_mw": 211081.0,
                "confidence": 95,
                "series": [{"time": "2026-12-23T00:00", "p10_kw": 6000000, "p50_kw": 23318800, "p90_kw": 49000000, "ramp_kw": 0, "confidence": 95}],
            },
            "regions": [
                {
                    "region": "西北",
                    "station_count": 3970,
                    "capacity_mw": 529813.2,
                    "series": [
                        {"time": "2026-12-23T00:00", "p10_kw": 6200000, "p50_kw": 20985900, "p90_kw": 42500000, "ramp_kw": 0, "confidence": 86},
                        {"time": "2026-12-23T01:00", "p10_kw": 8600000, "p50_kw": 25000000, "p90_kw": 61500000, "ramp_kw": 4014100, "confidence": 80},
                    ],
                }
            ],
            "alerts": [],
        }
        reg_txt, _ = self._run_cli(
            ["--token", "qc_live_test", "power-forecast", "--region", "西北", "--format", "text"],
            reg_payload,
        )
        self.assertIn("[西北] 3970 站", reg_txt)
        self.assertIn("当前 P50 20985.9 MW", reg_txt)
        self.assertIn("区间峰值 25000.0 MW", reg_txt)

        reg_csv, _ = self._run_cli(
            ["--token", "qc_live_test", "power-forecast", "--region", "西北", "--format", "csv"],
            reg_payload,
        )
        reg_rows = list(csv.reader(reg_csv.splitlines()))
        self.assertEqual(len(reg_rows), 3)  # header + 2 西北 rows (not polluted by 全国)
        self.assertEqual(reg_rows[1][0], "西北")

    def test_elevation_batch_coords_and_validation(self):
        payload = {"elevation": [4.0, 18.5]}
        out, urls = self._run_cli(
            ["--token", "qc_live_test", "elevation", "--lat", "31.98, 32.05", "--lon", "121.09, 118.78", "--format", "text"],
            payload,
        )
        self.assertIn("latitude=31.98%2C32.05", urls[0])
        self.assertIn("longitude=121.09%2C118.78", urls[0])
        self.assertIn("点 1: 4.0 m", out)
        self.assertIn("点 2: 18.5 m", out)

        with self.assertRaises(SystemExit) as ctx:
            self._run_cli(
                ["--token", "qc_live_test", "elevation", "--lat", "31.98,32.05", "--lon", "121.09"],
                payload,
            )
        self.assertEqual(ctx.exception.code, 1)

    def test_merge_hourly_parts_pads_missing_columns(self):
        parts = [
            {"hourly": {"time": ["t1", "t2"], "a": [1, 2]}},
            {"hourly": {"time": ["t3", "t4"], "a": [3, 4], "b": [10, 20]}},
        ]
        merged = cli._merge_hourly_parts(parts)
        self.assertEqual(merged["hourly"]["time"], ["t1", "t2", "t3", "t4"])
        self.assertEqual(merged["hourly"]["a"], [1, 2, 3, 4])
        self.assertEqual(merged["hourly"]["b"], [None, None, 10, 20])

    def test_stations_positional_sort_offset(self):
        payload = {
            "total": 1,
            "stations": [
                {"id": "gem:1", "name": "张北风电", "province": "河北省", "type": "wind", "capacity_kw": 200000}
            ],
        }
        out, urls = self._run_cli(
            ["stations", "张北", "--type", "wind", "--sort", "name", "--offset", "20", "--format", "text"],
            payload,
        )
        self.assertIn("q=%E5%BC%A0%E5%8C%97", urls[0])
        self.assertIn("sort=name", urls[0])
        self.assertIn("offset=20", urls[0])
        self.assertIn("200.0 MW", out)


if __name__ == "__main__":
    unittest.main()
