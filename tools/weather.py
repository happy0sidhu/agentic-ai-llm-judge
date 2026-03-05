def weather(city):

    data = {
        "delhi": "35C sunny",
        "london": "15C cloudy",
        "tokyo": "20C rainy"
    }

    return data.get(city.lower(), "weather unavailable")