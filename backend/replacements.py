"""Replace visits that conflict with known hours; keep unknown hours explicit."""
from copy import deepcopy
import time

from automatic_hours import attach_automatic_hours
from itinerary import build_itinerary, is_same_place
from schedule import add_schedule


def reserve_alternatives(daily_plans, attractions, interests, variety, popularity):
    # Reserve distinct alternatives for each day so later edits cannot introduce
    # an attraction already planned or reserved for another day.
    reserved = [stop["place"] for day in daily_plans for stop in day["stops"]]
    for day in daily_plans:
        remaining = [
            place for place in attractions
            if not any(is_same_place(place, used) for used in reserved)
        ]
        weather = day.get("weather") or {}
        chance = weather.get("precipitation_chance_max_percent")
        prefer_museums = (
            not isinstance(chance, bool)
            and isinstance(chance, (int, float))
            and 60 <= chance <= 100
        )
        choices = build_itinerary(
            remaining, interests, "packed", variety, popularity, prefer_museums
        )["stops"]
        day["replacement_candidates"] = choices
        reserved.extend(stop["place"] for stop in choices)


def make_hours_loader(destination, visit_date, budget_seconds=30):
    # Bound additional lookups across this request, and cache failed matches too.
    deadline = time.monotonic() + budget_seconds
    completed = {}

    def load(stop):
        key = str(stop["place"]["id"])
        if key in completed:
            stop["automatic_place_details"] = completed[key]
            return []
        if time.monotonic() >= deadline:
            return ["Replacement hours lookup reached its time limit."]
        days = [{"stops": [stop]}]
        warnings = attach_automatic_hours(days, destination, visit_date)
        completed[key] = stop.get("automatic_place_details")
        return warnings

    return load


def schedule_with_replacements(
    stops, visit_date, confirmed_places, alternatives, load_hours,
):
    working = deepcopy(stops)
    remaining = deepcopy(alternatives)
    matches = deepcopy(confirmed_places or {})
    changes = []
    notes = []

    def schedule(items):
        for position, stop in enumerate(items, 1):
            stop["position"] = position
        return add_schedule(items, visit_date, matches)

    # Each pass permanently removes one conflicting stop. Candidates are tried
    # once and must fit their full visit before they can enter the plan.
    while True:
        result = schedule(working)
        conflict_index = next((
            index for index, stop in enumerate(result["stops"])
            if stop["schedule"]["opening_hours_status"] == "conflict"
        ), None)
        if conflict_index is None:
            result["warnings"] = list(dict.fromkeys(notes + result["warnings"]))
            result["replacement_candidates"] = remaining
            result["changes"] = changes
            return result

        removed = working.pop(conflict_index)
        reason = result["stops"][conflict_index]["schedule"]["opening_hours_note"]
        replacement = None

        while remaining:
            candidate = remaining.pop(0)
            if any(is_same_place(candidate["place"], stop["place"]) for stop in working):
                continue
            notes.extend(load_hours(candidate))
            details = candidate.get("automatic_place_details")
            if details is None:
                continue
            matches[str(candidate["place"]["id"])] = details
            trial = working[:]
            trial.insert(conflict_index, candidate)
            trial_result = schedule(trial)
            candidate_result = trial_result["stops"][conflict_index]
            if candidate_result["schedule"]["opening_hours_status"] != "fits_regular_hours":
                continue
            # A later visit can be checked on the next pass. Earlier visits must
            # not become conflicts as a consequence of this substitution.
            if any(
                stop["schedule"]["opening_hours_status"] == "conflict"
                for stop in trial_result["stops"][:conflict_index]
            ):
                continue
            replacement = candidate
            working = trial
            break

        change = {
            "removed_id": str(removed["place"]["id"]),
            "removed_name": removed["place"]["name"],
            "replacement_id": (
                str(replacement["place"]["id"]) if replacement else None
            ),
            "replacement_name": replacement["place"]["name"] if replacement else None,
            "reason": reason,
        }
        changes.append(change)
        if replacement:
            notes.append(
                f"Replaced {removed['place']['name']} with "
                f"{replacement['place']['name']} because the original visit "
                "conflicted with known opening hours."
            )
        else:
            notes.append(
                f"Removed {removed['place']['name']} because the visit conflicted "
                "with known opening hours. No replacement with usable hours "
                "fit among this day's reserved alternatives."
            )
