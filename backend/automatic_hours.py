import math
import time

from fastapi import HTTPException

from google_places import search_place_details
from itinerary import distance_between


def normalized_name(name):
    # Ignore capitalization, punctuation, and repeated spaces.
    cleaned = "".join(
        character if character.isalnum() else " "
        for character in name.casefold()
    )

    return " ".join(cleaned.split())


def choose_match(place, candidates):
    matches = {}

    for candidate in candidates:
        if normalized_name(place["name"]) != normalized_name(candidate["name"]):
            continue

        latitude = candidate.get("latitude")
        longitude = candidate.get("longitude")

        if any(
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            for value in (latitude, longitude)
        ):
            continue

        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            continue

        distance_km = distance_between(
            place["latitude"],
            place["longitude"],
            latitude,
            longitude,
        )

        if distance_km <= 0.2:
            matches[candidate["google_place_id"]] = candidate

    # Multiple matching listings are still ambiguous.
    if len(matches) != 1:
        return None

    selected = next(iter(matches.values())).copy()
    selected["match_method"] = "automatic_name_and_location"
    selected["match_verified"] = False
    return selected


def attach_automatic_hours(daily_plans, destination, trip_date):
    warnings = []

    # Always start with no automatic match attached.
    for day in daily_plans:
        for stop in day["stops"]:
            stop["automatic_place_details"] = None

    if trip_date is None:
        warnings.append(
            "Automatic opening hours checks were skipped because no "
            "trip date was selected. Suggested times remain unchecked."
        )
        return warnings

    started_at = time.monotonic()

    # Reuse results only within this itinerary-generation request.
    completed = {}

    for day in daily_plans:
        for stop in day["stops"]:
            place = stop["place"]
            place_id = str(place["id"])

            if place_id in completed:
                stop["automatic_place_details"] = completed[place_id]
                continue

            # Stop starting new lookups after the time budget is used.
            if time.monotonic() - started_at >= 30:
                warnings.append(
                    "Automatic opening hours lookup reached its time limit. "
                    "Some stops remain unchecked. Manual lookup is available."
                )
                return warnings

            try:
                candidates = search_place_details(
                    name=place["name"],
                    destination=destination,
                    timeout_seconds=6.0,
                )

            except HTTPException:
                warnings.append(
                    "Google opening hours lookup became unavailable. "
                    "Completed matches were kept; remaining stops are "
                    "unchecked. Manual lookup is available."
                )
                return warnings

            selected = choose_match(place, candidates)
            completed[place_id] = selected
            stop["automatic_place_details"] = selected

    return warnings