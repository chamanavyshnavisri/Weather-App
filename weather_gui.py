import tkinter as tk
from tkinter import messagebox, ttk
import requests
from datetime import datetime, timedelta, timezone
from PIL import Image, ImageTk
from io import BytesIO
import pytz
from config import API_KEY

# Store PhotoImage references
photo_refs = []

# Theme colors
THEMES = {
    "light": {
        "bg": "#f0f0f0",
        "fg": "#000000",
        "card_bg": "#ffffff",
        "text_color": "#333333",
        "button_bg": "#4CAF50",
        "input_bg": "#ffffff",
        "border_color": "#e0e0e0"
    },
    "dark": {
        "bg": "#1e1e1e",
        "fg": "#ffffff",
        "card_bg": "#2d2d2d",
        "text_color": "#e0e0e0",
        "button_bg": "#5cb85c",
        "input_bg": "#3d3d3d",
        "border_color": "#444444"
    }
}

current_theme = "light"

def get_theme_color(color_key):
    """Get color based on current theme"""
    return THEMES[current_theme][color_key]

def toggle_theme():
    """Toggle between light and dark mode"""
    global current_theme
    current_theme = "dark" if current_theme == "light" else "light"
    theme_button.config(text=f"🌙 Dark" if current_theme == "light" else "☀️ Light")
    apply_theme()

def apply_theme():
    """Apply current theme to all widgets"""
    try:
        root.config(bg=get_theme_color("bg"))
        subtitle_label.config(bg=get_theme_color("bg"), fg=get_theme_color("text_color"))
        main_frame.config(bg=get_theme_color("card_bg"))
        title_label.config(bg=get_theme_color("card_bg"), fg=get_theme_color("text_color"))
        city_label.config(bg=get_theme_color("card_bg"), fg=get_theme_color("text_color"))
        city_entry.config(bg=get_theme_color("input_bg"), fg=get_theme_color("text_color"))
        button_frame.config(bg=get_theme_color("card_bg"))
        result_card.config(bg=get_theme_color("card_bg"))
        inner_card.config(bg=get_theme_color("card_bg"))
        result_label.config(bg=get_theme_color("card_bg"), fg=get_theme_color("text_color"))
        separator.config(bg=get_theme_color("border_color"))
        footer_label.config(bg=get_theme_color("bg"), fg=get_theme_color("text_color"))
        datetime_label.config(bg=get_theme_color("bg"), fg=get_theme_color("text_color"))
    except Exception as e:
        print(f"Error applying theme: {e}")

def fetch_5day_forecast(city_name):
    """Fetch 5-day forecast and display in a new window"""
    try:
        url = f"https://api.openweathermap.org/data/2.5/forecast?q={city_name}&appid={API_KEY}&units=metric"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if response.status_code == 200:
            # Create forecast window
            forecast_window = tk.Toplevel(root)
            forecast_window.title(f"5-Day Forecast - {city_name}")
            forecast_window.geometry("700x500")
            forecast_window.config(bg=get_theme_color("bg"))
            
            # Create frame for forecast
            forecast_frame = tk.Frame(forecast_window, bg=get_theme_color("card_bg"))
            forecast_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            forecast_title = tk.Label(
                forecast_frame,
                text=f"5-Day Weather Forecast",
                font=("Arial", 16, "bold"),
                bg=get_theme_color("card_bg"),
                fg=get_theme_color("text_color")
            )
            forecast_title.pack(pady=10)
            
            # Extract forecast data
            forecasts = []
            for item in data['list'][::8]:  # Get one forecast per day
                date = datetime.fromtimestamp(item['dt']).strftime("%a, %b %d")
                temp_max = item['main']['temp_max']
                temp_min = item['main']['temp_min']
                condition = item['weather'][0]['main']
                forecasts.append((date, temp_max, temp_min, condition))
            
            # Display forecast cards
            for date, temp_max, temp_min, condition in forecasts[:5]:
                day_frame = tk.Frame(forecast_frame, bg=get_theme_color("border_color"), relief=tk.RAISED, bd=1)
                day_frame.pack(fill=tk.X, pady=8, padx=10)
                
                day_info = tk.Label(
                    day_frame,
                    text=f"{date}  |  {condition}  |  High: {temp_max}°C  Low: {temp_min}°C",
                    font=("Arial", 11),
                    bg=get_theme_color("border_color"),
                    fg=get_theme_color("text_color"),
                    padx=10,
                    pady=8
                )
                day_info.pack(fill=tk.X)
        else:
            messagebox.showerror("Error", "Could not fetch forecast data")
    except Exception as e:
        messagebox.showerror("Error", f"Error fetching forecast: {str(e)}")

