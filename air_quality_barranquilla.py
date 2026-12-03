# ==========================================================================
# AIR-BAQ: AIR QUALITY IN BARRANQUILLA — PM2.5 AND WEATHER (2019–2025)
# Rule-based classification of daily PM2.5 exposure risk
#
# Author: Laura Restrepo Cabarcas — Universidad de la Costa (CUC)
#
# Data:
#    - PM2.5: SISAIRE–IDEAM daily means from three monitoring stations


#             (Policía, Tres Ave Marías and Juan Mina)
#    - Weather: Open-Meteo (ERA5 reanalysis), one grid point for Barranquilla
#               (10.93 N, 74.77 W): daily temperature, humidity, wind and rain
#
# What the program does:
#    1. Reads every day in the database and stores it in a list.
#    2. Classifies each day: air quality index (ICA), weather, wind season,
#       estimated traffic, dispersion conditions and risk level.
#    3. Shows a menu to view the summary or look up a specific day.
#    4. On exit, prints a final report with the consolidated results.
#
# The file pm25_clima_barranquilla.csv must be in the same folder.
# ==========================================================================

import csv
from datetime import date

DATA_FILE = "pm25_clima_barranquilla.csv"

# ---- thresholds ----
WHO_GUIDELINE = 15.0        # µg/m³, 24-h mean (WHO, 2021)
NATIONAL_LIMIT = 37.0       # µg/m³, 24-h mean (Colombian Resolution 2254 of 2017)
MIN_VALID = 1.0             # readings below this are treated as instrument failures
LOW_WIND = 2.0              # m/s, about the 25th percentile of the daily wind speed
VERY_HOT = 33.0             # °C, daily maximum above which a day counts as very hot
HOT_DRY = 32.0              # °C, daily maximum used for the dispersion rule
HEAVY_RAIN = 5.0            # mm, daily rain above which the air is "washed"

# Position of each field in a row of the CSV file
COLUMNS = {
    "station": 0,
    "latitude": 1,
    "longitude": 2,
    "date": 3,
    "pm25": 4,
    "temp_mean": 5,
    "temp_max": 6,
    "humidity": 7,
    "wind": 8,
    "wind_dir": 9,
    "rain": 10,
}

# Station names exactly as they appear in the database
STATIONS = {"1": "POLICIA", "2": "TRES AVE MARIAS", "3": "JUAN MINA"}


# --------------------------------------------------------------------------
# 1. RULES ON PM2.5
# --------------------------------------------------------------------------

def is_valid_reading(pm25):
    """A reading below 1 µg/m³ is discarded as an instrument failure."""
    return pm25 >= MIN_VALID


def exceeds_who(pm25):
    """Event A: the day exceeds the WHO 24-h guideline."""
    return pm25 > WHO_GUIDELINE


def exceeds_national(pm25):
    """Event N: the day exceeds the Colombian 24-h limit."""
    return pm25 > NATIONAL_LIMIT


def classify_aqi(pm25):
    """PM2.5 category of the Colombian air quality index (Res. 2254 of 2017)."""
    if pm25 <= 12:
        return "Good"
    elif pm25 <= 37:
        return "Acceptable"
    elif pm25 <= 55:
        return "Harmful to sensitive groups"
    elif pm25 <= 150:
        return "Harmful"


    elif pm25 <= 250:
        return "Very harmful"
    else:
        return "Hazardous"


# --------------------------------------------------------------------------
# 2. RULES ON DATE AND STATION
# --------------------------------------------------------------------------

def get_wind_season(month):
    """May to October: weak trade winds (lower ventilation)."""
    if 5 <= month <= 10:
        return "Weak winds"
    else:
        return "Strong winds"


def get_day_type(day):
    """weekday() returns 0 = Monday ... 5 = Saturday, 6 = Sunday."""
    if day.weekday() >= 5:
        return "Weekend"
    else:
        return "Weekday"


def estimate_traffic(day):
    """The database has no traffic counts: traffic is estimated from the weekday."""
    if day.weekday() <= 4:        # Monday to Friday
        return "high"
    elif day.weekday() == 5:      # Saturday
        return "medium"
    else:                         # Sunday
        return "low"


