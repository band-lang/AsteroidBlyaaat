# AsteroidBlyaaat

AsteroidBlyaaat is a Python-based physical simulator that models the consequences of a meteorite impact on Earth.
By taking inputs such as meteorite diameter, speed, density, entry angle, and surface type, it calculates impact energy, crater dimensions, destruction radii, and even tsunami heights for water impacts.

## Features
- **Realistic Physics**: Computes atmospheric ablation, impact energy, and crater dimensions using established scaling laws (e.g., Melosh 1989, Ward & Asphaug 2000).
- **Destruction Zones**: Calculates complete destruction, broken windows, and thermal burn radii.
- **Historical Comparison**: Compares your meteorite's energy to the Chelyabinsk, Tunguska, and Chicxulub events.
- **Visualization**: Generates an interactive Matplotlib plot displaying the impact zones and observer survival verdict.
- **Clean Architecture**: Separation of concerns between pure calculations, data models, CLI, and visualization.

## Installation

Ensure you have Python 3.10+ installed.

```bash
git clone https://github.com/yourusername/AsteroidBlyaaat.git
cd AsteroidBlyaaat
pip install -r requirements.txt
```

## Usage

You can run the interactive simulator by executing:
```bash
python meteor.py
```
This will prompt you for the required meteorite parameters.

Alternatively, you can provide parameters via command-line arguments:
```bash
python meteor.py --diameter 60 --speed 27 --density stone --angle 45 --surface land --distance 100000 --save-image
```

### Command-line Arguments:
- `--diameter`: Meteorite diameter in meters.
- `--speed`: Entry speed in km/s.
- `--density`: Density in kg/m³ or string ("stone", "iron", "ice").
- `--angle`: Entry angle in degrees (90 = vertical).
- `--surface`: Impact surface ("water", "land", "rock").
- `--distance`: Distance from the impact point to the observer in meters.
- `--ocean_depth`: (Optional) Ocean depth in meters (default is 4000).
- `--save-image`: (Optional) Saves the generated matplotlib plot as `impact_zones.png`.

## Testing

The project uses `pytest` for unit testing the physics calculations.
```bash
pytest tests/
```