def update_datetime():
    """Update current date and time display"""
    now = datetime.now()
    datetime_str = now.strftime("%A, %B %d, %Y | %I:%M:%S %p")
    datetime_label.config(text=f"📅 {datetime_str}")
    root.after(1000, update_datetime)  # Update every second

def load_background_image():
    """Load and set background image for the app"""
    try:
        # Download a nice weather-themed background image
        bg_url = "https://images.unsplash.com/photo-1559827260-dc66d52bef19?w=600&h=700&fit=crop"
        response = requests.get(bg_url, timeout=5)
        
        if response.status_code == 200:
            # Convert image data to PIL Image
            image_data = BytesIO(response.content)
            image = Image.open(image_data)
            
            # Resize to window size
            image = image.resize((600, 700), Image.Resampling.LANCZOS)
            
            # Convert to PhotoImage
            bg_photo = ImageTk.PhotoImage(image)
            photo_refs.append(bg_photo)  # Keep a reference
            
            return bg_photo
    except Exception as e:
        print(f"Error loading background: {e}")
    
    return None

def download_and_display_weather_icon(icon_code, weather_emoji):
    """Download and display weather icon from OpenWeatherMap"""
    try:
        # Display emoji first as large text
        icon_label.config(text=weather_emoji, font=("Arial", 60), fg="#4CAF50")
        
        # Try to download the icon from OpenWeatherMap
        icon_url = f"https://openweathermap.org/img/wn/{icon_code}@2x.png"
        response = requests.get(icon_url, timeout=5)
        
        if response.status_code == 200:
            # Convert image data to PIL Image
            image_data = BytesIO(response.content)
            image = Image.open(image_data)
            
            # Resize image
            image = image.resize((80, 80), Image.Resampling.LANCZOS)
            
            # Convert to PhotoImage
            photo_image = ImageTk.PhotoImage(image)
            photo_refs.append(photo_image)  # Keep a reference
            
            # Display both emoji and icon together
            display_text = f"{weather_emoji}"
            icon_label.config(text=display_text, font=("Arial", 60), fg="#4CAF50", image='')
            icon_label.image = None
        else:
            icon_label.config(text=weather_emoji, font=("Arial", 60), fg="#4CAF50", image='')
    except Exception as e:
        print(f"Error loading icon: {e}")
        icon_label.config(text=weather_emoji, font=("Arial", 60), fg="#4CAF50", image='')

def get_city_timezone_time(timezone_offset):
    """Get the current time in the city based on timezone offset"""
    try:
        utc_time = datetime.utcnow()
        city_time = utc_time + timedelta(seconds=timezone_offset)
        return city_time
    except:
        return datetime.now()

