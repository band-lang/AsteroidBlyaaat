"""
Pure calculation functions for meteorite impact physics.
"""
import math
from models import (
    MeteoriteInput,
    ImpactResults,
    SurfaceType,
    GRAVITY,
    ATMOSPHERIC_DENSITY,
    SCALE_HEIGHT_ATMOSPHERE,
    SPEED_OF_SOUND_WATER,
    SPEED_OF_SOUND_AIR,
    JOULES_PER_KILOTON
)


def calculate_impact(inputs: MeteoriteInput) -> ImpactResults:
    """
    Calculates the impact physics and damage of a meteorite based on input parameters.

    Args:
        inputs: Data class containing meteorite parameters.

    Returns:
        ImpactResults containing the calculated parameters and verdict.
    """
    res = ImpactResults()

    # 1. Check entry angle (Skip condition)
    if inputs.angle < 20.0:
        res.skipped_atmosphere = True
        return res

    angle_rad = math.radians(inputs.angle)
    speed_mps_entry = inputs.speed * 1000.0  # km/s to m/s

    # Initial Mass: M = (4/3) * pi * (D/2)^3 * rho
    radius = inputs.diameter / 2.0
    volume = (4.0 / 3.0) * math.pi * (radius ** 3)
    entry_mass = volume * inputs.density
    res.entry_mass = entry_mass

    # 2. Atmospheric Entry (Ablation and Deceleration)
    # v_impact = v_entry * exp(- (rho_atm * H) / (rho * D * sin theta))
    exponent = - (ATMOSPHERIC_DENSITY * SCALE_HEIGHT_ATMOSPHERE) / (inputs.density * inputs.diameter * math.sin(angle_rad))
    impact_speed = speed_mps_entry * math.exp(exponent)

    # M_impact = M_entry * (v_impact / v_entry)^3
    impact_mass = entry_mass * ((impact_speed / speed_mps_entry) ** 3)

    if impact_mass <= 0:
        res.disintegrated_in_atmosphere = True
        return res

    res.impact_mass = impact_mass
    res.impact_speed_mps = impact_speed

    # 3. Impact Energy
    energy_joules = 0.5 * impact_mass * (impact_speed ** 2)
    energy_kilotons = energy_joules / JOULES_PER_KILOTON

    res.energy_joules = energy_joules
    res.energy_kilotons = energy_kilotons

    # 4. Crater Dimensions (Land and Rock only)
    if inputs.surface in (SurfaceType.LAND, SurfaceType.ROCK):
        rho_target = 2500.0 if inputs.surface == SurfaceType.LAND else 3000.0
        # Melosh scaling law:
        # D_crater = 1.161 * (rho_meteor / rho_target)^(1/3) * (D^0.78) * (v_impact^0.44) * (g^-0.22) * (sin theta)^(1/3)
        d_crater = (
            1.161 *
            ((inputs.density / rho_target) ** (1.0/3.0)) *
            (inputs.diameter ** 0.78) *
            (impact_speed ** 0.44) *
            (GRAVITY ** -0.22) *
            (math.sin(angle_rad) ** (1.0/3.0))
        )
        res.crater_diameter = d_crater
        res.crater_depth = d_crater / 6.0

    # 5. Destruction Radii
    # Use a hybrid approach for the complete destruction radius:
    # - If diameter < 100 meters: R_destroy (km) = 0.2 * E(kt)^(1/2). Multiply by 1000 for meters.
    # - If diameter >= 100 meters: R_destroy (m) = 0.5 * E(J)^(1/3).
    if inputs.diameter < 100.0:
        res.radius_destroy = (0.2 * (energy_kilotons ** 0.5)) * 1000.0
    else:
        res.radius_destroy = 0.5 * (energy_joules ** (1.0/3.0))

    res.radius_windows = 2.0 * res.radius_destroy
    
    if inputs.diameter < 100.0:
        res.radius_burn = (0.3 * (energy_kilotons ** 0.5)) * 1000.0
    else:
        res.radius_burn = (0.8 * (energy_joules ** 0.5)) / (1.0 + 0.01 * (energy_joules ** 0.25))

    # 6. Tsunami (Water only)
    if inputs.surface == SurfaceType.WATER:
        # Ward & Asphaug (2000):
        # H_tsunami = 2.5 * D * (v_impact / c)^2 * (rho_meteor / 1000)^(1/3) * (1 / distance)
        ocean_depth = inputs.ocean_depth if inputs.ocean_depth is not None else 4000.0

        # Only compute tsunami height if distance > 0
        if inputs.distance > 0:
            h_tsunami = (
                2.5 * inputs.diameter *
                ((impact_speed / SPEED_OF_SOUND_WATER) ** 2) *
                ((inputs.density / 1000.0) ** (1.0/3.0)) *
                (1.0 / inputs.distance)
            )
            res.tsunami_height = h_tsunami
            res.tsunami_arrival_time = inputs.distance / math.sqrt(GRAVITY * ocean_depth)
        else:
            res.tsunami_height = float('inf')
            res.tsunami_arrival_time = 0.0

    # 7. Times
    res.shockwave_arrival_time = inputs.distance / SPEED_OF_SOUND_AIR

    # 8. Verdict
    if inputs.distance <= res.radius_destroy:
        res.verdict = "Hopeless"
    elif inputs.distance <= res.radius_windows:
        res.verdict = "Shelter needed"
    else:
        res.verdict = "Safe"

    return res
