import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_hardware import build_report_data, format_report, is_integrated_gpu, main, recommend_model


class TestCheckHardware(unittest.TestCase):
    def test_minimal_tier_8gb_ram_no_gpu(self):
        rec = recommend_model(ram_gb=8.0, vram_gb=0.0)
        self.assertEqual(rec.tier, "minimal")
        self.assertTrue(any("Llama-3.2-3B" in m or "Gemma-4-E2B" in m for m in rec.models))

    def test_standard_tier_16gb_ram_no_gpu(self):
        rec = recommend_model(ram_gb=16.0, vram_gb=0.0)
        self.assertEqual(rec.tier, "standard")
        self.assertTrue(any("Bielik-4.5B" in m for m in rec.models))

    def test_gpu_entry_tier_4gb_vram(self):
        rec = recommend_model(ram_gb=16.0, vram_gb=4.0)
        self.assertEqual(rec.tier, "gpu_entry")
        self.assertTrue(any("Bielik-4.5B-v3.0" in m for m in rec.models))
        self.assertTrue(any("Qwen3.5-4B" in m for m in rec.models))
        self.assertTrue(any("Gemma-4-E2B-it" in m for m in rec.models))

    def test_gpu_mid_tier_8gb_vram(self):
        rec = recommend_model(ram_gb=16.0, vram_gb=8.0)
        self.assertEqual(rec.tier, "gpu_mid")
        self.assertTrue(any("Bielik-11B-v3.2" in m for m in rec.models))

    def test_gpu_high_tier_16gb_vram(self):
        rec = recommend_model(ram_gb=32.0, vram_gb=16.0)
        self.assertEqual(rec.tier, "gpu_high")
        self.assertTrue(any("14B" in m for m in rec.models))

    def test_format_report_contains_polish_sections(self):
        report = format_report(ram_gb=16.0, vram_gb=4.0, cpu_cores=8, gpu_name="NVIDIA GeForce RTX 2050")
        self.assertIn("Otwarta Akademia Lokalnego AI", report)
        self.assertIn("RTX 2050 (4.0 GB VRAM)", report)
        self.assertIn("gpu_entry", report)
        self.assertIn("Bielik-4.5B", report)

    def test_json_output_flag(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["--ram", "16", "--vram", "4", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["ram_gb"], 16.0)
        self.assertEqual(payload["vram_gb"], 4.0)
        self.assertEqual(payload["recommendation"]["tier"], "gpu_entry")
        self.assertIsInstance(payload["recommendation"]["models"], list)

    def test_build_report_data_structure(self):
        data = build_report_data(ram_gb=8.0, vram_gb=0.0, cpu_cores=4, gpu_name=None)
        self.assertEqual(data["cpu_cores"], 4)
        self.assertEqual(data["recommendation"]["tier"], "minimal")

    def test_is_integrated_gpu_distinguishes_amd_igpu_from_rx(self):
        self.assertTrue(is_integrated_gpu("Intel(R) Iris(R) Xe Graphics"))
        self.assertTrue(is_integrated_gpu("AMD Radeon(TM) Graphics"))
        self.assertTrue(is_integrated_gpu("AMD Radeon Graphics"))
        self.assertTrue(is_integrated_gpu("AMD Radeon Vega 8 Graphics"))
        self.assertFalse(is_integrated_gpu("AMD Radeon RX 6600"))
        self.assertFalse(is_integrated_gpu("AMD Radeon RX 7800 XT"))
        self.assertFalse(is_integrated_gpu("NVIDIA GeForce RTX 2050"))


if __name__ == "__main__":
    unittest.main()
