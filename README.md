# 🌲 ForestPulse-3D
> **Autonomous Real-Time Ecological Telemetry & Predictive Wildfire Early-Warning Platform**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Open-Meteo Synoptic API](https://img.shields.io/badge/Weather-Open--Meteo-brightgreen.svg)](https://open-meteo.com/)
[![NASA FIRMS Telemetry](https://img.shields.io/badge/Satellites-NASA%20FIRMS-orange.svg)](https://firms.modaps.eosdis.nasa.gov/)

---

## 📸 Real-time Interactive Dashboard
![ForestPulse-3D Dashboard](docs/screenshots/dashboard.png)

---

## 🌍 Overview & Global Architecture
**ForestPulse-3D** is an open-source, zero-cost, high-performance monitoring and early-warning engine engineered for fragile forest biomes. While initially calibrated on the ancient UNESCO World Heritage **Hyrcanian Forests**, its underlying geospatial and ecophysiological pipeline is designed to scale globally to any temperate, tropical, or boreal ecosystem.

### Key Capabilities:
- **Zero-Cost & Real-time:** Interfaces directly with open live telemetry feeds (NASA FIRMS MODIS/VIIRS thermal anomalies and Open-Meteo synoptic meteorological feeds) with zero paid subscriptions.
- **Ecophysiological Risk Engine:** Integrates live fuel moisture deficit, synoptic wind shear vectors, dry air temperature, and UNESCO boundary vector geometries into a unified fire hazard index.
- **Cross-Platform & Responsive:** Lightweight Leaflet/GIS client optimized for smooth performance on desktop and mobile browsers alike.
- **Architectural Modularity:** Built on FastAPI with asynchronous streaming and clear separation of service layers for rapid adaptation to global forest coordinates.

---

## 🚀 Quick Start

### 1. Clone Repository
\\\ash
git clone https://github.com/fazeli1977-dot/ForestPulse-3D.git
cd ForestPulse-3D
\\\

### 2. Install Dependencies & Run
\\\ash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
\\\
Visit **\http://localhost:8000\** in your browser.
