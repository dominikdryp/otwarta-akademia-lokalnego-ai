#!/usr/bin/env python3
"""Proste narzędzie CLI dobierające lokalny, otwarty model AI do parametrów komputera.

Nie wymaga zewnętrznych bibliotek (wyłącznie biblioteka standardowa Pythona 3).
"""

from __future__ import annotations

import argparse
import ctypes
import json
import os
import platform
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Recommendation:
    tier: str
    title: str
    models: tuple[str, ...]
    quantization: str
    use_cases: str
    tip: str


def detect_ram_gb() -> float:
    """Wykrywa łączną pamięć RAM w GB (Windows / Linux / macOS)."""
    system = platform.system()
    if system == "Windows":
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        stat = MEMORYSTATUSEX()
        stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
            return round(stat.ullTotalPhys / (1024 ** 3), 1)
    elif system == "Linux":
        try:
            with open("/proc/meminfo", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("MemTotal:"):
                        kb = int(line.split()[1])
                        return round(kb / (1024 ** 2), 1)
        except OSError:
            pass
    elif system == "Darwin":
        try:
            out = subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True).strip()
            return round(int(out) / (1024 ** 3), 1)
        except (OSError, subprocess.SubprocessError, ValueError):
            pass
    return 0.0


def detect_nvidia_vram_gb() -> tuple[str | None, float]:
    """Wykrywa kartę NVIDIA i ilość VRAM w GB za pomocą nvidia-smi."""
    if not shutil.which("nvidia-smi"):
        return None, 0.0
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=5,
        ).strip()
        if not out:
            return None, 0.0
        first_line = out.splitlines()[0]
        name, mem_mib = [part.strip() for part in first_line.split(",", 1)]
        return name, round(float(mem_mib) / 1024.0, 1)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None, 0.0


def is_integrated_gpu(name: str) -> bool:
    """Rozpoznaje popularne zintegrowane układy GPU, nie myląc ich z dedykowanymi kartami AMD RX."""
    low = name.lower()
    if "rx " in low:
        return False
    return any(
        k in low
        for k in (
            "intel",
            "uhd",
            "iris",
            "basic display",
            "radeon(tm) graphics",
            "radeon graphics",
            "vega",
        )
    )


def detect_windows_gpu_fallback() -> tuple[str | None, float]:
    """Awaryjny odczyt karty graficznej na Windows przez CIM (gdy brak nvidia-smi)."""
    if platform.system() != "Windows" or not shutil.which("powershell"):
        return None, 0.0
    cmd = (
        "Get-CimInstance Win32_VideoController | "
        "Select-Object Name, AdapterRAM | ConvertTo-Json -Compress"
    )
    try:
        out = subprocess.check_output(
            ["powershell", "-NoProfile", "-Command", cmd],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=6,
        ).strip()
        if not out:
            return None, 0.0
        raw = json.loads(out)
        items = raw if isinstance(raw, list) else [raw]
        best_name: str | None = None
        best_vram = 0.0
        for item in items:
            if not isinstance(item, dict):
                continue
            name = str(item.get("Name") or "").strip()
            adapter_ram = item.get("AdapterRAM")
            if not name:
                continue
            vram = round(int(adapter_ram) / (1024 ** 3), 1) if isinstance(adapter_ram, (int, float)) and adapter_ram > 0 else 0.0
            if is_integrated_gpu(name):
                vram = 0.0
            if best_name is None or vram > best_vram:
                best_name = name
                best_vram = vram
        return best_name, best_vram
    except (OSError, subprocess.SubprocessError, ValueError):
        return None, 0.0


def detect_gpu() -> tuple[str | None, float]:
    """Wykrywa nazwę GPU i ilość dedykowanego VRAM w GB."""
    name, vram = detect_nvidia_vram_gb()
    if name is not None:
        return name, vram
    return detect_windows_gpu_fallback()


