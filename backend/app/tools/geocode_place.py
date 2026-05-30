from geopy.geocoders import Nominatim
from timezonefinder import TimezoneFinder


def geocode_place(place: str) -> dict:
    """
    Convert place name into latitude, longitude, and timezone.
    """

    geolocator = Nominatim(user_agent="astro-agent")

    location = geolocator.geocode(place)

    if location is None:
        return {
            "success": False,
            "error": "Invalid place name",
            "data": None
        }

    lat = location.latitude
    lng = location.longitude

    tf = TimezoneFinder()

    timezone = tf.timezone_at(lat=lat, lng=lng)

    return {
        "success": True,
        "error": None,
        "data": {
            "place": place,
            "latitude": lat,
            "longitude": lng,
            "timezone": timezone
        }
    }
