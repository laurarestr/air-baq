# AIR-BAQ: A Rule-Based Python Tool for Classifying Daily PM2.5 and Exposure Risk in Barranquilla, Colombia (2019–2025) 
A rule-based Python tool that combines daily PM2.5 from three public monitoring stations (SISAIRE–IDEAM: Policía, Tres Ave Marías and Juan Mina) with daily ERA5 reanalysis weather (Open-Meteo) to classify each day by air quality index, dispersion conditions and a three-level exposure risk, and to recommend dust controls for construction sites.

## Key findings

- PM2.5 exceeded the **WHO 24-h guideline (15 µg/m³) on 36.0%** of 3,219 station-days, but the **Colombian limit (37 µg/m³) on only 1.7%**. Meeting the national standard does not mean healthy air.
- Exceedance risk was **0.618 on days above 33 °C** vs. 0.233 on days at or below 31 °C (Cramér's V = 0.26).
- Station mattered most: **0.468 at the urban hot spot** vs. 0.026 at the peri-urban station (V = 0.34). Heavy rain lowered the risk to 0.254.
- Risk levels: 2,310 Low, 905 Medium and 4 High station-days.

## How to run

Uses Python 3 and the standard library only.

```bash
python air_quality_barranquilla.py
```

Put `pm25_clima_barranquilla.csv` in the same folder, with these columns:

`station, latitude, longitude, date (M/D/YYYY), pm25, temp_mean, temp_max, humidity, wind, wind_dir, rain`

PM2.5 data are public through [SISAIRE (IDEAM)](http://sisaire.ideam.gov.co) and weather data through [Open-Meteo](https://open-meteo.com/) (ERA5).

The program shows a menu: view the database summary with conditional exceedance probabilities, look up a specific station and day, or exit with a final report.

## About

Course project for Algorithms & Programming, Universidad de la Costa (2026). Author and developer: Laura Restrepo Cabarcas.
