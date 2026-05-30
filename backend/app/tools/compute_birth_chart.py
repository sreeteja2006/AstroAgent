from kerykeion import AstrologicalSubject
from geopy.geocoders import Nominatim
from timezonefinder import TimezoneFinder

SIGN_MAP = {
    "Ari": "Aries",
    "Tau": "Taurus",
    "Gem": "Gemini",
    "Can": "Cancer",
    "Leo": "Leo",
    "Vir": "Virgo",
    "Lib": "Libra",
    "Sco": "Scorpio",
    "Sag": "Sagittarius",
    "Cap": "Capricorn",
    "Aqu": "Aquarius",
    "Pis": "Pisces"
}


def normalize_sign(sign: str) -> str:
    return SIGN_MAP.get(sign, sign)



def compute_birth_chart(user_data: dict,geo_data: dict):

    year, month, day = map(int, user_data["date"].split("-"))
    hour, minute = map(int, user_data["time"].split(":"))
    lat = geo_data["latitude"]
    lng = geo_data["longitude"]
    timezone = geo_data["timezone"]

    subject = AstrologicalSubject(
        name=user_data["name"],
        year=year,
        month=month,
        day=day,
        hour=hour,
        minute=minute,
        city=user_data.get("place", "Unknown"),
        lat=lat,
        lng=lng,
        tz_str=timezone
    )
    chart = {
        "sun": {
            "sign": normalize_sign(subject.sun.sign),
            "house": subject.sun.house
        },
        "moon": {
            "sign": normalize_sign(subject.moon.sign),
            "house": subject.moon.house
        },
        "ascendant": normalize_sign(subject.first_house.sign),
        "latitude": lat,
        "longitude": lng,
        "timezone": timezone
    }

    return {
        "success": True,
        "error": None,
        "data": chart
    }

