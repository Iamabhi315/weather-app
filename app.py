import sys
import os
import requests
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv

from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QGridLayout, QLineEdit, QPushButton, QFrame, QGraphicsDropShadowEffect,
    QSizePolicy
)
from PyQt5.QtGui import QFont, QPixmap, QIcon, QColor
from PyQt5.QtCore import Qt, QTimer, QThread, pyqtSignal

# Enable High-DPI scaling before creating QApplication
QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

def get_base_path():
    if getattr(sys, "frozen", False):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))

load_dotenv(os.path.join(get_base_path(), ".env"))
API_KEY = os.getenv("OPENWEATHER_API_KEY")

if not API_KEY:
    raise ValueError("OPENWEATHER_API_KEY not found. Check your .env file.")


# ─────────────────────────────────────────────
# Background Worker Thread
# ─────────────────────────────────────────────
class WeatherWorker(QThread):
    result_ready = pyqtSignal(dict)
    error_occurred = pyqtSignal(str)

    def __init__(self, city: str):
        super().__init__()
        self.city = city

    def run(self):
        weather_url = "https://api.openweathermap.org/data/2.5/weather"
        params = {
            "q": self.city,
            "appid": API_KEY,
            "units": "metric"
        }

        try:
            with requests.Session() as session:
                response = session.get(weather_url, params=params, timeout=10)
                data = response.json()

                if response.status_code != 200:
                    api_msg = data.get("message", "Unable to fetch weather").capitalize()
                    self.error_occurred.emit(api_msg)
                    return

                icon_code = data["weather"][0]["icon"]
                icon_url = f"https://openweathermap.org/img/wn/{icon_code}@4x.png"
                icon_resp = session.get(icon_url, timeout=10)
                icon_data = icon_resp.content if icon_resp.status_code == 200 else b""

                tz_offset = timezone(timedelta(seconds=data.get("timezone", 0)))
                sunrise_dt = datetime.fromtimestamp(data["sys"]["sunrise"], tz=tz_offset)
                sunset_dt = datetime.fromtimestamp(data["sys"]["sunset"], tz=tz_offset)

                self.result_ready.emit({
                    "city":       data["name"],
                    "country":    data["sys"].get("country", ""),
                    "temp_c":     data["main"]["temp"],
                    "feels_c":    data["main"]["feels_like"],
                    "humidity":   data["main"]["humidity"],
                    "pressure":   data["main"]["pressure"],
                    "wind_ms":    data["wind"]["speed"],
                    "desc":       data["weather"][0]["description"].title(),
                    "sunrise":    sunrise_dt.strftime("%I:%M %p"),
                    "sunset":     sunset_dt.strftime("%I:%M %p"),
                    "icon_data":  icon_data,
                })

        except requests.exceptions.ConnectionError:
            self.error_occurred.emit("No internet connection.")
        except requests.exceptions.Timeout:
            self.error_occurred.emit("Request timed out. Try again.")
        except requests.exceptions.RequestException as e:
            self.error_occurred.emit(f"Network error: {e}")
        except (KeyError, ValueError) as e:
            self.error_occurred.emit(f"Invalid data received: {e}")


