
import requests
import pandas as pd
from sqlalchemy import create_engine, text
from datetime import date

API_KEY = "cb3b7ff5870bf1836fcc688dc62dcb4f"   # Replace with your OpenWeather API key
CITY = "Pune"

# PostgreSQL connection string
# Format: postgresql+psycopg2://USER:PASSWORD@HOST:PORT/DB
PG_CONN_STRING = "postgresql+psycopg2://postgres:Root@localhost:5432/sales_weatherinfo_db"


def fetch_weather(api_key, city):
    """Fetch live weather data from OpenWeather API."""
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": api_key.strip(), "units": "metric"}

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    data = response.json()

    return {
        "weather_date": date.today(),
        "city": city,
        "temp_c": data["main"]["temp"],
        "humidity": data["main"]["humidity"],
        "description": data["weather"][0]["description"],
    }


def ensure_weather_table(engine) -> None:
    """Create weather table in PostgreSQL if it doesn't exist."""
    ddl = """
    CREATE TABLE IF NOT EXISTS weather (
        weather_date DATE NOT NULL,
        city VARCHAR(100) NOT NULL,
        temp_c DECIMAL(5,2),
        humidity INT,
        description VARCHAR(255)
    )
    """
    with engine.begin() as conn:
        conn.execute(text(ddl))


def store_weather_to_db(weather_data, conn_string):
    """Store weather data into PostgreSQL."""
    engine = create_engine(conn_string, pool_pre_ping=True)
    ensure_weather_table(engine)

    try:
        df = pd.DataFrame([weather_data])
        df.to_sql("weather", engine, if_exists="append", index=False)
        print(f"✅ Weather data for {weather_data['city']} stored successfully in PostgreSQL.")
    finally:
        engine.dispose()


def main():
    """Main workflow: fetch weather and store in PostgreSQL."""
    weather = fetch_weather(API_KEY, CITY)
    store_weather_to_db(weather, PG_CONN_STRING)


if __name__ == "__main__":
    main()
