from datetime import datetime

from kerykeion import AstrologicalSubject


ASPECTS = {
    "Conjunction": 0,
    "Square": 90,
    "Trine": 120,
    "Opposition": 180,
}

ORB = 5 

def angular_distance(a:float, b:float) -> float:
    diff = abs(a - b)
    return min(diff, 360 - diff)

def find_aspect(natal_deg:float , transit_deg:float) :
    distance = angular_distance(natal_deg, transit_deg)
    for aspect_name, aspect_angle in ASPECTS.items():
        if abs(distance - aspect_angle) <= ORB:
            return aspect_name

    return None


def get_daily_transits(user_data:dict , geo_data:dict):
    try:
        birth_year, birth_month, birth_day = map(
    int,
    user_data["date"].split("-")
)
        birth_hour,birth_minute = user_data["time"].split(":")

        natal = AstrologicalSubject(
            name=user_data["name"],
            year=birth_year,
            month=birth_month,
            day=birth_day,
            hour=int(birth_hour),
            city=user_data["place"],
            minute=int(birth_minute),
            lat=geo_data["latitude"],
            lng=geo_data["longitude"],
            tz_str = geo_data["timezone"],
        )

        #current data

        now = datetime.now()

        transit =AstrologicalSubject(
            name ="Current Transit",
            year=now.year,
            month=now.month,
            day=now.day,
            hour=now.hour,
            minute=now.minute,
            city=user_data["place"],
            nation = "IN",
            lat=geo_data["latitude"],
            lng=geo_data["longitude"],
            tz_str = geo_data["timezone"],
        )

        planets = [
            "sun",
            "moon",
            "mercury",
            "venus",
            "mars",
            "jupiter",
            "saturn",
        ]

        major_transits = []

        for transit_planet_name in planets:
            transit_planet = getattr(transit, transit_planet_name)

            for natal_planet_name in planets:
                natal_planet = getattr(natal, natal_planet_name)

                aspect = find_aspect(
                    natal_planet.abs_pos,
                    transit_planet.abs_pos,
                )

                if aspect:
                    major_transits.append(
                        {
                            "transit_planet": transit_planet_name.title(),
                            "natal_planet": natal_planet_name.title(),
                            "aspect": aspect,
                        }
                    )
        return {
            "success": True,
            "error": None,
            "data" : {
                "date": now.strftime("%d-%m-%Y"),
                "major_transits": major_transits,
            },
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "data": None,
        }