def display_weather_graphs_and_images(city_name, temp, feels_like, humidity, wind_speed, pressure, visibility):
    """Display weather data with graphs and images in a new window"""
    try:
        # Create a new window for details
        details_window = tk.Toplevel(root)
        details_window.title(f"Weather Details - {city_name}")
        details_window.geometry("700x600")
        details_window.config(bg=get_theme_color("bg"))
        
        # Main frame
        details_frame = tk.Frame(details_window, bg=get_theme_color("card_bg"))
        details_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title = tk.Label(
            details_frame,
            text=f"📊 Weather Analysis - {city_name}",
            font=("Arial", 16, "bold"),
            bg=get_theme_color("card_bg"),
            fg=get_theme_color("text_color")
        )
        title.pack(pady=10)
        
        # Create a detailed stats display
        stats_text = f"""
╔════════════════════════════════════════╗
║         WEATHER STATISTICS             ║
╚════════════════════════════════════════╝

🌡️  Current Temperature:    {temp}°C
🤔  Feels Like:             {feels_like}°C
💧  Humidity Level:         {humidity}%
💨  Wind Speed:             {wind_speed} m/s
🔽  Atmospheric Pressure:   {pressure} hPa
👁️  Visibility:             {visibility:.1f} km

╔════════════════════════════════════════╗
║           WEATHER INDEX                ║
╚════════════════════════════════════════╝

Comfort Level: {'Excellent' if feels_like > 20 and feels_like < 25 else 'Good' if feels_like > 15 and feels_like < 30 else 'Moderate' if feels_like > 10 and feels_like < 35 else 'Extreme'}
Wind Level: {'Calm' if wind_speed < 5 else 'Light' if wind_speed < 10 else 'Moderate' if wind_speed < 15 else 'Strong' if wind_speed < 20 else 'Very Strong'}
Humidity: {'Dry' if humidity < 30 else 'Comfortable' if humidity < 60 else 'Humid' if humidity < 80 else 'Very Humid'}
Visibility: {'Excellent' if visibility > 10 else 'Good' if visibility > 5 else 'Moderate' if visibility > 2 else 'Poor'}
        """
        
        stats_label = tk.Label(
            details_frame,
            text=stats_text,
            font=("Courier", 10),
            bg=get_theme_color("card_bg"),
            fg=get_theme_color("text_color"),
            justify=tk.LEFT,
            padx=15,
            pady=10
        )
        stats_label.pack(fill=tk.BOTH, expand=True)
        
    except Exception as e:
        messagebox.showerror("Error", f"Error displaying details: {str(e)}")

def fetch_weather():
    city = city_entry.get().strip()
    
    if not city:
        messagebox.showwarning(
            "⚠️ Input Required",
            "Please enter a city name to search for weather information.\n\n"
            "Example: London, New York, Tokyo, etc."
        )
        return
    
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if response.status_code == 200:
            # Extract data
            temp = data["main"]["temp"]
            humidity = data["main"]["humidity"]
            wind_speed = data["wind"]["speed"]
            description = data["weather"][0]["description"]
            city_name = data["name"]
            feels_like = data["main"]["feels_like"]
            pressure = data["main"]["pressure"]
            visibility = data["visibility"] / 1000
            weather_main = data["weather"][0]["main"]
            country = data["sys"]["country"]
            icon_code = data["weather"][0]["icon"]
            timezone_offset = data.get("timezone", 0)  # Get timezone offset in seconds
            
            # Get emoji based on weather
            emoji_map = {
                "Clear": "☀️",
                "Clouds": "☁️",
                "Rain": "🌧️",
                "Thunderstorm": "⛈️",
                "Snow": "❄️",
                "Drizzle": "🌦️",
                "Mist": "🌫️",
                "Smoke": "💨",
                "Haze": "🌫️",
                "Dust": "🌪️",
                "Fog": "🌫️",
                "Sand": "🌪️",
                "Ash": "🌋",
                "Squall": "💨",
                "Tornado": "🌪️"
            }
            emoji = emoji_map.get(weather_main, "🌡️")
            
            # Download and display weather icon with emoji
            download_and_display_weather_icon(icon_code, emoji)
            
            # Get city time using timezone offset
            city_time = get_city_timezone_time(timezone_offset)
            city_date_str = city_time.strftime("%A, %B %d, %Y")
            city_time_str = city_time.strftime("%I:%M:%S %p")
            
            # Update result display with larger emoji
            result_text = f"""
{emoji}  WEATHER REPORT  {emoji}

📍 {city_name}, {country}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🕐 Local Time:  {city_time_str}
📅 Local Date:  {city_date_str}

🌡️  Temperature: {temp}°C
🤔  Feels Like: {feels_like}°C
💧  Humidity: {humidity}%
💨  Wind Speed: {wind_speed} m/s
☁️  Condition: {description.title()}
🔽  Pressure: {pressure} hPa
👁️  Visibility: {visibility:.1f} km
            """
            
            result_label.config(text=result_text)
            
            # Add button to show detailed analysis
            if not hasattr(fetch_weather, 'details_button_created'):
                details_btn = tk.Button(
                    button_frame,
                    text="📊 Details",
                    command=lambda: display_weather_graphs_and_images(
                        city_name, temp, feels_like, humidity, wind_speed, pressure, visibility
                    ),
                    font=("Arial", 10, "bold"),
                    bg="#FF6F00",
                    fg="white",
                    relief=tk.FLAT,
                    padx=12,
                    pady=5,
                    cursor="hand2"
                )
                details_btn.pack(side=tk.LEFT, padx=3, pady=10, expand=True)
                fetch_weather.details_button_created = True
            
        elif response.status_code == 404:
            messagebox.showerror(
                "❌ City Not Found",
                f"Sorry! '{city}' is not a valid city.\n\n"
                "Please check the spelling and try again.\n"
                "Use standard city names (e.g., London, Paris, Tokyo)"
            )
            result_label.config(text="Enter a city name and click Search to view weather information.")
            icon_label.config(text="", image='')
        elif response.status_code == 401:
            messagebox.showerror(
                "❌ Authentication Error",
                "API Key is invalid or expired.\n"
                "Please contact support."
            )
        else:
            messagebox.showerror(
                "❌ Error",
                f"Unable to fetch weather data.\n"
                f"Status Code: {response.status_code}\n\n"
                f"Please try again later."
            )
            result_label.config(text="Enter a city name and click Search to view weather information.")
            icon_label.config(text="", image='')
    
    except requests.exceptions.Timeout:
        messagebox.showerror(
            "⏱️ Request Timeout",
            "The request took too long to complete.\n\n"
            "Please check your internet connection and try again."
        )
    except requests.exceptions.ConnectionError:
        messagebox.showerror(
            "🌐 Connection Error",
            "Unable to connect to the weather service.\n\n"
            "Please check your internet connection and try again."
        )
    except ValueError as e:
        messagebox.showerror(
            "❌ Data Error",
            f"The server returned invalid data.\n\n{str(e)}"
        )
    except KeyError:
        messagebox.showerror(
            "❌ Data Format Error",
            "The weather data format is unexpected.\n\n"
            "Please try again later."
        )
    except Exception as e:
        messagebox.showerror(
            "❌ Unexpected Error",
            f"An unexpected error occurred:\n\n{str(e)}\n\n"
            "Please try again or contact support."
        )