def recommend_model(ram_gb: float, vram_gb: float) -> Recommendation:
    """Klasyfikuje sprzęt i zwraca rekomendację otwartych modeli AI offline."""
    if vram_gb >= 11.5:
        return Recommendation(
            tier="gpu_high",
            title="Stacja z mocnym GPU (12+ GB VRAM)",
            models=(
                "Bielik-11B-v3.2-Instruct (GGUF Q6_K / Q8_0)",
                "Qwen3-14B (GGUF Q4_K_M)",
            ),
            quantization="Q6_K lub Q8_0 (dla 11B) / Q4_K_M (dla 14B)",
            use_cases="Zaawansowana analiza długich dokumentów PDF (lokalny RAG), świetna polszczyzna i wysoka szybkość generowania.",
            tip="Włącz pełny GPU Offload, aby wszystkie warstwy modelu działały bezpośrednio w pamięci VRAM.",
        )

    if vram_gb >= 7.5:
        return Recommendation(
            tier="gpu_mid",
            title="Komputer z dedykowanym GPU (8 GB VRAM)",
            models=(
                "Bielik-11B-v3.2-Instruct (GGUF Q4_K_M)",
                "Qwen3.5-9B (GGUF Q4_K_M)",
            ),
            quantization="Q4_K_M",
            use_cases="Płynna praca po polsku, kodowanie, streszczanie skryptów i lokalny RAG na notatkach oraz dokumentach NGO.",
            tip="Dla modelu 11B ustaw kontekst na 4096-8192 tokenów i kwantyzację KV cache (Q8_0), aby całość zmieściła się w VRAM.",
        )

    if vram_gb >= 3.5:
        return Recommendation(
            tier="gpu_entry",
            title="Laptop z podstawowym GPU (4 GB VRAM)",
            models=(
                "Bielik-4.5B-v3.0-Instruct (GGUF Q4_K_M)",
                "Qwen3.5-4B (GGUF Q4_K_M)",
                "Gemma-4-E2B-it (GGUF Q4_K_M)",
            ),
            quantization="Q4_K_M (z 8-bitowym KV cache)",
            use_cases="Szybka praca z polskimi notatkami (24-50 tokenów/s na GPU), streszczenia wykładów, ekstrakcja JSON i nauka kodu.",
            tip="W KoboldCpp użyj --autofit --autofitpadding 256 --quantkv q8_0 (a w LM Studio włącz Q8 KV Cache), aby zmieścić większość lub 100% warstw w 4 GB VRAM.",
        )

    if ram_gb >= 14.0:
        return Recommendation(
            tier="standard",
            title="Standardowy laptop (16 GB RAM, tryb CPU)",
            models=(
                "Gemma-4-E2B-it (GGUF Q4_K_M)",
                "Bielik-4.5B-v3.0-Instruct (GGUF Q4_K_M)",
            ),
            quantization="Q4_K_M",
            use_cases="Naturalna polszczyzna, tworzenie fiszek, streszczenia wykładów i redagowanie pism całkowicie offline bez dedykowanej karty.",
            tip="Gemma-4-E2B-it osiąga na samym CPU ponad 13 tokenów/s, a Bielik-4.5B daje najlepszą polszczyznę. Zamknij ciężkie karty przeglądarki przed pracą.",
        )

    return Recommendation(
        tier="minimal",
        title="Lekki laptop (8 GB RAM, praca na CPU)",
        models=(
            "Gemma-4-E2B-it (GGUF Q4_K_M)",
            "Llama-3.2-3B-Instruct (GGUF Q4_K_M)",
        ),
        quantization="Q4_K_M",
        use_cases="Szybkie streszczenia krótszych tekstów, fiszki, proste pytania do notatek offline.",
        tip="Wybieraj lekkie modele 2B-3B w kwantyzacji Q4_K_M (zajmują ok. 2-3 GB na dysku i działają stabilnie na starszym laptopie).",
    )


def build_report_data(
    ram_gb: float,
    vram_gb: float,
    cpu_cores: int,
    gpu_name: str | None,
) -> dict[str, object]:
    rec = recommend_model(ram_gb, vram_gb)
    return {
        "system": f"{platform.system()} {platform.release()}",
        "cpu_cores": cpu_cores,
        "ram_gb": ram_gb,
        "vram_gb": vram_gb,
        "gpu_name": gpu_name,
        "recommendation": {
            **asdict(rec),
            "models": list(rec.models),
        },
    }


def format_report(ram_gb: float, vram_gb: float, cpu_cores: int, gpu_name: str | None) -> str:
    rec = recommend_model(ram_gb, vram_gb)
    if gpu_name:
        gpu_desc = f"{gpu_name} ({vram_gb} GB VRAM)" if vram_gb > 0 else f"{gpu_name} (zintegrowana / tryb CPU)"
    elif vram_gb > 0:
        gpu_desc = f"Symulowane GPU ({vram_gb} GB VRAM)"
    else:
        gpu_desc = "Brak wykrytego dedykowanego GPU (tryb CPU)"

    lines = [
        "=== Otwarta Akademia Lokalnego AI – Dobór modelu do sprzętu ===",
        f"System:      {platform.system()} {platform.release()}",
        f"Rdzenie CPU: {cpu_cores}",
        f"Pamięć RAM:  {ram_gb} GB",
        f"Karta GPU:   {gpu_desc}",
        "",
        f"Klasa sprzętu: {rec.title} [{rec.tier}]",
        "Polecane darmowe modele offline:",
        *(f"  - {m}" for m in rec.models),
        f"Zalecana kwantyzacja: {rec.quantization}",
        f"Zastosowanie: {rec.use_cases}",
        f"Wskazówka:    {rec.tip}",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        description="Sprawdza parametry komputera i poleca darmowe lokalne modele AI (offline)."
    )
    parser.add_argument("--ram", type=float, default=None, help="Ręcznie podana pamięć RAM w GB (tryb symulacji).")
    parser.add_argument("--vram", type=float, default=None, help="Ręcznie podana pamięć VRAM GPU w GB (tryb symulacji).")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Wypisz wynik jako obiekt JSON.")
    args = parser.parse_args(argv)

    ram_gb = args.ram if args.ram is not None else detect_ram_gb()
    if args.vram is not None:
        gpu_name, vram_gb = None, args.vram
    else:
        gpu_name, vram_gb = detect_gpu()

    cpu_cores = os.cpu_count() or 1
    if args.as_json:
        data = build_report_data(ram_gb, vram_gb, cpu_cores, gpu_name)
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(format_report(ram_gb, vram_gb, cpu_cores, gpu_name))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
