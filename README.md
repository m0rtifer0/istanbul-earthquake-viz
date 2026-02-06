# Istanbul Earthquake Scenario Visualization Dashboard

An interactive web-based map dashboard visualizing earthquake risk data for Istanbul, built with Python and Folium. Features a **Modern Brutalist** design aesthetic with high-contrast UI elements.

![Dashboard Preview](https://img.shields.io/badge/status-complete-brightgreen) ![Python](https://img.shields.io/badge/python-3.8+-blue) ![License](https://img.shields.io/badge/license-MIT-green)

## Features

- **Interactive Map**: Dark-themed Leaflet map centered on Istanbul with 39 district markers
- **Multi-Metric Visualization**: Switch between Risk Score, Casualties, Building Damage, and Infrastructure views
- **Brutalist UI Design**: 
  - High contrast black/white/red color palette
  - Thick borders with hard offset shadows
  - Uppercase typography with Space Grotesk font
  - Zero border-radius (sharp corners only)
- **Statistics Dashboard**: Real-time aggregate numbers for fatalities, injuries, and damage
- **Dynamic Layer Switching**: Circle marker colors update instantly based on selected metric
- **Responsive Popups**: Detailed district-level statistics in brutalist-styled popups

## Data Source

The dataset (`deprem-senaryosu-analiz-sonuclar.csv`) contains earthquake scenario analysis results for Istanbul, including:

| Column | Description |
|--------|-------------|
| `ilce_adi` | District name |
| `mahalle_adi` | Neighborhood name |
| `cok_agir_hasarli_bina_sayisi` | Collapsed buildings |
| `agir_hasarli_bina_sayisi` | Severely damaged buildings |
| `can_kaybi_sayisi` | Estimated fatalities |
| `agir_yarali_sayisi` | Severe injuries |
| `gecici_barinma` | Temporary shelter needs |
| `dogalgaz_boru_hasari` | Gas pipeline damage |
| `icme_suyu_boru_hasari` | Water pipeline damage |

## Installation

1. Clone the repository:
```bash
git clone https://github.com/YOUR_USERNAME/istanbul-earthquake-visualization.git
cd istanbul-earthquake-visualization
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Generate the dashboard:
```bash
python generate_dashboard.py
```

4. Open the generated HTML file in your browser:
```
istanbul_earthquake_dashboard.html
```

## Requirements

- Python 3.8+
- pandas
- folium

## Project Structure

```
istanbul-earthquake-visualization/
├── README.md
├── requirements.txt
├── .gitignore
├── LICENSE
├── generate_dashboard.py          # Main script
├── deprem-senaryosu-analiz-sonuclar.csv  # Source data
└── istanbul_earthquake_dashboard.html    # Generated output
```

## Usage

### Layer Switching
Click the buttons in the bottom-left corner to switch between:
- **Risk Score**: Weighted combination of casualties and damage
- **Casualties**: Fatality-focused visualization
- **Building Damage**: Structural damage intensity
- **Infrastructure**: Pipeline and utility damage

### Statistics Panel
The top-right panel shows:
- Total estimated fatalities
- Total injured count
- Buildings damaged/collapsed
- Temporary shelter needs
- Infrastructure damage points

## Design Philosophy

This dashboard follows **Modern Brutalism** design principles:
- Raw, honest aesthetic with visible grid structure
- Industrial feel with thick borders and hard shadows
- High contrast for maximum readability
- Typography as a design element (large, uppercase, impactful)
- No decorative elements or rounded corners

## Screenshots

After generating the dashboard, open `istanbul_earthquake_dashboard.html` in your browser to see the visualization.

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Acknowledgments

- Data source: Istanbul Metropolitan Municipality earthquake scenario analysis
- Map tiles: CartoDB Dark Matter
- Font: Space Grotesk by Florian Karsten
