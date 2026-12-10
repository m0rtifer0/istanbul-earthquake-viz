"""
Istanbul Earthquake Scenario Visualization Dashboard
====================================================
A Folium-based interactive map with Modern Brutalist design aesthetic.
"""

import json
import os
import tempfile
import folium
import pandas as pd

# ============================================================================
# ISTANBUL DISTRICT COORDINATES (Centroids)
# ============================================================================
DISTRICT_COORDS = {
    "ADALAR": [40.8761, 29.1261],
    "ARNAVUTKÖY": [41.1847, 28.7397],
    "ATAŞEHİR": [40.9833, 29.1167],
    "AVCILAR": [40.9797, 28.7214],
    "BAĞCILAR": [41.0386, 28.8567],
    "BAHÇELİEVLER": [41.0019, 28.8597],
    "BAKIRKÖY": [40.9806, 28.8772],
    "BAŞAKŞEHİR": [41.0942, 28.8014],
    "BAYRAMPAŞA": [41.0456, 28.9119],
    "BEŞİKTAŞ": [41.0428, 29.0056],
    "BEYKOZ": [41.1317, 29.1017],
    "BEYLİKDÜZÜ": [41.0022, 28.6411],
    "BEYOĞLU": [41.0372, 28.9778],
    "BÜYÜKÇEKMECE": [41.0206, 28.5858],
    "ÇATALCA": [41.1439, 28.4606],
    "ÇEKMEKÖY": [41.0333, 29.1833],
    "ESENLER": [41.0433, 28.8767],
    "ESENYURT": [41.0333, 28.6833],
    "EYÜP": [41.0833, 28.9333],
    "FATİH": [41.0186, 28.9397],
    "GAZİOSMANPAŞA": [41.0667, 28.9167],
    "GÜNGÖREN": [41.0194, 28.8756],
    "KADIKÖY": [40.9833, 29.0333],
    "KAĞITHANE": [41.0833, 28.9667],
    "KARTAL": [40.9000, 29.1833],
    "KÜÇÜKÇEKMECE": [41.0000, 28.7667],
    "MALTEPE": [40.9333, 29.1333],
    "PENDİK": [40.8764, 29.2339],
    "SANCAKTEPE": [41.0000, 29.2333],
    "SARIYER": [41.1667, 29.0500],
    "SİLİVRİ": [41.0736, 28.2469],
    "SULTANBEYLİ": [40.9667, 29.2667],
    "SULTANGAZİ": [41.1000, 28.8667],
    "ŞİLE": [41.1756, 29.6128],
    "ŞİŞLİ": [41.0600, 28.9867],
    "TUZLA": [40.8167, 29.3000],
    "ÜMRANİYE": [41.0167, 29.1167],
    "ÜSKÜDAR": [41.0256, 29.0153],
    "ZEYTİNBURNU": [41.0000, 28.9000],
}

# ============================================================================
# DATA LOADING AND PROCESSING
# ============================================================================
def load_and_process_data(csv_path):
    """Load CSV (Windows-1254 Turkish encoding) and aggregate by district."""
    df = pd.read_csv(csv_path, sep=';', encoding='windows-1254')
    df['ilce_adi'] = df['ilce_adi'].astype(str).str.strip()
    df['mahalle_adi'] = df['mahalle_adi'].astype(str).str.strip()

    agg_cols = {
        'cok_agir_hasarli_bina_sayisi': 'sum',
        'agir_hasarli_bina_sayisi': 'sum',
        'orta_hasarli_bina_sayisi': 'sum',
        'hafif_hasarli_bina_sayisi': 'sum',
        'can_kaybi_sayisi': 'sum',
        'agir_yarali_sayisi': 'sum',
        'hastanede_tedavi_sayisi': 'sum',
        'hafif_yarali_sayisi': 'sum',
        'dogalgaz_boru_hasari': 'sum',
        'icme_suyu_boru_hasari': 'sum',
        'atik_su_boru_hasari': 'sum',
        'gecici_barinma': 'sum',
        'mahalle_adi': 'count',  # neighborhood count
    }

    district_df = df.groupby('ilce_adi').agg(agg_cols).reset_index()
    district_df.rename(columns={'mahalle_adi': 'mahalle_sayisi'}, inplace=True)

    # Calculate derived metrics
    district_df['total_building_damage'] = (
        district_df['cok_agir_hasarli_bina_sayisi']
        + district_df['agir_hasarli_bina_sayisi']
        + district_df['orta_hasarli_bina_sayisi']
        + district_df['hafif_hasarli_bina_sayisi']
    )

    district_df['total_casualties'] = (
        district_df['can_kaybi_sayisi']
        + district_df['agir_yarali_sayisi']
        + district_df['hastanede_tedavi_sayisi']
        + district_df['hafif_yarali_sayisi']
    )

    district_df['total_infrastructure'] = (
        district_df['dogalgaz_boru_hasari']
        + district_df['icme_suyu_boru_hasari']
        + district_df['atik_su_boru_hasari']
    )

    # Risk score (weighted)
    district_df['risk_score'] = (
        district_df['can_kaybi_sayisi'] * 100
        + district_df['agir_yarali_sayisi'] * 50
        + district_df['cok_agir_hasarli_bina_sayisi'] * 10
        + district_df['agir_hasarli_bina_sayisi'] * 5
    )

    return df, district_df

# ============================================================================
# BRUTALIST CSS STYLES
# ============================================================================
BRUTALIST_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;700&display=swap');

:root {
    --brutal-black: #000000;
    --brutal-white: #FFFFFF;
    --brutal-red: #FF2E2E;
    --brutal-cyan: #00FFFF;
    --brutal-yellow: #FFFF00;
}

* {
    font-family: 'Space Grotesk', system-ui, sans-serif;
}

/* STATISTICS DASHBOARD */
.stats-dashboard {
    position: fixed;
    top: 20px;
    right: 20px;
    z-index: 9999;
    background: var(--brutal-white);
    border: 4px solid var(--brutal-black);
    box-shadow: 8px 8px 0px var(--brutal-black);
    padding: 0;
    max-width: 320px;
    max-height: 90vh;
    overflow-y: auto;
}

.stats-header {
    background: var(--brutal-black);
    color: var(--brutal-white);
    padding: 15px 20px;
    text-transform: uppercase;
    font-weight: 700;
    font-size: 14px;
    letter-spacing: 0.1em;
    border-bottom: 4px solid var(--brutal-red);
}

.stats-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0;
}

.stat-card {
    border: 2px solid var(--brutal-black);
    padding: 15px;
    text-align: center;
    background: var(--brutal-white);
}

.stat-card:hover {
    background: var(--brutal-yellow);
}

.stat-value {
    font-size: 28px;
    font-weight: 700;
    color: var(--brutal-black);
    line-height: 1;
}

.stat-value.danger {
    color: var(--brutal-red);
}

.stat-label {
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--brutal-black);
    margin-top: 8px;
    font-weight: 700;
}

