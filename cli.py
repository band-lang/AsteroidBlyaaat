"""
Command-line interface and I/O handling.
"""
import argparse
from typing import Optional
from models import (
    MeteoriteInput,
    SurfaceType,
    CHELYABINSK_ENERGY_KT,
    TUNGUSKA_ENERGY_KT,
    CHICXULUB_ENERGY_KT
)
from calculator import calculate_impact
from visualizer import visualize_impact

def prompt_float(message: str, allow_blank: bool = False, default: Optional[float] = None) -> float:
    while True:
        val_str = input(message).strip()
        if not val_str and allow_blank and default is not None:
            return default
        try:
            val = float(val_str)
            if val < 0:
                print("Please enter a positive number.")
                continue
            return val
        except ValueError:
            print("Invalid input. Please enter a number.")

def prompt_surface() -> SurfaceType:
    while True:
        val = input("Surface type (water/land/rock): ").strip().lower()
        try:
            return SurfaceType(val)
        except ValueError:
            print("Invalid surface. Please enter 'water', 'land', or 'rock'.")

def prompt_density() -> float:
    while True:
        val = input("Density (stone/iron/ice or custom number, e.g., 3000): ").strip().lower()
        if val == "stone": return 3000.0
        if val == "iron": return 7800.0
        if val == "ice": return 900.0
        try:
            d = float(val)
            if d <= 0:
                print("Density must be positive.")
                continue
            return d
        except ValueError:
            print("Invalid density. Enter 'stone', 'iron', 'ice' or a number.")

def get_inputs_from_user() -> MeteoriteInput:
    print("--- AsteroidBlyaaat Impact Simulator ---")
    diameter = prompt_float("Meteorite diameter (meters): ")
    speed = prompt_float("Speed (km/s): ")
    density = prompt_density()
    angle = prompt_float("Entry angle (degrees, 90 = vertical): ")
    surface = prompt_surface()

    ocean_depth = 4000.0
    if surface == SurfaceType.WATER:
        ocean_depth = prompt_float("Ocean depth at impact point (meters) [default 4000]: ", allow_blank=True, default=4000.0)

    distance = prompt_float("Distance from impact point to observer (meters): ")

    return MeteoriteInput(
        diameter=diameter,
        speed=speed,
        density=density,
        angle=angle,
        surface=surface,
        distance=distance,
        ocean_depth=ocean_depth
    )

def format_energy(kt: float) -> str:
    if kt >= 1e9:
        return f"{kt / 1e9:.2f} Teratons"
    elif kt >= 1e3:
        return f"{kt / 1e3:.2f} Megatons"
    else:
        return f"{kt:.2f} Kilotons"

def display_results(inputs: MeteoriteInput, res) -> None:
    print("\n--- Impact Results ---")
    if res.skipped_atmosphere:
        print("The meteorite skipped off the atmosphere and flew away. No impact occurred.")
        return

    if res.disintegrated_in_atmosphere:
        print("The meteorite completely disintegrated in the atmosphere. No impact occurred.")
        return

    print(f"Impact Velocity: {res.impact_speed_mps / 1000.0:.2f} km/s")
    print(f"Impact Mass: {res.impact_mass:.2e} kg")
    print(f"Energy: {format_energy(res.energy_kilotons)}")

    if res.crater_diameter is not None and res.crater_depth is not None:
        print(f"Crater Diameter: {res.crater_diameter:.2f} meters")
        print(f"Crater Depth: {res.crater_depth:.2f} meters")

    print("\nDestruction Radii:")
    print(f"- Complete destruction: {res.radius_destroy:.2f} meters")
    print(f"- Broken windows: {res.radius_windows:.2f} meters")
    print(f"- Thermal burn: {res.radius_burn:.2f} meters")

    if res.tsunami_height is not None:
        print("\nTsunami Effects:")
        print(f"- Tsunami Height: {res.tsunami_height:.2f} meters")
        print(f"- Tsunami Arrival Time: {res.tsunami_arrival_time:.2f} seconds")

    print(f"\nShockwave Arrival Time: {res.shockwave_arrival_time:.2f} seconds")

    print("\n--- Historical Comparisons ---")
    chelyabinsk_ratio = res.energy_kilotons / CHELYABINSK_ENERGY_KT
    tunguska_ratio = res.energy_kilotons / TUNGUSKA_ENERGY_KT
    chicxulub_ratio = res.energy_kilotons / CHICXULUB_ENERGY_KT

    def ratio_text(r: float) -> str:
        if r > 1: return f"{r:.2e} times stronger"
        if r < 1: return f"{1/r:.2e} times weaker"
        return "exactly the same as"

    print(f"Your meteorite is {ratio_text(chelyabinsk_ratio)} Chelyabinsk.")
    print(f"Your meteorite is {ratio_text(tunguska_ratio)} Tunguska.")
    print(f"Your meteorite is {ratio_text(chicxulub_ratio)} Chicxulub.")

    print(f"\nObserver Verdict: {res.verdict}")
    print("----------------------\n")


