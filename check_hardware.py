#!/usr/bin/env python3
"""Proste narzędzie CLI dobierające lokalny, otwarty model AI do parametrów komputera.

Nie wymaga zewnętrznych bibliotek (wyłącznie biblioteka standardowa Pythona 3).
"""

from __future__ import annotations

import argparse
import ctypes
import os
import platform
import shutil
import subprocess
import sys
from dataclasses import dataclass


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


def recommend_model(ram_gb: float, vram_gb: float) -> Recommendation:
    """Klasyfikuje sprzęt i zwraca rekomendację otwartych modeli AI offline."""
    if vram_gb >= 11.5:
        return Recommendation(
            tier="gpu_high",
            title="Stacja z mocnym GPU (12+ GB VRAM)",
            models=(
                "Bielik-11B-v2.3-Instruct (GGUF Q6_K / Q8_0)",
                "Qwen2.5-14B-Instruct (GGUF Q4_K_M)",
            ),
            quantization="Q6_K lub Q8_0 (dla 11B) / Q4_K_M (dla 14B)",
            use_cases="Zaawansowana analiza długich dokumentów PDF (lokalny RAG), świetna polszczyzna, wysoka szybkość odpowiedzi.",
            tip="W LM Studio włącz pełny GPU Offload, aby wszystkie warstwy modelu działały w pamięci karty graficznej.",
        )

    if vram_gb >= 7.5:
        return Recommendation(
            tier="gpu_mid",
            title="Komputer z dedykowanym GPU (8 GB VRAM)",
            models=(
                "Bielik-11B-v2.3-Instruct (GGUF Q4_K_M)",
                "Qwen2.5-7B-Instruct (GGUF Q5_K_M)",
            ),
            quantization="Q4_K_M",
            use_cases="Płynna praca po polsku, streszczanie skryptów i lokalny RAG na notatkach studenckich oraz dokumentach NGO.",
            tip="Dla modelu 11B ustaw kontekst na 4096–8192 tokenów, aby model zmieścił się w pamięci VRAM bez spowolnień.",
        )

    if ram_gb >= 14.0:
        return Recommendation(
            tier="standard",
            title="Standardowy laptop (16 GB RAM, bez dedykowanego GPU)",
            models=(
                "Bielik-4.5B-v3.0-Instruct (GGUF Q4_K_M)",
                "Qwen2.5-7B-Instruct (GGUF Q4_K_M)",
            ),
            quantization="Q4_K_M",
            use_cases="Naturalna polszczyzna, tworzenie fiszek, streszczenia wykładów i redagowanie pism całkowicie offline.",
            tip="Przed uruchomieniem modelu zamknij zbędne karty w przeglądarce, aby zostawić ok. 8–10 GB wolnego RAM-u.",
        )

    return Recommendation(
        tier="minimal",
        title="Lekki laptop (8 GB RAM, praca na CPU)",
        models=(
            "Qwen2.5-3B-Instruct (GGUF Q4_K_M)",
            "Llama-3.2-3B-Instruct (GGUF Q4_K_M)",
        ),
        quantization="Q4_K_M",
        use_cases="Szybkie streszczenia krótszych tekstów, poprawa stylu, proste pytania do notatek offline.",
        tip="Wybieraj wyłącznie modele 3B w kwantyzacji Q4_K_M (zajmują ok. 2 GB pamięci i działają płynnie nawet na starszym laptopie).",
    )


def format_report(ram_gb: float, vram_gb: float, cpu_cores: int, gpu_name: str | None) -> str:
    rec = recommend_model(ram_gb, vram_gb)
    gpu_desc = f"{gpu_name} ({vram_gb} GB VRAM)" if gpu_name else (f"Symulowane GPU ({vram_gb} GB VRAM)" if vram_gb > 0 else "Brak wykrytego GPU NVIDIA (tryb CPU)")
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
    args = parser.parse_args(argv)

    ram_gb = args.ram if args.ram is not None else detect_ram_gb()
    if args.vram is not None:
        gpu_name, vram_gb = None, args.vram
    else:
        gpu_name, vram_gb = detect_nvidia_vram_gb()

    cpu_cores = os.cpu_count() or 1
    print(format_report(ram_gb, vram_gb, cpu_cores, gpu_name))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
