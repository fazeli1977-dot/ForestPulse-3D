# 🌲 ForestPulse-3D
> **Next-Generation Real-Time Forest Canopy Monitoring, Ecophysiological Telemetry & Wildfire Early Warning System**

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Three.js](https://img.shields.io/badge/3D%20Engine-Three.js-black?style=flat-square&logo=three.js&logoColor=white)](https://threejs.org/)
[![NASA FIRMS](https://img.shields.io/badge/Thermal%20Data-NASA%20FIRMS-red?style=flat-square&logo=nasa&logoColor=white)](https://firms.modaps.eosdis.nasa.gov/)
[![Open-Meteo](https://img.shields.io/badge/Weather-Open--Meteo-blue?style=flat-square)](https://open-meteo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)
[![Coverage](https://img.shields.io/badge/Tests-Pytest%20Passing-brightgreen?style=flat-square&logo=pytest&logoColor=white)](tests/)

---

## 🌍 Overview

**ForestPulse-3D** is a production-grade, zero-cost, real-time spatial intelligence platform designed for ecological conservation, biomass tracking, and dynamic wildfire susceptibility modeling. 

Initially tuned and calibrated for the ancient UNESCO-listed **Caspian Hyrcanian Mixed Forests**, the architecture is completely modular and built to scale globally across any terrestrial biome.

### ✨ Key Capabilities
- **🔥 Live Thermal Anomaly Detection**: Integrated directly with NASA FIRMS (VIIRS & MODIS) API with 0-cost keys for real-time fire detection.
- **⚡ Ecophysiological & Weather Telemetry**: Dynamic live pulls from high-precision Open-Meteo synoptic feeds (surface temperature, VPD, wind vectors, soil moisture, and FWI fuel dryness).
- **🌲 3D Canopy & Transect Analytics**: Interactive terrain elevation profiling, vertical canopy stratification, aboveground biomass (AGB Mg/ha), and carbon sequestration indexing.
- **🌐 Dual-Mode Dynamic UI**: Seamless RTL (Persian) & LTR (English) localization with zero-latency responsive layout across desktop and mobile browsers.
- **☁️ Cloud & Edge Ready**: Ultra-fast FastAPI backend with asynchronous client caching and persistent cross-session telemetry.

---

## 📸 System Showcase

| 3D Topographic Analysis & Dynamic Elevation Transects | Real-Time Wildfire Early Warning & NASA Hotspots |
|:---:|:---:|
| ![Transect View](docs/screenshots/transect_profile.webp) | ![Fire Risk Dashboard](docs/screenshots/fire_risk_telemetry.webp) |

| Multi-Zone Regional Selection (UNESCO Sites) | Live Microclimatic & Stand Density Metrics |
|:---:|:---:|
| ![Region Selector](docs/screenshots/region_selector.webp) | ![Ecophys Panel](docs/screenshots/ecophys_panel.webp) |

---

## 🏛 Architecture & Live Data Pipeline
```text
[ Public Data Ingestion ]
  +--------------------------------+
  |  NASA FIRMS (VIIRS/MODIS API)  | ----+
  +--------------------------------+     |
  |  Open-Meteo Synoptic Weather   | ----+--> [ FastAPI Asynchronous Engine ]
  +--------------------------------+     |         - Dynamic FWI Calculation
  |  Verified UNESCO Shapefiles    | ----+         - Canopy Density Stratification
  +--------------------------------+               - In-Memory Non-Blocking Cache
|
v
[ WebGL / Three.js Frontend ]
- Real-Time MapLibre / Leaflet
- Dynamic Transect SVG / Canvas
- Responsive Touch & Mouse Controls

### 🛰 Zero-Cost, Authoritative Data Sources
1. **NASA FIRMS (Fire Information for Resource Management System)**: VIIRS SNPP / NOAA-20 / MODIS near-real-time active fire anomalies.
2. **Open-Meteo API**: High-resolution hourly atmospheric & soil condition modeling without API fees or proprietary boundaries.
3. **Verified Hyrcanian Eco-Regions**: High-precision boundary polygons calibrated against official forestry conservation and reserve datasets.

---

## 🚀 Quick Start (Local Setup)

### Prerequisites
- Python 3.10+ / 3.12
- Git

### 1. Clone & Navigate
powershell
git clone https://github.com/fazeli1977-dot/ForestPulse-3D.git
cd ForestPulse-3D

### 2. Environment Setup
Create your `.env` file from the provided template:
powershell
Copy-Item .env.example .env
Add your free NASA FIRMS MAP_KEY inside `.env`:
env
FIRMS_MAP_KEY="your_free_firms_key_here"
PORT=8000
HOST="0.0.0.0"
*(Get a free key instantly at [NASA FIRMS MAP Key Request](https://firms.modaps.eosdis.nasa.gov/api/map_key/))*

### 3. Install Dependencies
powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

### 4. Run Application
powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
Open **[http://localhost:8000](http://localhost:8000)** in your browser.

---

## 🧪 Testing & Verification

Run the comprehensive test suite to verify API endpoints, synoptic calculation routines, and polygon integrity:
powershell
pytest -v

---

## 🗺 Global Expansion Blueprint

The core architecture uses decoupled coordinate boundaries and generic bioclimatic models. To adapt **ForestPulse-3D** to the **Amazon Rainforest**, **Taiga Boreal**, or the **Black Forest**:
1. Drop the regional GeoJSON into `data/boundaries/`.
2. Configure bioclimatic moisture constants inside `app/services/ecophys_synoptic_service.py`.
3. Register the bounding box coordinates inside the frontend region switcher (`app/static/js/main.js`).

---

## 🔒 Security & Privacy

- No sensitive API credentials or tokens are committed to this repository.
- Full `.gitignore` configured for `.env`, `__pycache__`, virtual environments, and local build artifacts.

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.