def run_cli():
    parser = argparse.ArgumentParser(description="AsteroidBlyaaat Impact Simulator")
    parser.add_argument("--diameter", type=float, help="Meteorite diameter in meters")
    parser.add_argument("--speed", type=float, help="Speed in km/s")
    parser.add_argument("--density", type=str, help="Density (stone, iron, ice, or number)")
    parser.add_argument("--angle", type=float, help="Entry angle in degrees")
    parser.add_argument("--surface", type=str, choices=["water", "land", "rock"], help="Surface type")
    parser.add_argument("--distance", type=float, help="Distance to observer in meters")
    parser.add_argument("--ocean_depth", type=float, default=4000.0, help="Ocean depth in meters")
    parser.add_argument("--save-image", action="store_true", help="Save plot to impact_zones.png")

    args = parser.parse_args()

    # Interactive prompt if any required args missing
    missing_any = any(v is None for v in [args.diameter, args.speed, args.density, args.angle, args.surface, args.distance])

    if not missing_any:
        density_val = 3000.0
        if args.density.lower() == "stone": density_val = 3000.0
        elif args.density.lower() == "iron": density_val = 7800.0
        elif args.density.lower() == "ice": density_val = 900.0
        else: density_val = float(args.density)

        inputs = MeteoriteInput(
            diameter=args.diameter,
            speed=args.speed,
            density=density_val,
            angle=args.angle,
            surface=SurfaceType(args.surface.lower()),
            distance=args.distance,
            ocean_depth=args.ocean_depth
        )
    else:
        print("--- AsteroidBlyaaat Impact Simulator ---")
        diameter = args.diameter if args.diameter is not None else prompt_float("Meteorite diameter (meters): ")
        speed = args.speed if args.speed is not None else prompt_float("Speed (km/s): ")

        if args.density is not None:
            if args.density.lower() == "stone": density_val = 3000.0
            elif args.density.lower() == "iron": density_val = 7800.0
            elif args.density.lower() == "ice": density_val = 900.0
            else: density_val = float(args.density)
        else:
            density_val = prompt_density()

        angle = args.angle if args.angle is not None else prompt_float("Entry angle (degrees, 90 = vertical): ")

        if args.surface is not None:
            surface_val = SurfaceType(args.surface.lower())
        else:
            surface_val = prompt_surface()

        ocean_depth = 4000.0
        if surface_val == SurfaceType.WATER:
            ocean_depth = args.ocean_depth if args.ocean_depth is not None else prompt_float("Ocean depth at impact point (meters) [default 4000]: ", allow_blank=True, default=4000.0)

        distance = args.distance if args.distance is not None else prompt_float("Distance from impact point to observer (meters): ")

        inputs = MeteoriteInput(
            diameter=diameter,
            speed=speed,
            density=density_val,
            angle=angle,
            surface=surface_val,
            distance=distance,
            ocean_depth=ocean_depth
        )

    results = calculate_impact(inputs)
    display_results(inputs, results)

    visualize_impact(inputs, results, save_image=args.save_image)
