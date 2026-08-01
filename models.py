"""
Data models and constants for the AsteroidBlyaaat project.
"""
from dataclasses import dataclass
from enum import Enum
from typing import Optional

# Physics Constants
GRAVITY = 9.8  # m/s^2
ATMOSPHERIC_DENSITY = 1.2  # kg/m^3
SCALE_HEIGHT_ATMOSPHERE = 8000.0  # m
SPEED_OF_SOUND_WATER = 1500.0  # m/s
SPEED_OF_SOUND_AIR = 340.0  # m/s

# Conversions
JOULES_PER_KILOTON = 4.184e12

# Historical Data (in Kilotons TNT equivalent for easier calculations internally, we convert them to Teratons/Megatons in display)
CHELYABINSK_ENERGY_KT = 500.0
TUNGUSKA_ENERGY_KT = 15_000.0  # 15 Megatons
CHICXULUB_ENERGY_KT = 100_000_000_000.0  # 100 Teratons (100 million Megatons)


class SurfaceType(Enum):
    """Types of surfaces the meteorite can impact."""
    WATER = "water"
    LAND = "land"
    ROCK = "rock"


@dataclass
class MeteoriteInput:
    """User input for meteorite parameters."""
    diameter: float  # meters
    speed: float  # km/s
    density: float  # kg/m^3
    angle: float  # degrees
    surface: SurfaceType
    distance: float  # meters
    ocean_depth: Optional[float] = 4000.0  # meters, relevant only for WATER


@dataclass
class ImpactResults:
    """Calculated results of the meteorite impact."""
    skipped_atmosphere: bool = False
    disintegrated_in_atmosphere: bool = False

    # Energy calculations
    entry_mass: float = 0.0
    impact_mass: float = 0.0
    impact_speed_mps: float = 0.0
    energy_joules: float = 0.0
    energy_kilotons: float = 0.0

    # Crater dimensions (None for water impacts)
    crater_diameter: Optional[float] = None
    crater_depth: Optional[float] = None

    # Destruction radii
    radius_destroy: float = 0.0
    radius_windows: float = 0.0
    radius_burn: float = 0.0

    # Times
    shockwave_arrival_time: float = 0.0

    # Tsunami dimensions (None for land/rock impacts)
    tsunami_height: Optional[float] = None
    tsunami_arrival_time: Optional[float] = None

    # Verdict
    verdict: str = ""
