"""
CarbonShiftAI — Smart Workload Scheduler
Calculates emissions, generates scheduling recommendations,
performs carbon budget analysis, deadline-aware and GPU-aware
scheduling, and carbon cost calculations.
"""

from __future__ import annotations

from datetime import datetime, timezone
from backend.gpu_profiles import calculate_gpu_energy


# ---------------------------------------------------------------------------
# Carbon Pricing (INR per metric ton CO₂)
# ---------------------------------------------------------------------------
DEFAULT_CARBON_PRICE = 4150.0  # INR/ton — approximate Indian carbon market rate


# ---------------------------------------------------------------------------
# Core Emission Calculation
# ---------------------------------------------------------------------------

def calculate_emissions(energy_kwh: float, intensity: float) -> float:
    """Convert energy (kWh) x intensity (gCO₂/kWh) → kg CO₂."""
    return round((energy_kwh * intensity) / 1000, 4)


def calculate_carbon_cost(
    emission_kg: float,
    price_per_ton: float = DEFAULT_CARBON_PRICE,
) -> dict:
    """Calculate monetary cost of carbon emissions.

    Returns cost in INR with breakdown.
    """
    emission_tons = emission_kg / 1000
    cost = round(emission_tons * price_per_ton, 2)
    return {
        "emission_kg": round(emission_kg, 4),
        "emission_tons": round(emission_tons, 6),
        "price_per_ton_inr": price_per_ton,
        "cost_inr": cost,
    }


def calculate_carbon_savings(
    current_emission_kg: float,
    best_emission_kg: float,
    price_per_ton: float = DEFAULT_CARBON_PRICE,
) -> dict:
    """Calculate both CO₂ and monetary savings."""
    savings_kg = round(current_emission_kg - best_emission_kg, 4)
    savings_pct = round(
        (savings_kg / current_emission_kg * 100) if current_emission_kg > 0 else 0, 2
    )
    savings_tons = savings_kg / 1000
    savings_inr = round(savings_tons * price_per_ton, 2)

    return {
        "savings_kg": savings_kg,
        "savings_percent": savings_pct,
        "savings_inr": savings_inr,
        "current_cost_inr": round((current_emission_kg / 1000) * price_per_ton, 2),
        "best_cost_inr": round((best_emission_kg / 1000) * price_per_ton, 2),
    }


# ---------------------------------------------------------------------------
# Basic Schedule Recommendation
# ---------------------------------------------------------------------------

def schedule_workload(
    energy_kwh: float,
    current_intensity: float,
    predictions: list[dict],
    best_window: dict | None,
) -> dict:
    """Generate a scheduling recommendation with cost analysis."""
    run_now_emission = calculate_emissions(energy_kwh, current_intensity)

    if best_window:
        best_intensity = best_window["best_intensity"]
        best_time = best_window["best_time"]
        best_emission = calculate_emissions(energy_kwh, best_intensity)

        savings = calculate_carbon_savings(run_now_emission, best_emission)

        try:
            bt = datetime.fromisoformat(best_time.replace("Z", "+00:00"))
            time_label = bt.strftime("%H:%M UTC on %b %d")
        except Exception:
            time_label = best_time

        if savings["savings_percent"] > 5:
            recommendation = (
                f"Delay workload to {time_label} for "
                f"{savings['savings_percent']}% CO2 reduction "
                f"({savings['savings_kg']} kg / \u20b9{savings['savings_inr']} saved)"
            )
        elif savings["savings_percent"] > 0:
            recommendation = (
                f"Marginal benefit ({savings['savings_percent']}%) delaying to "
                f"{time_label}. Running now is acceptable."
            )
        else:
            recommendation = "Now is already the best time to run your workload!"
    else:
        best_intensity = current_intensity
        best_time = datetime.now(timezone.utc).isoformat()
        best_emission = run_now_emission
        savings = calculate_carbon_savings(run_now_emission, run_now_emission)
        recommendation = "No forecast available - running now."

    cost = calculate_carbon_cost(run_now_emission)

    return {
        "current_emission": round(run_now_emission, 2),
        "best_time": best_time,
        "best_intensity": round(best_intensity, 1),
        "best_emission": round(best_emission, 2),
        "savings_kg": savings["savings_kg"],
        "savings_percent": savings["savings_percent"],
        "savings_inr": savings["savings_inr"],
        "carbon_cost_inr": cost["cost_inr"],
        "recommendation": recommendation,
    }


# ---------------------------------------------------------------------------
# Deadline-Aware Scheduling
# ---------------------------------------------------------------------------