def get_station_type(station):
    if station == "POLICIA" or station == "TRES AVE MARIAS":
        return "Urban"
    elif station == "JUAN MINA":
        return "Peri-urban"
    else:
        return "Unknown"


# --------------------------------------------------------------------------
# 3. RULES ON WEATHER
# --------------------------------------------------------------------------

def classify_temperature(temp_max):
    """Daily maximum temperature (°C)."""
    if temp_max > VERY_HOT:
        return "Very hot"
    elif temp_max > 31:
        return "Hot"
    else:
        return "Mild"


def classify_wind(speed):
    """Daily mean wind speed at 10 m (m/s)."""
    if speed < LOW_WIND:
        return "Weak"
    elif speed < 4:
        return "Moderate"
    else:
        return "Strong"


def classify_rain(mm):
    """Daily total precipitation (mm)."""
    if mm == 0:
        return "Dry"
    elif mm <= HEAVY_RAIN:
        return "Light rain"


    else:
        return "Heavy rain"


def classify_humidity(humidity):
    """Daily mean relative humidity (%)."""
    if humidity > 85:
        return "Very humid"
    elif humidity >= 70:
        return "Humid"
    else:
        return "Dry"


def get_wind_direction(degrees):
    """Converts degrees (0–360) into the compass point the wind blows from."""
    if degrees < 22.5 or degrees >= 337.5:
        return "N"
    elif degrees < 67.5:
        return "NE"
    elif degrees < 112.5:
        return "E"
    elif degrees < 157.5:
        return "SE"
    elif degrees < 202.5:
        return "S"
    elif degrees < 247.5:
        return "SW"
    elif degrees < 292.5:
        return "W"
    else:
        return "NW"


def classify_dispersion(temp_max, rain):
    """Heavy rain washes particles out; hot days without heavy rain concentrate them."""
    if rain > HEAVY_RAIN:
        return "Favorable (washed by rain)"
    elif temp_max > HOT_DRY:
        return "Unfavorable (heat without rain)"
    else:
        return "Normal"


# --------------------------------------------------------------------------
# 4. RISK LEVEL AND RECOMMENDATION (nested conditionals)
# --------------------------------------------------------------------------

def classify_risk(pm25, temp_max, wind, traffic):
    """Risk level from PM2.5, estimated traffic, wind speed and temperature."""
    if pm25 > NATIONAL_LIMIT:
        if traffic == "high" and wind < LOW_WIND:
            return "High"
        else:
            return "Medium"
    elif pm25 > WHO_GUIDELINE:
        if temp_max > VERY_HOT or traffic == "high":
            return "Medium"
        else:
            return "Low"
    else:
        return "Low"


def recommend_for_construction(pm25, dispersion):
    """Recommendation for construction sites from PM2.5 and dispersion."""
    if exceeds_national(pm25):
        return "ALERT: suspend excavation and demolition work that day."
    elif exceeds_who(pm25):
        if dispersion == "Unfavorable (heat without rain)":
            return "Reinforce control: wet roads and cover materials."
        else:
            return "Caution: wet roads at work fronts."
    else:
        if dispersion == "Unfavorable (heat without rain)":
            return "Monitor: hot, dry day, PM2.5 may rise."
        else:
            return "Normal conditions: activities can be scheduled."


def classify_day(station, day, pm25, weather):
    """Applies every rule to one record and returns it as a dictionary."""
    dispersion = classify_dispersion(weather["temp_max"], weather["rain"])
    traffic = estimate_traffic(day)
    return {
        "station": station,
        "date": day,
        "pm25": pm25,
        "weather": weather,
        "exceeds_who": exceeds_who(pm25),
        "exceeds_national": exceeds_national(pm25),
        "aqi": classify_aqi(pm25),
        "season": get_wind_season(day.month),
        "day_type": get_day_type(day),
        "station_type": get_station_type(station),
        "temperature": classify_temperature(weather["temp_max"]),
        "wind": classify_wind(weather["wind"]),
        "rain": classify_rain(weather["rain"]),
        "humidity": classify_humidity(weather["humidity"]),
        "direction": get_wind_direction(weather["wind_dir"]),
        "dispersion": dispersion,
        "traffic": traffic,
        "risk": classify_risk(pm25, weather["temp_max"], weather["wind"], traffic),
        "recommendation": recommend_for_construction(pm25, dispersion),
    }