def clear_fields():
    city_entry.delete(0, tk.END)
    result_label.config(text="Enter a city name and click Search to view weather information.")
    icon_label.config(text="", image='')


# Create main window
root = tk.Tk()
root.title("Weather App 🌤️")
root.geometry("650x800")
root.config(bg=get_theme_color("bg"))

# Load and set background image
bg_image = load_background_image()
if bg_image:
    bg_label = tk.Label(root, image=bg_image)
    bg_label.image = bg_image
    bg_label.place(x=0, y=0, relwidth=1, relheight=1)
    bg_label.lower()  # Send to back
else:
    bg_label = None

# Configure style
root.option_add("*Font", "Arial")

# Top Control Bar
top_bar = tk.Frame(root, bg=get_theme_color("bg"))
top_bar.pack(fill=tk.X, padx=10, pady=(10, 0))

# Current DateTime Display
datetime_label = tk.Label(
    top_bar,
    text="",
    font=("Arial", 9),
    bg=get_theme_color("bg"),
    fg=get_theme_color("text_color")
)
datetime_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

# Theme Toggle Button
theme_button = tk.Button(
    top_bar,
    text="🌙 Dark",
    command=toggle_theme,
    font=("Arial", 9, "bold"),
    bg=get_theme_color("button_bg"),
    fg="white",
    relief=tk.FLAT,
    padx=10,
    pady=2,
    cursor="hand2"
)
theme_button.pack(side=tk.RIGHT, padx=5)

# Subtitle
subtitle_label = tk.Label(
    root,
    text="Get weather information for any city",
    font=("Arial", 10),
    bg=get_theme_color("bg"),
    fg=get_theme_color("text_color")
)
subtitle_label.pack(pady=10)