def schedule_with_deadline(
    energy_kwh: float,
    current_intensity: float,
    predictions: list[dict],
    deadline: str,
) -> dict:
    """Find the best time slot before a deadline.

    Returns recommendation with constrained best window.
    """
    try:
        dl = datetime.fromisoformat(deadline.replace("Z", "+00:00"))
        # Ensure deadline is timezone-aware
        if dl.tzinfo is None:
            dl = dl.replace(tzinfo=timezone.utc)
    except Exception:
        dl = None

    # Filter predictions to those before deadline
    if dl:
        eligible = [
            p for p in predictions
            if datetime.fromisoformat(
                p["datetime"].replace("Z", "+00:00")
            ) <= dl
        ]
    else:
        eligible = predictions

    if eligible:
        best = min(eligible, key=lambda p: p["predicted_intensity"])
        best_window = {
            "best_time": best["datetime"],
            "best_intensity": best["predicted_intensity"],
        }
    else:
        best_window = None

    result = schedule_workload(energy_kwh, current_intensity, eligible, best_window)
    result["deadline"] = deadline
    result["eligible_slots"] = len(eligible)

    return result


# ---------------------------------------------------------------------------
# GPU-Aware Scheduling
# ---------------------------------------------------------------------------

def gpu_schedule(
    gpu_type: str,
    duration_hours: float,
    current_intensity: float,
    predictions: list[dict],
    deadline: str | None = None,
    gpu_count: int = 1,
    utilization: float | None = None,
) -> dict:
    """GPU-aware workload scheduling with emission and cost analysis."""
    gpu_energy = calculate_gpu_energy(gpu_type, duration_hours, utilization, gpu_count)
    if "error" in gpu_energy:
        return gpu_energy

    energy_kwh = gpu_energy["energy_kwh"]

    if deadline:
        schedule = schedule_with_deadline(
            energy_kwh, current_intensity, predictions, deadline
        )
    else:
        best_window = None
        if predictions:
            best = min(predictions, key=lambda p: p["predicted_intensity"])
            best_window = {
                "best_time": best["datetime"],
                "best_intensity": best["predicted_intensity"],
            }
        schedule = schedule_workload(energy_kwh, current_intensity, predictions, best_window)

    return {
        "gpu": gpu_energy,
        "schedule": schedule,
    }


# ---------------------------------------------------------------------------
# Carbon Budget Analysis
# ---------------------------------------------------------------------------

def carbon_budget_analysis(
    budget_kg: float,
    energy_kwh: float,
    predictions: list[dict],
    current_intensity: float,
) -> dict:
    """Calculate how many workload runs fit within a carbon budget."""
    emission_now = calculate_emissions(energy_kwh, current_intensity)
    runs_at_current = int(budget_kg / emission_now) if emission_now > 0 else 0

    eligible_slots = []
    total_possible_runs = 0
    remaining_budget = budget_kg

    sorted_preds = sorted(predictions, key=lambda p: p["predicted_intensity"])
    for pred in sorted_preds:
        emission = calculate_emissions(energy_kwh, pred["predicted_intensity"])
        if emission <= remaining_budget and emission > 0:
            eligible_slots.append({
                "time": pred["datetime"],
                "intensity": pred["predicted_intensity"],
                "emission_kg": emission,
            })
            remaining_budget -= emission
            total_possible_runs += 1

    best_intensity = sorted_preds[0]["predicted_intensity"] if sorted_preds else current_intensity
    best_emission = calculate_emissions(energy_kwh, best_intensity)
    runs_at_best = int(budget_kg / best_emission) if best_emission > 0 else 0

    # Cost analysis
    cost_now = calculate_carbon_cost(emission_now * runs_at_current)
    cost_optimized = calculate_carbon_cost(
        sum(s["emission_kg"] for s in eligible_slots)
    )

    return {
        "budget_kg": budget_kg,
        "energy_per_run_kwh": energy_kwh,
        "emission_if_run_now_kg": emission_now,
        "runs_if_run_now": runs_at_current,
        "best_slot_intensity": round(best_intensity, 1),
        "emission_at_best_kg": best_emission,
        "runs_at_best_slot": runs_at_best,
        "optimized_total_runs": total_possible_runs,
        "eligible_slots": eligible_slots[:24],
        "remaining_budget_kg": round(remaining_budget, 2),
        "cost_if_run_now_inr": cost_now["cost_inr"],
        "cost_optimized_inr": cost_optimized["cost_inr"],
    }