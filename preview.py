"""Interactive terminal preview of the fictional demo corridor."""

from demo import COMPACT, TOURER, corridor
from planner import plan_trip


def show_trip(vehicle, start, reserve):
    route = corridor()
    trip = plan_trip(route, vehicle, start, reserve)
    print(f"\nStart: {start}/{vehicle.capacity_kwh} kWh   Reserve: {reserve} kWh")
    if isinstance(trip, str):
        print(trip)
        return

    stops = {stop.location: stop for stop in trip.stops}
    print("Battery: # arrival   + added at charger   . unused capacity")
    print("Mile  Location      Battery                 In -> Out    Charge")
    markers = [(0, route.start)] + [(leg.miles, leg.target) for leg in route.roads[route.start]]
    for mile, location in markers:
        label = f"{mile:4}  {location:13}"
        if location not in stops:
            print(f"{label} skipped ({route.chargers_kw[location]} kW)")
            continue
        stop = stops[location]
        before = round(20 * stop.arrival_kwh / vehicle.capacity_kwh)
        after = round(20 * stop.departure_kwh / vehicle.capacity_kwh)
        bar = "#" * before + "+" * (after - before) + "." * (20 - after)
        timing = f"{stop.charge_minutes:5.1f} min" if stop.charge_minutes else ""
        print(f"{label} [{bar}]  {stop.arrival_kwh:2} -> {stop.departure_kwh:2} kWh  {timing}")
    driving = sum(s.drive_minutes_from_previous for s in trip.stops)
    charging = sum(s.charge_minutes for s in trip.stops)
    print(f"\n{driving:.1f} min driving + {charging:.1f} min charging = {trip.total_minutes:.1f} min total")


def main():
    print("ChargeQuest | Fictional EV simulator, not a real trip planner")
    print("Tourer")
    show_trip(TOURER, 45, 6)
    while True:
        print("\nEnter starting kWh, optionally followed by reserve kWh (default 6).")
        print("Examples: 30, 20, 45 8, or compact 35 4. Enter Q to quit.")
        words = input("> ").lower().split()
        if words == ["q"]:
            return
        compact = words[:1] == ["compact"]
        vehicle = COMPACT if compact else TOURER
        if compact or words[:1] == ["tourer"]:
            words = words[1:]
        if not 1 <= len(words) <= 2 or not all(w.isdecimal() and len(w) <= 3 for w in words):
            print("Use whole numbers in kWh.")
            continue
        start = int(words[0])
        reserve = int(words[1]) if len(words) == 2 else 6
        if max(start, reserve) > vehicle.capacity_kwh:
            print(f"Choose values between 0 and {vehicle.capacity_kwh} kWh.")
            continue
        print("Compact" if compact else "Tourer")
        show_trip(vehicle, start, reserve)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
