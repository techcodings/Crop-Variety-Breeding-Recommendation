---
title: Crop Variety Recommendation Engine
emoji: 🌾
colorFrom: green
colorTo: yellow
sdk: docker
app_file: app.py
pinned: false
license: mit
---

# Crop Variety Recommendation Engine

AgroVerse demo application that recommends **crop varieties** based on:

- Crop type and location  
- Preferred varieties  
- Target yield and sowing date  
- Disease concerns  
- Optional uploaded soil test (CSV)

The frontend is a small single-page app using **Chart.js** and the AgroVerse
neon green/yellow theme.

---

## Project Structure

```text
.
├── app.py                 # Backend API server
├── data/
│   └── synthetic_varieties...  # Synthetic variety data
├── models/
│   └── recommender_gnn...      # Recommender model (demo)
├── utils/
│   └── mock_br.py         # Mock business rules
├── templates/
│   └── index.html         # Main UI (AgroVerse theme)
└── static/
    ├── style.css          # Neon AgroVerse styling
    └── main.js            # Frontend logic (fetch + charts)