.stat-card-full {
    grid-column: span 2;
    border: 2px solid var(--brutal-black);
    padding: 15px 20px;
    background: var(--brutal-black);
    color: var(--brutal-white);
}

.stat-card-full .stat-value {
    color: var(--brutal-red);
    font-size: 42px;
}

.stat-card-full .stat-label {
    color: var(--brutal-white);
}

/* LAYER CONTROL */
.layer-control-brutalist {
    position: fixed;
    bottom: 50px;
    left: 20px;
    z-index: 9999;
    background: var(--brutal-white);
    border: 4px solid var(--brutal-black);
    box-shadow: 6px 6px 0px var(--brutal-black);
    padding: 0;
}

.layer-header {
    background: var(--brutal-black);
    color: var(--brutal-white);
    padding: 12px 20px;
    text-transform: uppercase;
    font-weight: 700;
    font-size: 12px;
    letter-spacing: 0.1em;
}

.layer-btn {
    display: block;
    width: 100%;
    padding: 12px 20px;
    background: var(--brutal-white);
    border: none;
    border-top: 2px solid var(--brutal-black);
    text-transform: uppercase;
    font-weight: 700;
    font-size: 11px;
    letter-spacing: 0.05em;
    cursor: pointer;
    text-align: left;
    transition: none;
}

.layer-btn:hover {
    background: var(--brutal-yellow);
}

.layer-btn.active {
    background: var(--brutal-black);
    color: var(--brutal-white);
}

/* POPUP STYLES */
.leaflet-popup-content-wrapper {
    border-radius: 0 !important;
    border: 4px solid var(--brutal-black) !important;
    box-shadow: 6px 6px 0px var(--brutal-black) !important;
    padding: 0 !important;
}

.leaflet-popup-tip {
    display: none !important;
}

.brutal-popup {
    font-family: 'Space Grotesk', system-ui, sans-serif;
    min-width: 280px;
}

.popup-header {
    background: var(--brutal-black);
    color: var(--brutal-white);
    padding: 12px 15px;
    text-transform: uppercase;
    font-weight: 700;
    font-size: 14px;
    letter-spacing: 0.05em;
    border-bottom: 3px solid var(--brutal-red);
}

.popup-body {
    padding: 0;
}

.popup-section {
    border-bottom: 2px solid var(--brutal-black);
    padding: 10px 15px;
}

.popup-section:last-child {
    border-bottom: none;
}

.popup-section-title {
    text-transform: uppercase;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.1em;
    color: #666;
    margin-bottom: 8px;
}

.popup-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 4px 0;
    font-size: 12px;
}

.popup-row-label {
    text-transform: uppercase;
    font-weight: 700;
    letter-spacing: 0.05em;
}

.popup-row-value {
    font-weight: 700;
    font-size: 14px;
}

.popup-row-value.critical {
    color: var(--brutal-red);
}

/* TITLE OVERLAY */
.title-overlay {
    position: fixed;
    top: 20px;
    left: 65px;
    z-index: 9999;
    background: var(--brutal-black);
    color: var(--brutal-white);
    padding: 20px 30px;
    border: 4px solid var(--brutal-white);
    box-shadow: 8px 8px 0px var(--brutal-red);
    max-width: 400px;
}

.title-main {
    font-size: 24px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    line-height: 1.2;
    margin-bottom: 10px;
}

.title-sub {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.15em;
    opacity: 0.8;
}

/* LEGEND */
.legend-brutalist {
    position: fixed;
    bottom: 30px;
    right: 20px;
    z-index: 9999;
    background: var(--brutal-white);
    border: 4px solid var(--brutal-black);
    box-shadow: 6px 6px 0px var(--brutal-black);
    padding: 0;
    width: 200px;
}

.legend-header {
    background: var(--brutal-black);
    color: var(--brutal-white);
    padding: 12px 15px;
    text-transform: uppercase;
    font-weight: 700;
    font-size: 11px;
    letter-spacing: 0.1em;
}

.legend-body {
    padding: 15px;
}

.legend-item {
    display: flex;
    align-items: center;
    margin-bottom: 8px;
    font-size: 11px;
    text-transform: uppercase;
    font-weight: 700;
    letter-spacing: 0.05em;
}

.legend-color {
    width: 24px;
    height: 24px;
    border: 2px solid var(--brutal-black);
    margin-right: 10px;
    flex-shrink: 0;
}

/* CIRCLE MARKERS */
.district-marker {
    border: 3px solid var(--brutal-black) !important;
    box-shadow: 3px 3px 0px var(--brutal-black) !important;
}

/* SCROLLBAR */
::-webkit-scrollbar {
    width: 12px;
}

::-webkit-scrollbar-track {
    background: var(--brutal-white);
    border-left: 2px solid var(--brutal-black);
}

::-webkit-scrollbar-thumb {
    background: var(--brutal-black);
}

/* Collapse button */
.collapse-btn {
    position: absolute;
    top: 10px;
    right: 10px;
    background: transparent;
    border: none;
    color: var(--brutal-white);
    cursor: pointer;
    font-size: 18px;
    font-weight: 700;
}
</style>
"""

# ============================================================================
# JAVASCRIPT FOR INTERACTIVITY
# ============================================================================
def create_brutalist_js(district_df):
    """Create JavaScript with embedded district data for dynamic layer switching."""
    max_risk = district_df['risk_score'].max()
    max_casualties = district_df['can_kaybi_sayisi'].max()
    max_buildings = district_df['total_building_damage'].max()
    max_infra = district_df['total_infrastructure'].max()

    districts_data = {}
    for _, row in district_df.iterrows():
        name = row['ilce_adi']
        districts_data[name] = {
            'risk': row['risk_score'] / max_risk if max_risk > 0 else 0,
            'casualties': row['can_kaybi_sayisi'] / max_casualties if max_casualties > 0 else 0,
            'buildings': row['total_building_damage'] / max_buildings if max_buildings > 0 else 0,
            'infrastructure': row['total_infrastructure'] / max_infra if max_infra > 0 else 0,
            'risk_radius': max(15, min(40, 15 + (row['can_kaybi_sayisi'] / 50))),
            'casualties_radius': max(15, min(40, 15 + (row['can_kaybi_sayisi'] / 50))),
            'buildings_radius': max(15, min(40, 15 + (row['total_building_damage'] / 1000))),
            'infrastructure_radius': max(15, min(40, 15 + (row['total_infrastructure'] / 20))),
        }

    districts_json = json.dumps(districts_data)

    return f"""
<script>
// District data for layer switching
var districtData = {districts_json};

// Color scales for each layer
var colorScales = {{
    risk: ['#00FF00', '#90EE90', '#FFD700', '#FF8C00', '#FF2E2E'],
    casualties: ['#FFEEEE', '#FFBBBB', '#FF8888', '#FF4444', '#FF0000'],
    buildings: ['#FFF5CC', '#FFE699', '#FFCC66', '#FF9933', '#FF6600'],
    infrastructure: ['#E6FFFF', '#CCFFFF', '#99FFFF', '#66FFFF', '#00FFFF']
}};

