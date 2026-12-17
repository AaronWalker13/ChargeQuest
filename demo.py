"""Local, fictional ChargeQuest scenarios."""

from planner import Leg, Route, Vehicle, explain, plan_trip


TOURER = Vehicle(capacity_kwh=60, kwh_per_mile=0.25, max_charge_kw=150)
COMPACT = Vehicle(capacity_kwh=40, kwh_per_mile=0.20, max_charge_kw=75)


def corridor() -> Route:
    # Mile markers on a one-way highway. At 60 mph, one mile takes one minute.
    markers = {"Fern Bay": 0, "Pine Mill": 60, "Sun Pass": 140,
               "Copper Lake": 220, "Star Harbor": 320}
    roads = {}
    for origin, start in markers.items():
        roads[origin] = [
            Leg(target, miles=end - start, minutes=end - start)
            for target, end in markers.items() if end > start
        ]
    return Route("Fern Bay", "Star Harbor", roads,
                 {"Pine Mill": 30, "Sun Pass": 150, "Copper Lake": 100})


if __name__ == "__main__":
    print("ChargeQuest | Fictional EV simulator, not a real trip planner")
    print(explain(plan_trip(corridor(), TOURER, start_kwh=45, reserve_kwh=6)))
