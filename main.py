import requests
from datetime import datetime
API_KEY = "92b2eddbd52bbd9dfff32735c8d62d73"

while True:

    city = input("\n🔍Enter city name: ")

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

    response = requests.get(url)

    data = response.json()

    if response.status_code == 200:
        temp = data["main"]["temp"]
        humidity = data["main"]["humidity"]
        wind_speed = data["wind"]["speed"]
        description = data["weather"][0]["description"]
        city_name = data["name"]
        feels_like = data["main"]["feels_like"]
        pressure = data["main"]["pressure"]
        visibility = data["visibility"]/1000
        weather_main = data["weather"][0]["main"]
        now = datetime.now()
        date = now.strftime("%Y-%m-%d")
        time = now.strftime("%I:%M %p")
        if weather_main == "Clear":
            emoji = "☀"
        elif weather_main == "Clouds":
            emoji = "☁"
        elif weather_main == "Rain":
            emoji = "🌧"
        elif weather_main == "Thunderstorm":
            emoji = "⛈"
        elif weather_main == "Snow":
            emoji = "❄"
        else:
            emoji = "🌫"
        print("\n==================================")
        print("         WEATHER REPORT")
        print("==================================")
        print("📍 City:", city_name)
        print("🌡 Temperature:", temp, "°C")
        print("💧 Humidity:", humidity, "%")
        print("💨 Wind Speed:", wind_speed, "m/s")
        print("☁ Condition:", description.title())
        print("🌡 Feels Like:", feels_like, "°C")
        print("🔽 Pressure:", pressure, "hPa")
        print("👁️ Visibility:", visibility, "km")
        print("📅 Date :", date)
        print("🕒 Time :", time)    
        print("==================================")
        with open("weather_history.txt", "a") as file:

            file.write("\n=================================\n")
            file.write(f"Date : {date}\n")
            file.write(f"Time : {time}\n")
            file.write(f"City : {city_name}\n")
            file.write(f"Weather : {description}\n")
            file.write(f"Temperature : {temp}°C\n")
            file.write(f"Humidity : {humidity}%\n")
            file.write(f"Wind Speed : {wind_speed} m/s\n")
        with open("weather_data.csv", "a") as file:
            file.write(f"{date},{time},{city_name},{temp},{humidity},{wind_speed},{description}\n")
    else:
        print("❌ Sorry!", city, "is not a valid city.")

    choice = input("\nSearch another city? (y/n): ")

    if choice.lower() != 'y':
        break

print("Thank you for using Weather App!")
