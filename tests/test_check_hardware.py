import unittest
from check_hardware import format_report, recommend_model


class TestCheckHardware(unittest.TestCase):
    def test_minimal_tier_8gb_ram_no_gpu(self):
        rec = recommend_model(ram_gb=8.0, vram_gb=0.0)
        self.assertEqual(rec.tier, "minimal")
        self.assertTrue(any("3B" in m for m in rec.models))

    def test_standard_tier_16gb_ram_no_gpu(self):
        rec = recommend_model(ram_gb=16.0, vram_gb=0.0)
        self.assertEqual(rec.tier, "standard")
        self.assertTrue(any("Bielik" in m for m in rec.models))

    def test_gpu_mid_tier_8gb_vram(self):
        rec = recommend_model(ram_gb=16.0, vram_gb=8.0)
        self.assertEqual(rec.tier, "gpu_mid")
        self.assertTrue(any("Bielik-11B" in m for m in rec.models))

    def test_gpu_high_tier_16gb_vram(self):
        rec = recommend_model(ram_gb=32.0, vram_gb=16.0)
        self.assertEqual(rec.tier, "gpu_high")
        self.assertTrue(any("14B" in m for m in rec.models))

    def test_format_report_contains_polish_sections(self):
        report = format_report(ram_gb=16.0, vram_gb=0.0, cpu_cores=8, gpu_name=None)
        self.assertIn("Otwarta Akademia Lokalnego AI", report)
        self.assertIn("16.0 GB", report)
        self.assertIn("Bielik", report)


if __name__ == "__main__":
    unittest.main()