function getColorForRatio(ratio, layerName) {{
    var scale = colorScales[layerName] || colorScales.risk;
    if (ratio > 0.7) return scale[4];
    if (ratio > 0.4) return scale[3];
    if (ratio > 0.2) return scale[2];
    if (ratio > 0.1) return scale[1];
    return scale[0];
}}

var currentLayer = 'risk';
var circleMarkers = [];

function collectCircleMarkers() {{
    if (circleMarkers.length > 0) return circleMarkers;
    var mapElement = document.querySelector('.folium-map');
    if (!mapElement) return circleMarkers;

    var map = window[mapElement.id];
    if (!map) return circleMarkers;

    map.eachLayer(function(layer) {{
        if (layer instanceof L.CircleMarker && !(layer instanceof L.Circle)) {{
            circleMarkers.push(layer);
        }}
    }});
    console.log('Found', circleMarkers.length, 'circle markers');
    return circleMarkers;
}}

function extractDistrictName(popup) {{
    if (!popup) return null;
    var content = popup.getContent();
    if (!content) return null;

    if (typeof content === 'string') {{
        var match = content.match(/popup-header">([^<]+)</);
        return match ? match[1].trim() : null;
    }}
    if (content.querySelector) {{
        var headerEl = content.querySelector('.popup-header');
        return headerEl ? headerEl.textContent.trim() : null;
    }}
    return null;
}}

document.addEventListener('DOMContentLoaded', function() {{
    var layerBtns = document.querySelectorAll('.layer-btn');
    layerBtns.forEach(function(btn) {{
        btn.addEventListener('click', function() {{
            layerBtns.forEach(function(b) {{ b.classList.remove('active'); }});
            this.classList.add('active');
            switchLayer(this.dataset.layer);
        }});
    }});

    var collapseBtn = document.querySelector('.collapse-btn');
    if (collapseBtn) {{
        collapseBtn.addEventListener('click', function() {{
            var grid = document.querySelector('.stats-grid');
            if (grid.style.display === 'none') {{
                grid.style.display = 'grid';
                this.textContent = '−';
            }} else {{
                grid.style.display = 'none';
                this.textContent = '+';
            }}
        }});
    }}
}});

function switchLayer(layerName) {{
    currentLayer = layerName;
    var markers = collectCircleMarkers();

    markers.forEach(function(marker) {{
        var districtName = extractDistrictName(marker.getPopup());
        if (districtName && districtData[districtName]) {{
            var data = districtData[districtName];
            var ratio = data[layerName] || 0;
            var newColor = getColorForRatio(ratio, layerName);
            marker.setStyle({{ fillColor: newColor }});

            var newRadius = data[layerName + '_radius'];
            if (typeof marker.setRadius === 'function' && newRadius) {{
                marker.setRadius(newRadius);
            }}
        }}
    }});

    // Update legend title
    var legendHeader = document.querySelector('.legend-header');
    if (legendHeader) {{
        var titles = {{
            'risk': 'RISK LEVEL',
            'casualties': 'CASUALTIES',
            'buildings': 'BUILDING DAMAGE',
            'infrastructure': 'INFRASTRUCTURE'
        }};
        legendHeader.textContent = titles[layerName] || 'RISK LEVEL';
    }}

    // Update legend colors
    var legendColors = document.querySelectorAll('.legend-color');
    var scale = colorScales[layerName] || colorScales.risk;
    if (legendColors.length >= 5) {{
        legendColors[0].style.background = scale[4];
        legendColors[1].style.background = scale[3];
        legendColors[2].style.background = scale[2];
        legendColors[3].style.background = scale[1];
        legendColors[4].style.background = scale[0];
    }}
}}
</script>
"""

# ============================================================================
# MAP GENERATION
# ============================================================================
def create_popup_html(district_data):
    """Create brutalist-styled popup HTML."""
    return f"""
    <div class="brutal-popup">
        <div class="popup-header">{district_data['ilce_adi']}</div>
        <div class="popup-body">
            <div class="popup-section">
                <div class="popup-section-title">Human Impact</div>
                <div class="popup-row">
                    <span class="popup-row-label">Fatalities</span>
                    <span class="popup-row-value critical">{int(district_data['can_kaybi_sayisi']):,}</span>
                </div>
                <div class="popup-row">
                    <span class="popup-row-label">Severe Injuries</span>
                    <span class="popup-row-value">{int(district_data['agir_yarali_sayisi']):,}</span>
                </div>
                <div class="popup-row">
                    <span class="popup-row-label">Hospitalized</span>
                    <span class="popup-row-value">{int(district_data['hastanede_tedavi_sayisi']):,}</span>
                </div>
                <div class="popup-row">
                    <span class="popup-row-label">Minor Injuries</span>
                    <span class="popup-row-value">{int(district_data['hafif_yarali_sayisi']):,}</span>
                </div>
            </div>
            <div class="popup-section">
                <div class="popup-section-title">Building Damage</div>
                <div class="popup-row">
                    <span class="popup-row-label">Collapsed</span>
                    <span class="popup-row-value critical">{int(district_data['cok_agir_hasarli_bina_sayisi']):,}</span>
                </div>
                <div class="popup-row">
                    <span class="popup-row-label">Severe</span>
                    <span class="popup-row-value">{int(district_data['agir_hasarli_bina_sayisi']):,}</span>
                </div>
                <div class="popup-row">
                    <span class="popup-row-label">Moderate</span>
                    <span class="popup-row-value">{int(district_data['orta_hasarli_bina_sayisi']):,}</span>
                </div>
                <div class="popup-row">
                    <span class="popup-row-label">Minor</span>
                    <span class="popup-row-value">{int(district_data['hafif_hasarli_bina_sayisi']):,}</span>
                </div>
            </div>
            <div class="popup-section">
                <div class="popup-section-title">Infrastructure</div>
                <div class="popup-row">
                    <span class="popup-row-label">Gas Lines</span>
                    <span class="popup-row-value">{int(district_data['dogalgaz_boru_hasari']):,}</span>
                </div>
                <div class="popup-row">
                    <span class="popup-row-label">Water Lines</span>
                    <span class="popup-row-value">{int(district_data['icme_suyu_boru_hasari']):,}</span>
                </div>
                <div class="popup-row">
                    <span class="popup-row-label">Sewage Lines</span>
                    <span class="popup-row-value">{int(district_data['atik_su_boru_hasari']):,}</span>
                </div>
            </div>
            <div class="popup-section">
                <div class="popup-section-title">Housing</div>
                <div class="popup-row">
                    <span class="popup-row-label">Temp. Shelter Need</span>
                    <span class="popup-row-value">{int(district_data['gecici_barinma']):,}</span>
                </div>
                <div class="popup-row">
                    <span class="popup-row-label">Neighborhoods</span>
                    <span class="popup-row-value">{int(district_data['mahalle_sayisi']):,}</span>
                </div>
            </div>
        </div>
    </div>
    """


def get_risk_color(risk_score, max_score):
    """Get color based on risk score."""
    ratio = risk_score / max_score if max_score > 0 else 0

    if ratio > 0.7:
        return '#FF2E2E'  # High risk - Red
    elif ratio > 0.4:
        return '#FF8C00'  # Medium-high - Orange
    elif ratio > 0.2:
        return '#FFD700'  # Medium - Yellow
    elif ratio > 0.1:
        return '#90EE90'  # Low-medium - Light green
    else:
        return '#00FF00'  # Low - Green


def create_stats_html(district_df):
    """Create statistics dashboard HTML."""
    total_deaths = int(district_df['can_kaybi_sayisi'].sum())
    total_injured = int(
        district_df['agir_yarali_sayisi'].sum()
        + district_df['hastanede_tedavi_sayisi'].sum()
        + district_df['hafif_yarali_sayisi'].sum()
    )
    total_buildings = int(district_df['total_building_damage'].sum())
    total_collapsed = int(district_df['cok_agir_hasarli_bina_sayisi'].sum())
    total_shelter = int(district_df['gecici_barinma'].sum())
    total_infra = int(district_df['total_infrastructure'].sum())

    return f"""
    <div class="stats-dashboard">
        <div class="stats-header">
            SCENARIO IMPACT SUMMARY
            <button class="collapse-btn">−</button>
        </div>
        <div class="stats-grid">
            <div class="stat-card-full">
                <div class="stat-value">{total_deaths:,}</div>
                <div class="stat-label">Estimated Fatalities</div>
            </div>
            <div class="stat-card">
                <div class="stat-value danger">{total_injured:,}</div>
                <div class="stat-label">Total Injured</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{total_buildings:,}</div>
                <div class="stat-label">Buildings Damaged</div>
            </div>
            <div class="stat-card">
                <div class="stat-value danger">{total_collapsed:,}</div>
                <div class="stat-label">Collapsed</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{total_shelter:,}</div>
                <div class="stat-label">Need Shelter</div>
            </div>
            <div class="stat-card-full" style="background: #1a1a1a;">
                <div class="stat-value" style="color: var(--brutal-cyan); font-size: 28px;">{total_infra:,}</div>
                <div class="stat-label">Infrastructure Damage Points</div>
            </div>
        </div>
    </div>
    """


def create_title_html():
    """Create title overlay HTML."""
    return """
    <div class="title-overlay">
        <div class="title-main">Istanbul Earthquake Scenario</div>
        <div class="title-sub">Risk Analysis Dashboard // Mw 7.5 Scenario</div>
    </div>
    """


def create_legend_html():
    """Create legend HTML."""
    return """
    <div class="legend-brutalist">
        <div class="legend-header">Risk Level</div>
        <div class="legend-body">
            <div class="legend-item">
                <div class="legend-color" style="background: #FF2E2E;"></div>
                <span>Critical</span>
            </div>
            <div class="legend-item">
                <div class="legend-color" style="background: #FF8C00;"></div>
                <span>High</span>
            </div>
            <div class="legend-item">
                <div class="legend-color" style="background: #FFD700;"></div>
                <span>Medium</span>
            </div>
            <div class="legend-item">
                <div class="legend-color" style="background: #90EE90;"></div>
                <span>Low-Medium</span>
            </div>
            <div class="legend-item">
                <div class="legend-color" style="background: #00FF00;"></div>
                <span>Low</span>
            </div>
        </div>
    </div>
    """


def create_layer_control_html():
    """Create custom layer control HTML."""
    return """
    <div class="layer-control-brutalist">
        <div class="layer-header">Data Layers</div>
        <button class="layer-btn active" data-layer="risk">Risk Score</button>
        <button class="layer-btn" data-layer="casualties">Casualties</button>
        <button class="layer-btn" data-layer="buildings">Building Damage</button>
        <button class="layer-btn" data-layer="infrastructure">Infrastructure</button>
    </div>
    """


def generate_dashboard(csv_path, output_path):
    """Generate the complete dashboard."""
    print("Loading and processing data...")
    raw_df, district_df = load_and_process_data(csv_path)

    print(f"Processed {len(district_df)} districts from {len(raw_df)} neighborhoods")

    # Validate that every district in CSV has coordinates
    missing_districts = sorted(set(district_df['ilce_adi']) - set(DISTRICT_COORDS.keys()))
    if missing_districts:
        raise ValueError(f"Missing coordinates for districts: {missing_districts}")

    # Create base map with Esri Dark Gray Canvas (no API key required)
    m = folium.Map(
        location=[41.0082, 28.9784],
        zoom_start=11,
        tiles=None,
        control_scale=True,
    )
    folium.TileLayer(
        tiles='https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}',
        attr='Tiles &copy; Esri &mdash; Esri, DeLorme, NAVTEQ',
        name='Esri Dark Gray Base',
        max_zoom=16,
    ).add_to(m)
    folium.TileLayer(
        tiles='https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}',
        attr='Labels &copy; Esri',
        name='Esri Dark Gray Labels',
        max_zoom=16,
        overlay=True,
        control=False,
    ).add_to(m)

    max_risk = district_df['risk_score'].max()

    # Single FeatureGroup; colors and radii are updated dynamically via JS
    layer_districts = folium.FeatureGroup(name='districts', show=True)

    print("Adding district markers...")
    for _, row in district_df.iterrows():
        district_name = row['ilce_adi']
        coords = DISTRICT_COORDS[district_name]
        popup_html = create_popup_html(row)

        risk_color = get_risk_color(row['risk_score'], max_risk)
        risk_size = max(15, min(40, 15 + (row['can_kaybi_sayisi'] / 50)))

        folium.CircleMarker(
            location=coords,
            radius=risk_size,
            popup=folium.Popup(popup_html, max_width=350),
            color='#000000',
            weight=3,
            fill=True,
            fill_color=risk_color,
            fill_opacity=0.85,
        ).add_to(layer_districts)

    layer_districts.add_to(m)

    # Save map to temp file to get full HTML structure
    with tempfile.NamedTemporaryFile(suffix='.html', delete=False) as tmp:
        temp_path = tmp.name

    try:
        m.save(temp_path)
        with open(temp_path, 'r', encoding='utf-8') as f:
            html = f.read()
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    print("Injecting Brutalist styles...")
    html = html.replace('</head>', BRUTALIST_CSS + '</head>')

    ui_components = (
        create_title_html()
        + create_stats_html(district_df)
        + create_legend_html()
        + create_layer_control_html()
        + create_brutalist_js(district_df)
    )
    html = html.replace('</body>', ui_components + '</body>')

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"Dashboard saved to: {output_path}")
    return output_path


# ============================================================================
# MAIN EXECUTION
# ============================================================================
if __name__ == '__main__':
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(script_dir, 'deprem-senaryosu-analiz-sonuclar.csv')
    output_path = os.path.join(script_dir, 'istanbul_earthquake_dashboard.html')

    generate_dashboard(csv_path, output_path)
    print("\n" + "=" * 60)
    print("DASHBOARD GENERATION COMPLETE")
    print("=" * 60)
    print("\nOpen the following file in your browser:")
    print(f"  {output_path}")"""
Istanbul Earthquake Scenario Visualization Dashboard
====================================================
A Folium-based interactive map with Modern Brutalist design aesthetic.
"""

import json
import os
import tempfile
import folium
import pandas as pd

# ============================================================================
# ISTANBUL DISTRICT COORDINATES (Centroids)
# ============================================================================
DISTRICT_COORDS = {
    "ADALAR": [40.8761, 29.1261],
    "ARNAVUTKÖY": [41.1847, 28.7397],
    "ATAŞEHİR": [40.9833, 29.1167],
    "AVCILAR": [40.9797, 28.7214],
    "BAĞCILAR": [41.0386, 28.8567],
    "BAHÇELİEVLER": [41.0019, 28.8597],
    "BAKIRKÖY": [40.9806, 28.8772],
    "BAŞAKŞEHİR": [41.0942, 28.8014],
    "BAYRAMPAŞA": [41.0456, 28.9119],
    "BEŞİKTAŞ": [41.0428, 29.0056],
    "BEYKOZ": [41.1317, 29.1017],
    "BEYLİKDÜZÜ": [41.0022, 28.6411],
    "BEYOĞLU": [41.0372, 28.9778],
    "BÜYÜKÇEKMECE": [41.0206, 28.5858],
    "ÇATALCA": [41.1439, 28.4606],
    "ÇEKMEKÖY": [41.0333, 29.1833],
    "ESENLER": [41.0433, 28.8767],
    "ESENYURT": [41.0333, 28.6833],
    "EYÜP": [41.0833, 28.9333],
    "FATİH": [41.0186, 28.9397],
    "GAZİOSMANPAŞA": [41.0667, 28.9167],
    "GÜNGÖREN": [41.0194, 28.8756],
    "KADIKÖY": [40.9833, 29.0333],
    "KAĞITHANE": [41.0833, 28.9667],
    "KARTAL": [40.9000, 29.1833],
    "KÜÇÜKÇEKMECE": [41.0000, 28.7667],
    "MALTEPE": [40.9333, 29.1333],
    "PENDİK": [40.8764, 29.2339],
    "SANCAKTEPE": [41.0000, 29.2333],
    "SARIYER": [41.1667, 29.0500],
    "SİLİVRİ": [41.0736, 28.2469],
    "SULTANBEYLİ": [40.9667, 29.2667],
    "SULTANGAZİ": [41.1000, 28.8667],
    "ŞİLE": [41.1756, 29.6128],
    "ŞİŞLİ": [41.0600, 28.9867],
    "TUZLA": [40.8167, 29.3000],
    "ÜMRANİYE": [41.0167, 29.1167],
    "ÜSKÜDAR": [41.0256, 29.0153],
    "ZEYTİNBURNU": [41.0000, 28.9000],
}

# ============================================================================
# DATA LOADING AND PROCESSING
# ============================================================================
def load_and_process_data(csv_path):
    """Load CSV (Windows-1254 Turkish encoding) and aggregate by district."""
    df = pd.read_csv(csv_path, sep=';', encoding='windows-1254')
    df['ilce_adi'] = df['ilce_adi'].astype(str).str.strip()
    df['mahalle_adi'] = df['mahalle_adi'].astype(str).str.strip()

    agg_cols = {
        'cok_agir_hasarli_bina_sayisi': 'sum',
        'agir_hasarli_bina_sayisi': 'sum',
        'orta_hasarli_bina_sayisi': 'sum',
        'hafif_hasarli_bina_sayisi': 'sum',
        'can_kaybi_sayisi': 'sum',
        'agir_yarali_sayisi': 'sum',
        'hastanede_tedavi_sayisi': 'sum',
        'hafif_yarali_sayisi': 'sum',
        'dogalgaz_boru_hasari': 'sum',
        'icme_suyu_boru_hasari': 'sum',
        'atik_su_boru_hasari': 'sum',
        'gecici_barinma': 'sum',
        'mahalle_adi': 'count',  # neighborhood count
    }

    district_df = df.groupby('ilce_adi').agg(agg_cols).reset_index()
    district_df.rename(columns={'mahalle_adi': 'mahalle_sayisi'}, inplace=True)

    # Calculate derived metrics
    district_df['total_building_damage'] = (
        district_df['cok_agir_hasarli_bina_sayisi']
        + district_df['agir_hasarli_bina_sayisi']
        + district_df['orta_hasarli_bina_sayisi']
        + district_df['hafif_hasarli_bina_sayisi']
    )

    district_df['total_casualties'] = (
        district_df['can_kaybi_sayisi']
        + district_df['agir_yarali_sayisi']
        + district_df['hastanede_tedavi_sayisi']
        + district_df['hafif_yarali_sayisi']
    )

    district_df['total_infrastructure'] = (
        district_df['dogalgaz_boru_hasari']
        + district_df['icme_suyu_boru_hasari']
        + district_df['atik_su_boru_hasari']
    )

    # Risk score (weighted)
    district_df['risk_score'] = (
        district_df['can_kaybi_sayisi'] * 100
        + district_df['agir_yarali_sayisi'] * 50
        + district_df['cok_agir_hasarli_bina_sayisi'] * 10
        + district_df['agir_hasarli_bina_sayisi'] * 5
    )

    return df, district_df

# ============================================================================
# BRUTALIST CSS STYLES
# ============================================================================
BRUTALIST_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;700&display=swap');

:root {
    --brutal-black: #000000;
    --brutal-white: #FFFFFF;
    --brutal-red: #FF2E2E;
    --brutal-cyan: #00FFFF;
    --brutal-yellow: #FFFF00;
}

* {
    font-family: 'Space Grotesk', system-ui, sans-serif;
}

/* STATISTICS DASHBOARD */
.stats-dashboard {
    position: fixed;
    top: 20px;
    right: 20px;
    z-index: 9999;
    background: var(--brutal-white);
    border: 4px solid var(--brutal-black);
    box-shadow: 8px 8px 0px var(--brutal-black);
    padding: 0;
    max-width: 320px;
    max-height: 90vh;
    overflow-y: auto;
}

.stats-header {
    background: var(--brutal-black);
    color: var(--brutal-white);
    padding: 15px 20px;
    text-transform: uppercase;
    font-weight: 700;
    font-size: 14px;
    letter-spacing: 0.1em;
    border-bottom: 4px solid var(--brutal-red);
}

.stats-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0;
}

.stat-card {
    border: 2px solid var(--brutal-black);
    padding: 15px;
    text-align: center;
    background: var(--brutal-white);
}

.stat-card:hover {
    background: var(--brutal-yellow);
}

.stat-value {
    font-size: 28px;
    font-weight: 700;
    color: var(--brutal-black);
    line-height: 1;
}

.stat-value.danger {
    color: var(--brutal-red);
}

.stat-label {
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--brutal-black);
    margin-top: 8px;
    font-weight: 700;
}

.stat-card-full {
    grid-column: span 2;
    border: 2px solid var(--brutal-black);
    padding: 15px 20px;
    background: var(--brutal-black);
    color: var(--brutal-white);
}

.stat-card-full .stat-value {
    color: var(--brutal-red);
    font-size: 42px;
}

.stat-card-full .stat-label {
    color: var(--brutal-white);
}

/* LAYER CONTROL */
.layer-control-brutalist {
    position: fixed;
    bottom: 30px;
    left: 20px;
    z-index: 9999;
    background: var(--brutal-white);
    border: 4px solid var(--brutal-black);
    box-shadow: 6px 6px 0px var(--brutal-black);
    padding: 0;
}

.layer-header {
    background: var(--brutal-black);
    color: var(--brutal-white);
    padding: 12px 20px;
    text-transform: uppercase;
    font-weight: 700;
    font-size: 12px;
    letter-spacing: 0.1em;
}

.layer-btn {
    display: block;
    width: 100%;
    padding: 12px 20px;
    background: var(--brutal-white);
    border: none;
    border-top: 2px solid var(--brutal-black);
    text-transform: uppercase;
    font-weight: 700;
    font-size: 11px;
    letter-spacing: 0.05em;
    cursor: pointer;
    text-align: left;
    transition: none;
}

.layer-btn:hover {
    background: var(--brutal-yellow);
}

.layer-btn.active {
    background: var(--brutal-black);
    color: var(--brutal-white);
}

/* POPUP STYLES */
.leaflet-popup-content-wrapper {
    border-radius: 0 !important;
    border: 4px solid var(--brutal-black) !important;
    box-shadow: 6px 6px 0px var(--brutal-black) !important;
    padding: 0 !important;
}

.leaflet-popup-tip {
    display: none !important;
}

.brutal-popup {
    font-family: 'Space Grotesk', system-ui, sans-serif;
    min-width: 280px;
}

.popup-header {
    background: var(--brutal-black);
    color: var(--brutal-white);
    padding: 12px 15px;
    text-transform: uppercase;
    font-weight: 700;
    font-size: 14px;
    letter-spacing: 0.05em;
    border-bottom: 3px solid var(--brutal-red);
}

.popup-body {
    padding: 0;
}

.popup-section {
    border-bottom: 2px solid var(--brutal-black);
    padding: 10px 15px;
}

.popup-section:last-child {
    border-bottom: none;
}

.popup-section-title {
    text-transform: uppercase;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.1em;
    color: #666;
    margin-bottom: 8px;
}

.popup-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 4px 0;
    font-size: 12px;
}

.popup-row-label {
    text-transform: uppercase;
    font-weight: 700;
    letter-spacing: 0.05em;
}

.popup-row-value {
    font-weight: 700;
    font-size: 14px;
}

.popup-row-value.critical {
    color: var(--brutal-red);
}

/* TITLE OVERLAY */
.title-overlay {
    position: fixed;
    top: 20px;
    left: 20px;
    z-index: 9999;
    background: var(--brutal-black);
    color: var(--brutal-white);
    padding: 20px 30px;
    border: 4px solid var(--brutal-white);
    box-shadow: 8px 8px 0px var(--brutal-red);
    max-width: 400px;
}

.title-main {
    font-size: 24px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    line-height: 1.2;
    margin-bottom: 10px;
}

.title-sub {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.15em;
    opacity: 0.8;
}

/* LEGEND */
.legend-brutalist {
    position: fixed;
    bottom: 30px;
    right: 20px;
    z-index: 9999;
    background: var(--brutal-white);
    border: 4px solid var(--brutal-black);
    box-shadow: 6px 6px 0px var(--brutal-black);
    padding: 0;
    width: 200px;
}

.legend-header {
    background: var(--brutal-black);
    color: var(--brutal-white);
    padding: 12px 15px;
    text-transform: uppercase;
    font-weight: 700;
    font-size: 11px;
    letter-spacing: 0.1em;
}

.legend-body {
    padding: 15px;
}

.legend-item {
    display: flex;
    align-items: center;
    margin-bottom: 8px;
    font-size: 11px;
    text-transform: uppercase;
    font-weight: 700;
    letter-spacing: 0.05em;
}

.legend-color {
    width: 24px;
    height: 24px;
    border: 2px solid var(--brutal-black);
    margin-right: 10px;
    flex-shrink: 0;
}

/* CIRCLE MARKERS */
.district-marker {
    border: 3px solid var(--brutal-black) !important;
    box-shadow: 3px 3px 0px var(--brutal-black) !important;
}

/* SCROLLBAR */
::-webkit-scrollbar {
    width: 12px;
}

::-webkit-scrollbar-track {
    background: var(--brutal-white);
    border-left: 2px solid var(--brutal-black);
}

::-webkit-scrollbar-thumb {
    background: var(--brutal-black);
}

/* Collapse button */
.collapse-btn {
    position: absolute;
    top: 10px;
    right: 10px;
    background: transparent;
    border: none;
    color: var(--brutal-white);
    cursor: pointer;
    font-size: 18px;
    font-weight: 700;
}
</style>
"""

# ============================================================================
# JAVASCRIPT FOR INTERACTIVITY
# ============================================================================
def create_brutalist_js(district_df):
    """Create JavaScript with embedded district data for dynamic layer switching."""
    max_risk = district_df['risk_score'].max()
    max_casualties = district_df['can_kaybi_sayisi'].max()
    max_buildings = district_df['total_building_damage'].max()
    max_infra = district_df['total_infrastructure'].max()

    districts_data = {}
    for _, row in district_df.iterrows():
        name = row['ilce_adi']
        districts_data[name] = {
            'risk': row['risk_score'] / max_risk if max_risk > 0 else 0,
            'casualties': row['can_kaybi_sayisi'] / max_casualties if max_casualties > 0 else 0,
            'buildings': row['total_building_damage'] / max_buildings if max_buildings > 0 else 0,
            'infrastructure': row['total_infrastructure'] / max_infra if max_infra > 0 else 0,
            'risk_radius': max(15, min(40, 15 + (row['can_kaybi_sayisi'] / 50))),
            'casualties_radius': max(15, min(40, 15 + (row['can_kaybi_sayisi'] / 50))),
            'buildings_radius': max(15, min(40, 15 + (row['total_building_damage'] / 1000))),
            'infrastructure_radius': max(15, min(40, 15 + (row['total_infrastructure'] / 20))),
        }

    districts_json = json.dumps(districts_data)

    return f"""
<script>
// District data for layer switching
var districtData = {districts_json};

// Color scales for each layer
var colorScales = {{
    risk: ['#00FF00', '#90EE90', '#FFD700', '#FF8C00', '#FF2E2E'],
    casualties: ['#FFEEEE', '#FFBBBB', '#FF8888', '#FF4444', '#FF0000'],
    buildings: ['#FFF5CC', '#FFE699', '#FFCC66', '#FF9933', '#FF6600'],
    infrastructure: ['#E6FFFF', '#CCFFFF', '#99FFFF', '#66FFFF', '#00FFFF']
}};

function getColorForRatio(ratio, layerName) {{
    var scale = colorScales[layerName] || colorScales.risk;
    if (ratio > 0.7) return scale[4];
    if (ratio > 0.4) return scale[3];
    if (ratio > 0.2) return scale[2];
    if (ratio > 0.1) return scale[1];
    return scale[0];
}}

var currentLayer = 'risk';
var circleMarkers = [];

function collectCircleMarkers() {{
    if (circleMarkers.length > 0) return circleMarkers;
    var mapElement = document.querySelector('.folium-map');
    if (!mapElement) return circleMarkers;

    var map = window[mapElement.id];
    if (!map) return circleMarkers;

    map.eachLayer(function(layer) {{
        if (layer instanceof L.CircleMarker && !(layer instanceof L.Circle)) {{
            circleMarkers.push(layer);
        }}
    }});
    console.log('Found', circleMarkers.length, 'circle markers');
    return circleMarkers;
}}

function extractDistrictName(popup) {{
    if (!popup) return null;
    var content = popup.getContent();
    if (!content) return null;

    if (typeof content === 'string') {{
        var match = content.match(/popup-header">([^<]+)</);
        return match ? match[1].trim() : null;
    }}
    if (content.querySelector) {{
        var headerEl = content.querySelector('.popup-header');
        return headerEl ? headerEl.textContent.trim() : null;
    }}
    return null;
}}

document.addEventListener('DOMContentLoaded', function() {{
    var layerBtns = document.querySelectorAll('.layer-btn');
    layerBtns.forEach(function(btn) {{
        btn.addEventListener('click', function() {{
            layerBtns.forEach(function(b) {{ b.classList.remove('active'); }});
            this.classList.add('active');
            switchLayer(this.dataset.layer);
        }});
    }});

    var collapseBtn = document.querySelector('.collapse-btn');
    if (collapseBtn) {{
        collapseBtn.addEventListener('click', function() {{
            var grid = document.querySelector('.stats-grid');
            if (grid.style.display === 'none') {{
                grid.style.display = 'grid';
                this.textContent = '−';
            }} else {{
                grid.style.display = 'none';
                this.textContent = '+';
            }}
        }});
    }}
}});

function switchLayer(layerName) {{
    currentLayer = layerName;
    var markers = collectCircleMarkers();

    markers.forEach(function(marker) {{
        var districtName = extractDistrictName(marker.getPopup());
        if (districtName && districtData[districtName]) {{
            var data = districtData[districtName];
            var ratio = data[layerName] || 0;
            var newColor = getColorForRatio(ratio, layerName);
            marker.setStyle({{ fillColor: newColor }});

            var newRadius = data[layerName + '_radius'];
            if (typeof marker.setRadius === 'function' && newRadius) {{
                marker.setRadius(newRadius);
            }}
        }}
    }});

    // Update legend title
    var legendHeader = document.querySelector('.legend-header');
    if (legendHeader) {{
        var titles = {{
            'risk': 'RISK LEVEL',
            'casualties': 'CASUALTIES',
            'buildings': 'BUILDING DAMAGE',
            'infrastructure': 'INFRASTRUCTURE'
        }};
        legendHeader.textContent = titles[layerName] || 'RISK LEVEL';
    }}

    // Update legend colors
    var legendColors = document.querySelectorAll('.legend-color');
    var scale = colorScales[layerName] || colorScales.risk;
    if (legendColors.length >= 5) {{
        legendColors[0].style.background = scale[4];
        legendColors[1].style.background = scale[3];
        legendColors[2].style.background = scale[2];
        legendColors[3].style.background = scale[1];
        legendColors[4].style.background = scale[0];
    }}
}}
</script>
"""

# ============================================================================
# MAP GENERATION
# ============================================================================
def create_popup_html(district_data):
    """Create brutalist-styled popup HTML."""
    return f"""
    <div class="brutal-popup">
        <div class="popup-header">{district_data['ilce_adi']}</div>
        <div class="popup-body">
            <div class="popup-section">
                <div class="popup-section-title">Human Impact</div>
                <div class="popup-row">
                    <span class="popup-row-label">Fatalities</span>
                    <span class="popup-row-value critical">{int(district_data['can_kaybi_sayisi']):,}</span>
                </div>
                <div class="popup-row">
                    <span class="popup-row-label">Severe Injuries</span>
                    <span class="popup-row-value">{int(district_data['agir_yarali_sayisi']):,}</span>
                </div>
                <div class="popup-row">
                    <span class="popup-row-label">Hospitalized</span>
                    <span class="popup-row-value">{int(district_data['hastanede_tedavi_sayisi']):,}</span>
                </div>
                <div class="popup-row">
                    <span class="popup-row-label">Minor Injuries</span>
                    <span class="popup-row-value">{int(district_data['hafif_yarali_sayisi']):,}</span>
                </div>
            </div>
            <div class="popup-section">
                <div class="popup-section-title">Building Damage</div>
                <div class="popup-row">
                    <span class="popup-row-label">Collapsed</span>
                    <span class="popup-row-value critical">{int(district_data['cok_agir_hasarli_bina_sayisi']):,}</span>
                </div>
                <div class="popup-row">
                    <span class="popup-row-label">Severe</span>
                    <span class="popup-row-value">{int(district_data['agir_hasarli_bina_sayisi']):,}</span>
                </div>
                <div class="popup-row">
                    <span class="popup-row-label">Moderate</span>
                    <span class="popup-row-value">{int(district_data['orta_hasarli_bina_sayisi']):,}</span>
                </div>
                <div class="popup-row">
                    <span class="popup-row-label">Minor</span>
                    <span class="popup-row-value">{int(district_data['hafif_hasarli_bina_sayisi']):,}</span>
                </div>
            </div>
            <div class="popup-section">
                <div class="popup-section-title">Infrastructure</div>
                <div class="popup-row">
                    <span class="popup-row-label">Gas Lines</span>
                    <span class="popup-row-value">{int(district_data['dogalgaz_boru_hasari']):,}</span>
                </div>
                <div class="popup-row">
                    <span class="popup-row-label">Water Lines</span>
                    <span class="popup-row-value">{int(district_data['icme_suyu_boru_hasari']):,}</span>
                </div>
                <div class="popup-row">
                    <span class="popup-row-label">Sewage Lines</span>
                    <span class="popup-row-value">{int(district_data['atik_su_boru_hasari']):,}</span>
                </div>
            </div>
            <div class="popup-section">
                <div class="popup-section-title">Housing</div>
                <div class="popup-row">
                    <span class="popup-row-label">Temp. Shelter Need</span>
                    <span class="popup-row-value">{int(district_data['gecici_barinma']):,}</span>
                </div>
                <div class="popup-row">
                    <span class="popup-row-label">Neighborhoods</span>
                    <span class="popup-row-value">{int(district_data['mahalle_sayisi']):,}</span>
                </div>
            </div>
        </div>
    </div>
    """


def get_risk_color(risk_score, max_score):
    """Get color based on risk score."""
    ratio = risk_score / max_score if max_score > 0 else 0

    if ratio > 0.7:
        return '#FF2E2E'  # High risk - Red
    elif ratio > 0.4:
        return '#FF8C00'  # Medium-high - Orange
    elif ratio > 0.2:
        return '#FFD700'  # Medium - Yellow
    elif ratio > 0.1:
        return '#90EE90'  # Low-medium - Light green
    else:
        return '#00FF00'  # Low - Green


def create_stats_html(district_df):
    """Create statistics dashboard HTML."""
    total_deaths = int(district_df['can_kaybi_sayisi'].sum())
    total_injured = int(
        district_df['agir_yarali_sayisi'].sum()
        + district_df['hastanede_tedavi_sayisi'].sum()
        + district_df['hafif_yarali_sayisi'].sum()
    )
    total_buildings = int(district_df['total_building_damage'].sum())
    total_collapsed = int(district_df['cok_agir_hasarli_bina_sayisi'].sum())
    total_shelter = int(district_df['gecici_barinma'].sum())
    total_infra = int(district_df['total_infrastructure'].sum())

    return f"""
    <div class="stats-dashboard">
        <div class="stats-header">
            SCENARIO IMPACT SUMMARY
            <button class="collapse-btn">−</button>
        </div>
        <div class="stats-grid">
            <div class="stat-card-full">
                <div class="stat-value">{total_deaths:,}</div>
                <div class="stat-label">Estimated Fatalities</div>
            </div>
            <div class="stat-card">
                <div class="stat-value danger">{total_injured:,}</div>
                <div class="stat-label">Total Injured</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{total_buildings:,}</div>
                <div class="stat-label">Buildings Damaged</div>
            </div>
            <div class="stat-card">
                <div class="stat-value danger">{total_collapsed:,}</div>
                <div class="stat-label">Collapsed</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{total_shelter:,}</div>
                <div class="stat-label">Need Shelter</div>
            </div>
            <div class="stat-card-full" style="background: #1a1a1a;">
                <div class="stat-value" style="color: var(--brutal-cyan); font-size: 28px;">{total_infra:,}</div>
                <div class="stat-label">Infrastructure Damage Points</div>
            </div>
        </div>
    </div>
    """


def create_title_html():
    """Create title overlay HTML."""
    return """
    <div class="title-overlay">
        <div class="title-main">Istanbul Earthquake Scenario</div>
        <div class="title-sub">Risk Analysis Dashboard // Mw 7.5 Scenario</div>
    </div>
    """


def create_legend_html():
    """Create legend HTML."""
    return """
    <div class="legend-brutalist">
        <div class="legend-header">Risk Level</div>
        <div class="legend-body">
            <div class="legend-item">
                <div class="legend-color" style="background: #FF2E2E;"></div>
                <span>Critical</span>
            </div>
            <div class="legend-item">
                <div class="legend-color" style="background: #FF8C00;"></div>
                <span>High</span>
            </div>
            <div class="legend-item">
                <div class="legend-color" style="background: #FFD700;"></div>
                <span>Medium</span>
            </div>
            <div class="legend-item">
                <div class="legend-color" style="background: #90EE90;"></div>
                <span>Low-Medium</span>
            </div>
            <div class="legend-item">
                <div class="legend-color" style="background: #00FF00;"></div>
                <span>Low</span>
            </div>
        </div>
    </div>
    """


def create_layer_control_html():
    """Create custom layer control HTML."""
    return """
    <div class="layer-control-brutalist">
        <div class="layer-header">Data Layers</div>
        <button class="layer-btn active" data-layer="risk">Risk Score</button>
        <button class="layer-btn" data-layer="casualties">Casualties</button>
        <button class="layer-btn" data-layer="buildings">Building Damage</button>
        <button class="layer-btn" data-layer="infrastructure">Infrastructure</button>
    </div>
    """


def generate_dashboard(csv_path, output_path):
    """Generate the complete dashboard."""
    print("Loading and processing data...")
    raw_df, district_df = load_and_process_data(csv_path)

    print(f"Processed {len(district_df)} districts from {len(raw_df)} neighborhoods")

    # Validate that every district in CSV has coordinates
    missing_districts = sorted(set(district_df['ilce_adi']) - set(DISTRICT_COORDS.keys()))
    if missing_districts:
        raise ValueError(f"Missing coordinates for districts: {missing_districts}")

    # Create base map with dark tiles
    m = folium.Map(
        location=[41.0082, 28.9784],
        zoom_start=10,
        tiles='CartoDB dark_matter',
        control_scale=True,
    )

    max_risk = district_df['risk_score'].max()

    # Single FeatureGroup; colors and radii are updated dynamically via JS
    layer_districts = folium.FeatureGroup(name='districts', show=True)

    print("Adding district markers...")
    for _, row in district_df.iterrows():
        district_name = row['ilce_adi']
        coords = DISTRICT_COORDS[district_name]
        popup_html = create_popup_html(row)

        risk_color = get_risk_color(row['risk_score'], max_risk)
        risk_size = max(15, min(40, 15 + (row['can_kaybi_sayisi'] / 50)))

        folium.CircleMarker(
            location=coords,
            radius=risk_size,
            popup=folium.Popup(popup_html, max_width=350),
            color='#000000',
            weight=3,
            fill=True,
            fill_color=risk_color,
            fill_opacity=0.85,
        ).add_to(layer_districts)

    layer_districts.add_to(m)

    # Save map to temp file to get full HTML structure
    with tempfile.NamedTemporaryFile(suffix='.html', delete=False) as tmp:
        temp_path = tmp.name

    try:
        m.save(temp_path)
        with open(temp_path, 'r', encoding='utf-8') as f:
            html = f.read()
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    print("Injecting Brutalist styles...")
    html = html.replace('</head>', BRUTALIST_CSS + '</head>')

    ui_components = (
        create_title_html()
        + create_stats_html(district_df)
        + create_legend_html()
        + create_layer_control_html()
        + create_brutalist_js(district_df)
    )
    html = html.replace('</body>', ui_components + '</body>')

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"Dashboard saved to: {output_path}")
    return output_path


# ============================================================================
# MAIN EXECUTION
# ============================================================================
if __name__ == '__main__':
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(script_dir, 'deprem-senaryosu-analiz-sonuclar.csv')
    output_path = os.path.join(script_dir, 'istanbul_earthquake_dashboard.html')

    generate_dashboard(csv_path, output_path)
    print("\n" + "=" * 60)
    print("DASHBOARD GENERATION COMPLETE")
    print("=" * 60)
    print("\nOpen the following file in your browser:")
    print(f"  {output_path}")
