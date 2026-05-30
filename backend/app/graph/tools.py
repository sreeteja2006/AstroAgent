from langchain_core.tools import tool

from ..tools.compute_birth_chart import compute_birth_chart
from ..tools.get_daily_transits import get_daily_transits
from ..tools.geocode_place import geocode_place
from ..tools.knowledge_lookup import knowledge_lookup


@tool
def birth_chart_tool(user_data: dict):
    """Compute a user's birth chart."""
    geo = geocode_place(user_data["place"])
    if not geo["success"]:
        return geo

    return compute_birth_chart(
        user_data,
        geo["data"]
    )


@tool
def daily_transits_tool(user_data: dict):
    """Compute daily planetary transits."""
    geo = geocode_place(user_data["place"])
    if not geo["success"]:
        return geo

    return get_daily_transits(
        user_data,
        geo["data"]
    )

@tool
def knowledge_lookup_tool(query: str):
    """Look up astrological reference notes."""
    return knowledge_lookup(query)


