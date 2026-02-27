"""
CarbonShiftAI — GPU Power Profiles
Defines power consumption, thermal design power (TDP), and efficiency
data for common data-center and consumer GPUs. Supports energy calculation
and GPU-aware workload optimization.
"""

from __future__ import annotations


# ---------------------------------------------------------------------------
# GPU Profile Database
# ---------------------------------------------------------------------------

GPU_PROFILES: dict[str, dict] = {
    # --- NVIDIA Data Center ---
    "NVIDIA A100": {
        "name": "NVIDIA A100",
        "tdp_watts": 400,
        "typical_utilization": 0.80,
        "memory_gb": 80,
        "category": "Data Center",
        "architecture": "Ampere",
        "fp16_tflops": 312,
        "description": "High-end data center GPU for AI training",
    },
    "NVIDIA H100": {
        "name": "NVIDIA H100",
        "tdp_watts": 700,
        "typical_utilization": 0.85,
        "memory_gb": 80,
        "category": "Data Center",
        "architecture": "Hopper",
        "fp16_tflops": 990,
        "description": "Flagship AI training and inference GPU",
    },
    "NVIDIA V100": {
        "name": "NVIDIA V100",
        "tdp_watts": 300,
        "typical_utilization": 0.75,
        "memory_gb": 32,
        "category": "Data Center",
        "architecture": "Volta",
        "fp16_tflops": 125,
        "description": "Widely deployed data center GPU",
    },
    "NVIDIA RTX 4090": {
        "name": "NVIDIA RTX 4090",
        "tdp_watts": 450,
        "typical_utilization": 0.70,
        "memory_gb": 24,
        "category": "Consumer",
        "architecture": "Ada Lovelace",
        "fp16_tflops": 165,
        "description": "Top consumer GPU, used for inference and fine-tuning",
    },
    "NVIDIA L40S": {
        "name": "NVIDIA L40S",
        "tdp_watts": 350,
        "typical_utilization": 0.80,
        "memory_gb": 48,
        "category": "Data Center",
        "architecture": "Ada Lovelace",
        "fp16_tflops": 362,
        "description": "Versatile data center GPU for inference",
    },
    # --- AMD Data Center ---
    "AMD MI300X": {
        "name": "AMD MI300X",
        "tdp_watts": 750,
        "typical_utilization": 0.85,
        "memory_gb": 192,
        "category": "Data Center",
        "architecture": "CDNA 3",
        "fp16_tflops": 654,
        "description": "AMD flagship AI accelerator with 192GB HBM3",
    },
    "AMD MI250": {
        "name": "AMD MI250",
        "tdp_watts": 500,
        "typical_utilization": 0.80,
        "memory_gb": 128,
        "category": "Data Center",
        "architecture": "CDNA 2",
        "fp16_tflops": 383,
        "description": "AMD data center GPU for HPC and AI",
    },
    "AMD RX 7900 XTX": {
        "name": "AMD RX 7900 XTX",
        "tdp_watts": 355,
        "typical_utilization": 0.65,
        "memory_gb": 24,
        "category": "Consumer",
        "architecture": "RDNA 3",
        "fp16_tflops": 123,
        "description": "AMD flagship consumer GPU",
    },
}


# ---------------------------------------------------------------------------
# Calculation Functions
# ---------------------------------------------------------------------------

def get_gpu_profile(gpu_type: str) -> dict | None:
    """Return the profile dict for a GPU type, or None if not found."""
    return GPU_PROFILES.get(gpu_type)


def list_gpu_profiles() -> list[dict]:
    """Return all GPU profiles sorted by TDP."""
    profiles = list(GPU_PROFILES.values())
    profiles.sort(key=lambda p: p["tdp_watts"])
    return profiles


def calculate_gpu_energy(
    gpu_type: str,
    duration_hours: float,
    utilization: float | None = None,
    gpu_count: int = 1,
) -> dict:
    """Calculate energy consumption for a GPU workload.

    Args:
        gpu_type: GPU model name (must match a key in GPU_PROFILES)
        duration_hours: How long the workload runs
        utilization: GPU utilization 0.0-1.0 (None = use typical)
        gpu_count: Number of GPUs

    Returns:
        Dict with energy_kwh, avg_power_watts, and breakdown.
    """
    profile = GPU_PROFILES.get(gpu_type)
    if not profile:
        return {"error": f"Unknown GPU: {gpu_type}", "energy_kwh": 0}

    util = utilization if utilization is not None else profile["typical_utilization"]
    util = max(0.0, min(1.0, util))

    avg_power_w = profile["tdp_watts"] * util * gpu_count
    energy_kwh = round((avg_power_w * duration_hours) / 1000, 4)

    return {
        "gpu_type": gpu_type,
        "gpu_count": gpu_count,
        "duration_hours": duration_hours,
        "utilization": round(util, 2),
        "tdp_watts": profile["tdp_watts"],
        "avg_power_watts": round(avg_power_w, 1),
        "energy_kwh": round(energy_kwh, 2),
        "category": profile["category"],
        "architecture": profile["architecture"],
    }


def compare_gpus(
    gpu_types: list[str],
    duration_hours: float,
    carbon_intensity: float,
    utilization: float | None = None,
) -> list[dict]:
    """Compare energy and emissions across multiple GPU types."""
    results = []
    for gpu in gpu_types:
        energy_info = calculate_gpu_energy(gpu, duration_hours, utilization)
        if "error" in energy_info:
            continue
        emission_kg = round((energy_info["energy_kwh"] * carbon_intensity) / 1000, 4)
        results.append({
            **energy_info,
            "carbon_intensity": carbon_intensity,
            "emission_kg": round(emission_kg, 3),
        })
    results.sort(key=lambda r: r["emission_kg"])
    return results