# Main Frame - Contains all controls
main_frame = tk.Frame(root, bg=get_theme_color("card_bg"), relief=tk.RAISED, bd=1)
main_frame.pack(pady=15, padx=15, fill=tk.BOTH, expand=True)

# Title (inside main_frame)
title_label = tk.Label(
    main_frame,
    text="WEATHER APP",
    font=("Arial", 20, "bold"),
    bg=get_theme_color("card_bg"),
    fg="#1f3a70"
)
title_label.pack(pady=(15, 10))

# City Label
city_label = tk.Label(
    main_frame, 
    text="Enter City Name:", 
    font=("Arial", 11, "bold"),
    bg=get_theme_color("card_bg"),
    fg=get_theme_color("text_color")
)
city_label.pack(pady=(10, 8))

# Input Box
city_entry = tk.Entry(
    main_frame, 
    width=30, 
    font=("Arial", 12),
    relief=tk.SOLID,
    bd=1,
    fg=get_theme_color("text_color"),
    bg=get_theme_color("input_bg")
)
city_entry.pack(pady=10, ipady=8)
city_entry.bind("<Return>", lambda event: fetch_weather())

# Button Frame (inside main_frame)
button_frame = tk.Frame(main_frame, bg=get_theme_color("card_bg"))
button_frame.pack(pady=15, fill=tk.X, padx=10)

# Search Button
search_button = tk.Button(
    button_frame,
    text="Search",
    bg=get_theme_color("button_bg"),
    fg="white",
    font=("Arial", 11, "bold"),
    padx=25,
    pady=7,
    relief=tk.FLAT,
    command=fetch_weather,
    cursor="hand2"
)
search_button.pack(side=tk.LEFT, padx=6, pady=10, expand=True)

# Clear Button
clear_button = tk.Button(
    button_frame,
    text="Clear",
    command=clear_fields,
    font=("Arial", 11, "bold"),
    bg="#ff9800",
    fg="white",
    relief=tk.FLAT,
    padx=25,
    pady=7,
    cursor="hand2"
)
clear_button.pack(side=tk.LEFT, padx=6, pady=10, expand=True)

# 5-Day Forecast Button (with linked city)
def show_forecast():
    city = city_entry.get().strip()
    if not city:
        messagebox.showwarning("⚠️ Input Required", "Please enter a city name first!")
    else:
        fetch_5day_forecast(city)

forecast_button = tk.Button(
    button_frame,
    text="📅 Forecast",
    command=show_forecast,
    font=("Arial", 11, "bold"),
    bg="#2196F3",
    fg="white",
    relief=tk.FLAT,
    padx=15,
    pady=7,
    cursor="hand2"
)
forecast_button.pack(side=tk.LEFT, padx=6, pady=10, expand=True)

# Weather Icon Display
icon_label = tk.Label(
    main_frame,
    text="",
    bg=get_theme_color("card_bg"),
    padx=20,
    pady=15,
    font=("Arial", 60)
)
icon_label.pack(pady=10)

# Separator Line
separator = tk.Frame(main_frame, height=1, bg=get_theme_color("border_color"))
separator.pack(fill=tk.X, pady=10, padx=10)

# Result Card Frame
result_card = tk.Frame(main_frame, bg=get_theme_color("card_bg"), relief=tk.FLAT, bd=0)
result_card.pack(pady=15, padx=10, fill=tk.BOTH, expand=True)

# Inner white card
inner_card = tk.Frame(result_card, bg=get_theme_color("card_bg"), relief=tk.RAISED, bd=1)
inner_card.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

# Result Display (inside the card)
result_label = tk.Label(
    inner_card,
    text="Enter a city name and click Search to view weather information.",
    font=("Arial", 12),
    bg=get_theme_color("card_bg"),
    justify="left",
    wraplength=460,
    padx=20,
    pady=20,
    fg=get_theme_color("text_color")
)
result_label.pack(fill=tk.BOTH, expand=True)

# Footer
footer_label = tk.Label(
    root,
    text="Powered by OpenWeatherMap API",
    font=("Arial", 8),
    bg=get_theme_color("bg"),
    fg=get_theme_color("text_color")
)
footer_label.pack(pady=12)

# Start datetime update
update_datetime()

root.mainloop()
