from flask import Flask, render_template_string, request
import requests

app = Flask(__name__)

HTML_CODE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>World Live Temperature - Check Weather of Any City</title>
    <meta name="description" content="Check live temperature, humidity, and wind speed of any city in the world instantly without login.">
    <meta name="robots" content="index, follow">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
        body {
            min-height: 100vh; display: flex; justify-content: center; align-items: center;
            background: linear-gradient(-45deg, #1e3c72, #2a5298, #00b4db, #0083b0);
            background-size: 400% 400%; animation: gradientBG 12s ease infinite; color: #fff; padding: 20px;
        }
        @keyframes gradientBG { 0% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } 100% { background-position: 0% 50%; } }
        .card {
            background: rgba(255, 255, 255, 0.15); backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.25); border-radius: 20px;
            padding: 35px 30px; width: 100%; max-width: 420px; text-align: center;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.25);
        }
        h1 { font-size: 24px; margin-bottom: 20px; font-weight: 600; }
        form { display: flex; gap: 10px; margin-bottom: 25px; }
        input { flex: 1; padding: 12px 15px; border: none; border-radius: 10px; outline: none; font-size: 16px; }
        button { padding: 12px 20px; border: none; border-radius: 10px; background: #ff9800; color: white; font-weight: bold; cursor: pointer; transition: 0.3s; }
        button:hover { background: #e68900; }
        .temp { font-size: 56px; font-weight: bold; margin: 10px 0; }
        .location { font-size: 20px; opacity: 0.9; }
        .details { display: flex; justify-content: space-around; margin-top: 25px; padding-top: 20px; border-top: 1px solid rgba(255, 255, 255, 0.2); }
        .error { background: rgba(255, 0, 0, 0.3); padding: 10px; border-radius: 8px; }
    </style>
</head>
<body>
    <main class="card">
        <h1>World Live Temperature</h1>
        <form method="POST" action="/">
            <input type="text" name="city" placeholder="Enter city (e.g. Tokyo, London)" required>
            <button type="submit">Search</button>
        </form>
        {% if weather %}
            <div class="location">{{ weather.city }}, {{ weather.country }}</div>
            <div class="temp">{{ weather.temp }}°C</div>
            <div class="details">
                <div><strong>Humidity</strong><p>{{ weather.humidity }}%</p></div>
                <div><strong>Wind Speed</strong><p>{{ weather.wind }} km/h</p></div>
            </div>
        {% else %}
            <p class="error">"{{ searched_city }}" nahi mila. Kisi aur shehar ka naam likhein.</p>
        {% endif %}
    </main>
</body>
</html>
"""

def get_weather_data(city):
    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=en&format=json"
        geo_res = requests.get(geo_url).json()
        if not geo_res.get("results"):
            return None
        location = geo_res["results"][0]
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={location['latitude']}&longitude={location['longitude']}&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
        current = requests.get(weather_url).json()["current"]
        return {
            "city": location["name"],
            "country": location.get("country", ""),
            "temp": current["temperature_2m"],
            "humidity": current["relative_humidity_2m"],
            "wind": current["wind_speed_10m"]
        }
    except Exception:
        return None

@app.route("/", methods=["GET", "POST"])
def home():
    city = "New Delhi"
    if request.method == "POST":
        user_city = request.form.get("city")
        if user_city:
            city = user_city
    weather = get_weather_data(city)
    return render_template_string(HTML_CODE, weather=weather, searched_city=city)

@app.route("/sitemap.xml")
def sitemap():
    xml = """<?xml version="1.0" encoding="UTF-8"?>
    <urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
        <url><loc>https://aapki-website-ka-naam.com/</loc><priority>1.0</priority></url>
    </urlset>"""
    return xml, 200, {'Content-Type': 'application/xml'}

@app.route("/robots.txt")
def robots():
    txt = "User-agent: *\nAllow: /\nSitemap: https://aapki-website-ka-naam.com/sitemap.xml"
    return txt, 200, {'Content-Type': 'text/plain'}

if __name__ == "__main__":
    app.run(debug=True)