# --------------------------------------------------------------------------
# 5. READING THE DATABASE
# --------------------------------------------------------------------------

def text_to_date(text):
    """Converts 'M/D/YYYY' into a date. Raises ValueError if it is not valid."""
    month, day, year = text.strip().split("/")
    return date(int(year), int(month), int(day))


def read_data(file_name):
    """Reads the CSV and returns the list of classified days and how many were discarded."""
    records = []
    discarded = 0
    with open(file_name, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        next(reader)                       # skip the header row
        for row in reader:
            if not row:                    # skip empty lines at the end of the file
                continue
            pm25 = float(row[COLUMNS["pm25"]])
            if not is_valid_reading(pm25):
                discarded += 1
                continue
            weather = {
                "temp_mean": float(row[COLUMNS["temp_mean"]]),
                "temp_max": float(row[COLUMNS["temp_max"]]),
                "humidity": float(row[COLUMNS["humidity"]]),
                "wind": float(row[COLUMNS["wind"]]),
                "wind_dir": float(row[COLUMNS["wind_dir"]]),
                "rain": float(row[COLUMNS["rain"]]),
            }
            day = text_to_date(row[COLUMNS["date"]])
            records.append(classify_day(row[COLUMNS["station"]], day, pm25, weather))
    return records, discarded


# --------------------------------------------------------------------------
# 6. COUNTS AND PROBABILITIES
# --------------------------------------------------------------------------

def conditional_probability(records, field, value):
    """P(A | field = value): days above the WHO guideline under that condition
    divided by all days with that condition."""
    condition_days = 0
    exceedance_days = 0
    for r in records:
        if r[field] == value:
            condition_days += 1


            if r["exceeds_who"]:
                exceedance_days += 1
    if condition_days == 0:               # avoids dividing by zero
        return 0, 0, 0
    return exceedance_days, condition_days, exceedance_days / condition_days


def count_by_field(records, field):
    """How many days take each value of a field (AQI category, risk level...)."""
    counts = {}
    for r in records:
        counts[r[field]] = counts.get(r[field], 0) + 1
    return counts


def print_conditions(records, title, field, values, p_a):
    print(f"\n {title}")
    for value in values:
        a, total, p = conditional_probability(records, field, value)
        if total == 0:
            continue
        # A difference of more than 5 % from P(A) is reported as higher or lower risk
        if p > p_a * 1.05:
            reading = "higher risk"
        elif p < p_a * 0.95:
            reading = "lower risk"
        else:
            reading = "close to average"
        print(f"    P(A | {value:<32}) = {a:4d} / {total:4d} = {p:.3f} -> {reading}")


def print_count(title, counts, n):
    print(f"\n{title}:")
    for name, count in counts.items():
        print(f" {name:<30} {count:5d}      ({count / n:.1%})")


def summary(records):
    n = len(records)
    who_days = 0
    national_days = 0
    for r in records:
        if r["exceeds_who"]:
            who_days += 1
        if r["exceeds_national"]:
            national_days += 1
    p_a = who_days / n

    print("\n=========== DATABASE SUMMARY ===========")
    print(f"Station-days: {n}")
    print(f"P(A) days > 15 µg/m³ (WHO):        {who_days:5d} / {n} = {p_a:.3f}")
    print(f"P(Ac) days meeting the WHO value:              = {1 - p_a:.3f}")
    print(f"P(N) days > 37 µg/m³ (national): {national_days:5d} / {n} = {national_days / n:.3f}")

    print_count("Days by AQI category", count_by_field(records, "aqi"), n)
    print_count("Days by risk level", count_by_field(records, "risk"), n)

    print("\nProbability of exceeding the WHO guideline under each condition:")
    print_conditions(records, "Station", "station", ["POLICIA", "TRES AVE MARIAS", "JUAN MINA"], p_a)
    print_conditions(records, "Wind season", "season", ["Weak winds", "Strong winds"], p_a)
    print_conditions(records, "Day type", "day_type", ["Weekday", "Weekend"], p_a)
    print_conditions(records, "Maximum temperature", "temperature", ["Mild", "Hot", "Very hot"], p_a)
    print_conditions(records, "Wind", "wind", ["Weak", "Moderate", "Strong"], p_a)
    print_conditions(records, "Rain", "rain", ["Dry", "Light rain", "Heavy rain"], p_a)
    print_conditions(records, "Humidity", "humidity", ["Dry", "Humid", "Very humid"], p_a)
    print_conditions(records, "Wind direction", "direction", ["N", "NE", "E", "SE", "S", "SW", "W", "NW"],
p_a)
    print_conditions(records, "Dispersion", "dispersion",
                        ["Favorable (washed by rain)", "Normal", "Unfavorable (heat without rain)"], p_a)


# --------------------------------------------------------------------------
# 7. USER QUERIES
# --------------------------------------------------------------------------

def show_day(r):


    w = r["weather"]
    print("\n----------- Result -----------")
    print(f"Station:          {r['station']} ({r['station_type']})")
    print(f"Date:             {r['date']} ({r['day_type']}, {r['season']})")
    print(f"PM2.5:            {r['pm25']:.2f} µg/m³")
    print(f"AQI category:     {r['aqi']}")
    if r["exceeds_who"]:
        print("WHO guideline:    EXCEEDS 15 µg/m³")
    else:
        print("WHO guideline:    met")
    if r["exceeds_national"]:
        print("National limit:   EXCEEDS 37 µg/m³")
    else:
        print("National limit:   met")
    print("--- Weather ---")
    print(f"Max temperature: {w['temp_max']:.1f} °C ({r['temperature']})")
    print(f"Wind:             {w['wind']:.2f} m/s from the {r['direction']} ({r['wind']})")
    print(f"Rain:             {w['rain']:.1f} mm ({r['rain']})")
    print(f"Humidity:         {w['humidity']:.0f} % ({r['humidity']})")
    print(f"Dispersion:       {r['dispersion']}")
    print("--- Risk ---")
    print(f"Estimated traffic: {r['traffic']}")
    print(f"Risk level:       {r['risk']}")
    print(f"Recommendation:   {r['recommendation']}")


def ask_station():
    """Returns the station name, or None if the option is not 1, 2 or 3."""
    print("Stations: 1) Policía 2) Tres Ave Marías 3) Juan Mina")
    option = input("Choose a station (1-3): ").strip()
    if option in STATIONS:
        return STATIONS[option]
    print("Invalid option.")
    return None


def look_up_day(records):
    station = ask_station()
    if station is None:
        return
    try:
        day = text_to_date(input("Date (M/D/YYYY): "))
    except ValueError:
        print("Invalid date format.")
        return
    for r in records:
        if r["station"] == station and r["date"] == day:
            show_day(r)
            return
    print("No measurement for that station on that date.")


# --------------------------------------------------------------------------
# 8. MAIN PROGRAM (menu)
# --------------------------------------------------------------------------

def main():
    print("AIR QUALITY IN BARRANQUILLA — PM2.5 AND WEATHER")
    records, discarded = read_data(DATA_FILE)
    print(f"Valid records: {len(records)} | Discarded (< 1 µg/m³): {discarded}")

    option = ""
    while option != "3":
        print("\n=============== MENU ===============")
        print("1. View summary and probabilities")
        print("2. Look up a day in the database")
        print("3. Exit and view final report")
        option = input("Option: ").strip()

        if option == "1":
            summary(records)
        elif option == "2":
            look_up_day(records)
        elif option == "3":
            print("\n========== FINAL REPORT ==========")
            summary(records)
            print("\nEnd of program.")
        else:
            print("Invalid option, please try again.")


if __name__ == "__main__":
    main()
