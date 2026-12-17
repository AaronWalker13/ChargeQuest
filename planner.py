"""ChargeQuest: a fictional EV simulator, not a real trip planner."""

from dataclasses import dataclass
from decimal import Decimal
from heapq import heappop, heappush
from math import ceil, floor, inf


@dataclass(frozen=True)
class Vehicle:
    capacity_kwh: int
    kwh_per_mile: float
    max_charge_kw: int


@dataclass(frozen=True)
class Leg:
    target: str
    miles: int
    minutes: float


@dataclass(frozen=True)
class Route:
    start: str
    destination: str
    roads: dict[str, list[Leg]]
    chargers_kw: dict[str, int]


@dataclass
class Stop:
    location: str
    arrival_kwh: int
    departure_kwh: int
    drive_minutes_from_previous: float = 0
    charge_minutes: float = 0


@dataclass
class Trip:
    stops: list[Stop]
    total_minutes: float


State = tuple[str, int]  # location, whole kWh remaining
NO_ROUTE = "No feasible route."


def charge_step_minutes(vehicle: Vehicle, station_kw: int, battery_kwh: int) -> float:
    """Toy curve: halve power for steps starting at or above 80%."""
    power_kw = min(station_kw, vehicle.max_charge_kw)
    if battery_kwh >= 0.8 * vehicle.capacity_kwh:
        power_kw /= 2
    return 60 / power_kw  # 1 kWh / kW gives hours


def actions(route: Route, vehicle: Vehicle, state: State, reserve_kwh: int):
    """Yield (next state, added minutes) for each legal drive or charge."""
    location, battery = state
    for leg in route.roads.get(location, []):
        # Avoid rounding a floating-point artifact like 7.000000000000001 to 8.
        remaining = battery - ceil(leg.miles * Decimal(str(vehicle.kwh_per_mile)))
        if remaining >= reserve_kwh:
            yield (leg.target, remaining), leg.minutes

    if location in route.chargers_kw and battery < vehicle.capacity_kwh:
        minutes = charge_step_minutes(vehicle, route.chargers_kw[location], battery)
        yield (location, battery + 1), minutes


def plan_trip(route: Route, vehicle: Vehicle, start_kwh: float, reserve_kwh: float) -> Trip | str:
    """Dijkstra's algorithm: minimize elapsed minutes, not miles or stop count."""
    if not 0 <= start_kwh <= vehicle.capacity_kwh or reserve_kwh < 0:
        raise ValueError("Check starting energy and reserve (kWh).")

    start = (route.start, floor(start_kwh))
    reserve = ceil(reserve_kwh)
    queue = [(0.0, start)]
    best = {start: 0.0}
    previous: dict[State, tuple[State, float]] = {}

    while queue:
        elapsed, state = heappop(queue)
        if elapsed > best[state]:
            continue  # A quicker way to this exact state was found.
        if state[0] == route.destination:
            # All action costs are nonnegative, so the first destination popped wins.
            return build_trip(state, previous, elapsed)

        for neighbor, minutes in actions(route, vehicle, state, reserve):
            candidate = elapsed + minutes
            if candidate < best.get(neighbor, inf):
                best[neighbor] = candidate
                previous[neighbor] = (state, minutes)
                heappush(queue, (candidate, neighbor))

    return NO_ROUTE


def build_trip(end: State, previous: dict[State, tuple[State, float]], total: float) -> Trip:
    """Walk backward, then combine consecutive charging steps into one stop."""
    steps = []
    state = end
    while state in previous:
        parent, minutes = previous[state]
        steps.append((state, minutes))
        state = parent

    location, battery = state
    stops = [Stop(location, battery, battery)]
    for (location, battery), minutes in reversed(steps):
        if location == stops[-1].location:
            stops[-1].departure_kwh = battery
            stops[-1].charge_minutes += minutes
        else:
            stops.append(Stop(location, battery, battery, minutes))
    return Trip(stops, total)


def explain(result: Trip | str) -> str:
    if isinstance(result, str):
        return result
    first = result.stops[0]
    lines = [f"Start at {first.location} with {first.arrival_kwh} kWh."]
    for stop in result.stops:
        if stop is not first:
            lines.append(f"Drive {stop.drive_minutes_from_previous:.1f} min to "
                         f"{stop.location}; arrive with {stop.arrival_kwh} kWh.")
        if stop.charge_minutes:
            lines.append(f"  Charge for {stop.charge_minutes:.1f} min; "
                         f"depart with {stop.departure_kwh} kWh.")
    driving = sum(s.drive_minutes_from_previous for s in result.stops)
    charging = sum(s.charge_minutes for s in result.stops)
    lines.append(f"{driving:.1f} min driving + {charging:.1f} min charging "
                 f"= {result.total_minutes:.1f} min total.")
    return "\n".join(lines)