# ─────────────────────────────────────────────
# Main Weather Application Window
# ─────────────────────────────────────────────
class WeatherApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Weather Forecast")
        if os.path.exists("weather_icon.png"):
            self.setWindowIcon(QIcon("weather_icon.png"))

        # Wider default size to prevent text clipping on Windows DPI scaling
        self.setMinimumSize(460, 720)
        self.resize(480, 750)

        self.worker = None
        self.current_data = None
        self.is_celsius = True

        self.apply_styles()
        self.setup_ui()

    def apply_styles(self):
        self.setStyleSheet("""
            QWidget#MainWindow {
                background-color: qlineargradient(
                    spread:pad, x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0B132B, stop:0.5 #1C2541, stop:1 #3A506B
                );
                font-family: 'Segoe UI', sans-serif;
                color: #FFFFFF;
            }
            QFrame#GlassCard {
                background-color: rgba(255, 255, 255, 0.08);
                border: 1px solid rgba(255, 255, 255, 0.16);
                border-radius: 18px;
            }
            QFrame#MetricTile {
                background-color: rgba(255, 255, 255, 0.06);
                border: 1px solid rgba(255, 255, 255, 0.10);
                border-radius: 14px;
            }
            QLineEdit {
                padding: 10px 14px;
                font-size: 14px;
                border-radius: 12px;
                border: 1px solid rgba(255, 255, 255, 0.25);
                background-color: rgba(255, 255, 255, 0.10);
                color: #FFFFFF;
                selection-background-color: #5BC0BE;
            }
            QLineEdit:focus {
                border: 1.5px solid #5BC0BE;
                background-color: rgba(255, 255, 255, 0.15);
            }
            QPushButton#SearchBtn {
                background-color: #5BC0BE;
                color: #0B132B;
                padding: 10px 18px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 12px;
                border: none;
            }
            QPushButton#SearchBtn:hover {
                background-color: #6FFFE9;
            }
            QPushButton#SearchBtn:disabled {
                background-color: rgba(255, 255, 255, 0.25);
                color: rgba(255, 255, 255, 0.5);
            }
            QPushButton#UnitBtn {
                background-color: rgba(255, 255, 255, 0.12);
                color: #FFFFFF;
                padding: 5px 10px;
                font-size: 12px;
                font-weight: bold;
                border-radius: 8px;
                border: 1px solid rgba(255, 255, 255, 0.2);
            }
            QPushButton#UnitBtn:hover {
                background-color: rgba(255, 255, 255, 0.22);
            }
            QLabel {
                background: transparent;
                color: #FFFFFF;
            }
        """)

    def setup_ui(self):
        self.setObjectName("MainWindow")
        root = QVBoxLayout(self)
        root.setSpacing(14)
        root.setContentsMargins(20, 18, 20, 20)

        # ── Top Bar: Live Clock & Unit Toggle ──
        top_bar = QHBoxLayout()
        self.datetime_label = QLabel()
        self.datetime_label.setFont(QFont("Segoe UI", 9))
        self.datetime_label.setStyleSheet("color: rgba(255, 255, 255, 0.75);")

        self.unit_btn = QPushButton("°C | °F")
        self.unit_btn.setObjectName("UnitBtn")
        self.unit_btn.setCursor(Qt.PointingHandCursor)
        self.unit_btn.clicked.connect(self.toggle_unit)

        top_bar.addWidget(self.datetime_label)
        top_bar.addStretch()
        top_bar.addWidget(self.unit_btn)
        root.addLayout(top_bar)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_datetime)
        self.timer.start(1000)
        self.update_datetime()

        # ── Search Row ──
        search_row = QHBoxLayout()
        search_row.setSpacing(10)

        self.city_input = QLineEdit()
        self.city_input.setPlaceholderText("Search city (e.g., Delhi, Tokyo)...")
        self.city_input.returnPressed.connect(self.get_weather)

        self.search_btn = QPushButton("Search")
        self.search_btn.setObjectName("SearchBtn")
        self.search_btn.setCursor(Qt.PointingHandCursor)
        self.search_btn.clicked.connect(self.get_weather)

        search_row.addWidget(self.city_input, stretch=1)
        search_row.addWidget(self.search_btn)
        root.addLayout(search_row)

        # ── Status / Error Banner ──
        self.status_label = QLabel("Enter a city name to view live weather.")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setWordWrap(True)
        self.status_label.setFont(QFont("Segoe UI", 10))
        self.status_label.setStyleSheet("color: #A9D6E5;")
        root.addWidget(self.status_label)

        # ── Hero Weather Card ──
        self.hero_card = QFrame()
        self.hero_card.setObjectName("GlassCard")
        self.add_shadow(self.hero_card)

        hero_layout = QVBoxLayout(self.hero_card)
        hero_layout.setContentsMargins(18, 18, 18, 18)
        hero_layout.setSpacing(8)

        self.location_label = QLabel("—")
        self.location_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.location_label.setAlignment(Qt.AlignCenter)

        # Side-by-side Icon + Temperature row so they never overlap
        temp_row = QHBoxLayout()
        temp_row.setSpacing(8)
        temp_row.setAlignment(Qt.AlignCenter)

        self.icon_label = QLabel()
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.icon_label.setFixedSize(84, 84)

        self.temp_label = QLabel("--°")
        self.temp_label.setFont(QFont("Segoe UI", 34, QFont.Bold))
        self.temp_label.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        self.temp_label.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)

        temp_row.addWidget(self.icon_label)
        temp_row.addWidget(self.temp_label)

        self.desc_label = QLabel("Waiting for search")
        self.desc_label.setFont(QFont("Segoe UI", 12, QFont.DemiBold))
        self.desc_label.setAlignment(Qt.AlignCenter)
        self.desc_label.setStyleSheet("color: #6FFFE9;")

        hero_layout.addWidget(self.location_label)
        hero_layout.addLayout(temp_row)
        hero_layout.addWidget(self.desc_label)
        root.addWidget(self.hero_card)

        # ── 2x2 Metrics Grid ──
        metrics_grid = QGridLayout()
        metrics_grid.setSpacing(10)

        self.feels_tile, self.feels_val = self.create_metric_tile("FEELS LIKE", "--")
        self.humidity_tile, self.humidity_val = self.create_metric_tile("HUMIDITY", "--")
        self.wind_tile, self.wind_val = self.create_metric_tile("WIND SPEED", "--")
        self.pressure_tile, self.pressure_val = self.create_metric_tile("PRESSURE", "--")

        metrics_grid.addWidget(self.feels_tile, 0, 0)
        metrics_grid.addWidget(self.humidity_tile, 0, 1)
        metrics_grid.addWidget(self.wind_tile, 1, 0)
        metrics_grid.addWidget(self.pressure_tile, 1, 1)
        root.addLayout(metrics_grid)

        # ── Sunrise / Sunset Card ──
        sun_card = QFrame()
        sun_card.setObjectName("GlassCard")
        sun_layout = QHBoxLayout(sun_card)
        sun_layout.setContentsMargins(16, 12, 16, 12)
        sun_layout.setSpacing(10)

        self.sunrise_label = QLabel("🌅 Sunrise: --:--")
        self.sunrise_label.setFont(QFont("Segoe UI", 9, QFont.DemiBold))
        self.sunrise_label.setAlignment(Qt.AlignCenter)

        self.sunset_label = QLabel("🌇 Sunset: --:--")
        self.sunset_label.setFont(QFont("Segoe UI", 9, QFont.DemiBold))
        self.sunset_label.setAlignment(Qt.AlignCenter)

        sun_layout.addWidget(self.sunrise_label, stretch=1)
        sun_layout.addWidget(self.sunset_label, stretch=1)
        root.addWidget(sun_card)

        root.addStretch()

    def create_metric_tile(self, title: str, initial_val: str):
        tile = QFrame()
        tile.setObjectName("MetricTile")
        layout = QVBoxLayout(tile)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(4)

        title_lbl = QLabel(title)
        title_lbl.setFont(QFont("Segoe UI", 8, QFont.Bold))
        title_lbl.setStyleSheet("color: rgba(255, 255, 255, 0.65); letter-spacing: 0.8px;")

        val_lbl = QLabel(initial_val)
        val_lbl.setFont(QFont("Segoe UI", 13, QFont.Bold))

        layout.addWidget(title_lbl)
        layout.addWidget(val_lbl)
        return tile, val_lbl

    def add_shadow(self, widget: QWidget):
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(25)
        shadow.setXOffset(0)
        shadow.setYOffset(8)
        shadow.setColor(QColor(0, 0, 0, 90))
        widget.setGraphicsEffect(shadow)

    # ── Helpers ──────────────────────────────

    def update_datetime(self):
        now = datetime.now().strftime("%a, %b %d • %I:%M:%S %p")
        self.datetime_label.setText(now)

    def format_temp(self, temp_c: float) -> str:
        if self.is_celsius:
            return f"{temp_c:.1f}°C"
        temp_f = (temp_c * 9 / 5) + 32
        return f"{temp_f:.1f}°F"

    def toggle_unit(self):
        self.is_celsius = not self.is_celsius
        if self.current_data:
            self.render_weather_data()

    def set_ui_loading(self, loading: bool):
        self.search_btn.setEnabled(not loading)
        self.city_input.setEnabled(not loading)
        if loading:
            self.search_btn.setText("...")
            self.status_label.setStyleSheet("color: #A9D6E5;")
            self.status_label.setText("Fetching live weather data...")
        else:
            self.search_btn.setText("Search")

    # ── Weather Fetch & Render ───────────────

    def get_weather(self):
        city = self.city_input.text().strip()
        if not city:
            self.status_label.setStyleSheet("color: #FF6B6B;")
            self.status_label.setText("Please enter a city name first.")
            return

        self.set_ui_loading(True)

        self.worker = WeatherWorker(city)
        self.worker.result_ready.connect(self.on_weather_received)
        self.worker.error_occurred.connect(self.on_error)
        self.worker.finished.connect(self.worker.deleteLater)
        self.worker.start()

    def on_weather_received(self, data: dict):
        self.set_ui_loading(False)
        self.current_data = data
        self.status_label.setStyleSheet("color: #6FFFE9;")
        self.status_label.setText("Updated just now")
        self.render_weather_data()

    def render_weather_data(self):
        data = self.current_data
        if not data:
            return

        loc = f"{data['city']}, {data['country']}" if data["country"] else data["city"]
        self.location_label.setText(loc)
        self.temp_label.setText(self.format_temp(data["temp_c"]))
        self.desc_label.setText(data["desc"])

        self.feels_val.setText(self.format_temp(data["feels_c"]))
        self.humidity_val.setText(f"{data['humidity']}%")
        self.wind_val.setText(f"{data['wind_ms']} m/s")
        self.pressure_val.setText(f"{data['pressure']} hPa")

        self.sunrise_label.setText(f"🌅 Sunrise: {data['sunrise']}")
        self.sunset_label.setText(f"🌇 Sunset: {data['sunset']}")

        if data["icon_data"]:
            pixmap = QPixmap()
            pixmap.loadFromData(data["icon_data"])
            scaled = pixmap.scaled(84, 84, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.icon_label.setPixmap(scaled)

    def on_error(self, message: str):
        self.set_ui_loading(False)
        self.status_label.setStyleSheet("color: #FF6B6B;")
        self.status_label.setText(f"⚠ {message}")


# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = WeatherApp()
    window.show()
    sys.exit(app.exec_())