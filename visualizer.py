"""
Visualization logic for plotting impact zones.
"""
import matplotlib.pyplot as plt
import numpy as np
from models import ImpactResults, MeteoriteInput


def visualize_impact(inputs: MeteoriteInput, results: ImpactResults, save_image: bool = False) -> None:
    """
    Plots the destruction radii and the observer's location.

    Args:
        inputs: User input parameters.
        results: Impact calculations.
        save_image: Whether to save the plot as 'impact_zones.png'.
    """
    if results.skipped_atmosphere or results.disintegrated_in_atmosphere:
        print("No impact to visualize.")
        return

    fig, ax = plt.subplots(figsize=(8, 8))

    # Radii
    r_destroy = results.radius_destroy
    r_windows = results.radius_windows
    r_burn = results.radius_burn

    # Create circles
    # Note: Burn radius can be smaller or larger than windows depending on energy
    # We will plot from largest to smallest to ensure visibility, but let's just plot them with alpha

    # Sort the radii to draw the largest one first
    zones = [
        (r_burn, 'yellow', 'Burn Radius'),
        (r_windows, 'orange', 'Broken Windows Radius'),
        (r_destroy, 'red', 'Complete Destruction Radius')
    ]
    zones.sort(key=lambda x: x[0], reverse=True)

    for r, color, label in zones:
        circle = plt.Circle((0, 0), r, color=color, alpha=0.5, label=label)
        ax.add_patch(circle)

    # Observer location
    # We will just put the observer on the X axis at 'distance'
    observer_dist = inputs.distance
    ax.plot(observer_dist, 0, 'bo', markersize=8, label=f'You are here\nVerdict: {results.verdict}')

    # Set limits
    max_radius = max([z[0] for z in zones] + [observer_dist])
    margin = max_radius * 0.1 if max_radius > 0 else 1000

    ax.set_xlim(-max_radius - margin, max_radius + margin)
    ax.set_ylim(-max_radius - margin, max_radius + margin)

    # Formatting
    ax.set_aspect('equal', 'box')
    ax.set_xlabel("Distance (meters)")
    ax.set_ylabel("Distance (meters)")

    # Title
    kt = results.energy_kilotons
    if kt >= 1e9:
        energy_str = f"{kt / 1e9:.2f} Teratons"
    elif kt >= 1e3:
        energy_str = f"{kt / 1e3:.2f} Megatons"
    else:
        energy_str = f"{kt:.2f} Kilotons"

    title = (
        f"Meteorite Impact Zones\n"
        f"D: {inputs.diameter}m | v: {inputs.speed}km/s | E: {energy_str}"
    )
    ax.set_title(title)

    ax.legend(loc="upper right")
    ax.grid(True, linestyle='--', alpha=0.7)

    if save_image:
        plt.savefig("impact_zones.png", dpi=300, bbox_inches='tight')
        print("Plot saved to 'impact_zones.png'")

    plt.show()
