# 🌤️ Python Weather App

A clean, real-time desktop weather application built with **Python**, **PyQt5**, and the **OpenWeatherMap API**. Enter any city name to instantly fetch live weather data — temperature, feels-like temperature, humidity, wind speed, pressure, and local time — all displayed in a modern dark-gradient GUI.

---
## 📸 Preview

<p align="center">
  <img src="assets/preview1.png" width="320" alt="Weather Results" />
  &nbsp;&nbsp;&nbsp;
  <img src="assets/preview2.png" width="320" alt="Weather Results" />
</p>

> *Note: Take a screenshot of your running app (`Win + Shift + S`), save it as `assets/preview.png` in your project folder, and push it to GitHub so the image displays here.*

---

## ⬇️ Download for Windows (No Python Required)

Want to run the app directly without installing Python or dependencies?

👉 **[Download WeatherApp.exe (v1.0.0)](https://github.com/Iamabhi315/weather-app/releases/tag/v1.0.0)**

*(Note: On first launch, Windows SmartScreen may show a warning because the executable is unsigned. Click **More info → Run anyway** to launch.)*

---

## ✨ Features

- 🌡️ **Live Temperature** — Real-time temperature in °C
- 🤔 **Feels Like** — Apparent temperature display
- 💧 **Humidity, Wind & Pressure** — Detailed atmospheric metrics
- 🖼️ **Dynamic Weather Icons** — Fetched live from OpenWeatherMap
- 📝 **Weather Condition** — Clear descriptions (e.g., *"Broken clouds"*, *"Light rain"*)
- 🕒 **Live Local Clock** — Real-time date & time updated every second
- ⚡ **Non-Blocking UI** — Uses `QThread` background workers so the interface stays smooth during API calls
- 🖥️ **High-DPI Support** — Crisp scaling across modern Windows displays

---

## 🛠️ Tech Stack

| Component     | Technology                      |
|---------------|---------------------------------|
| Language      | Python 3.11+                    |
| GUI Framework | PyQt5                           |
| HTTP Client   | `requests`                      |
| Env Config    | `python-dotenv`                 |
| Packaging     | PyInstaller                     |
| Weather API   | OpenWeatherMap API (Free Tier)  |

---

## 🚀 Run from Source

### 1. Clone the Repository

```bash
git clone [https://github.com/Iamabhi315/weather-app.git](https://github.com/Iamabhi315/weather-app.git)
cd weather-app
```

### 2. Create a Virtual Environment & Install Dependencies

```bash
python -m venv venv
# On Windows:
venv\Scripts\activate

pip install -r requirements.txt
```

### 3. Get & Configure Your API Key

1. Sign up for a free account at [OpenWeatherMap](https://openweathermap.org/api) and copy your API key.
2. Create a `.env` file in the root directory of the project:

```env
OPENWEATHER_API_KEY=your_actual_api_key_here
```

> ⚠️ **Note:** Newly generated OpenWeatherMap API keys can take **10–15 minutes** to activate.

### 4. Run the Application

```bash
python app.py
```

---

## 📦 Build Standalone `.exe` (Optional)

To package the application into a single Windows executable using PyInstaller:

```bash
pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --name "WeatherApp" --add-data ".env;." app.py
```

The generated executable will be available at `dist/WeatherApp.exe`.

---

## 📁 Project Structure

```text
weather-app/
│
├── app.py               # Main PyQt5 application & API worker logic
├── requirements.txt     # Python dependencies
├── .gitignore           # Excludes .env, venv, and build artifacts
└── README.md            # Project documentation
```

---

## 🔮 Future Improvements

- [ ] 5-day / hourly weather forecast view
- [ ] Auto-detect location via IP geolocation
- [ ] Toggle between °C and °F units
- [ ] Save last searched city and search history
- [ ] Light / Dark theme switcher

---

## 🙋‍♂️ Author

**Abhishek Kumar** ([@Iamabhi315](https://github.com/Iamabhi315))  
Made with Python & PyQt5. Feel free to fork, star ⭐, and contribute!