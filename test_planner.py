import unittest

from demo import COMPACT, TOURER, corridor
from planner import Leg, Route, Trip, charge_step_minutes, explain, plan_trip


class PlannerTests(unittest.TestCase):
    def test_fastest_plan_skips_slow_pine_mill(self):
        route = corridor()
        trip = plan_trip(route, TOURER, 45, 6)
        self.assertIsInstance(trip, Trip)
        self.assertEqual(
            [(s.location, s.arrival_kwh, s.departure_kwh) for s in trip.stops],
            [("Fern Bay", 45, 45), ("Sun Pass", 10, 48),
             ("Copper Lake", 28, 31), ("Star Harbor", 6, 6)],
        )
        self.assertAlmostEqual(trip.stops[1].charge_minutes, 15.2)
        self.assertAlmostEqual(trip.stops[2].charge_minutes, 1.8)
        self.assertAlmostEqual(trip.total_minutes, 337)

        # Without Sun Pass charging, the car must buy energy at Pine Mill.
        del route.chargers_kw["Sun Pass"]
        alternative = plan_trip(route, TOURER, 45, 6)
        self.assertEqual(alternative.stops[1].location, "Pine Mill")
        self.assertGreater(alternative.stops[1].charge_minutes, 0)
        self.assertLess(trip.total_minutes, alternative.total_minutes)

    def test_lower_start_forces_early_charge(self):
        trip = plan_trip(corridor(), TOURER, 30, 6)
        early = trip.stops[1]
        self.assertEqual(early.location, "Pine Mill")
        self.assertEqual((early.arrival_kwh, early.departure_kwh), (15, 26))
        self.assertAlmostEqual(early.charge_minutes, 22)
        self.assertTrue(all(s.arrival_kwh >= 6 for s in trip.stops))

    def test_cannot_arrive_below_reserve_even_at_a_charger(self):
        # Pine Mill is reachable with 5 kWh left, but the reserve is 6.
        self.assertEqual(plan_trip(corridor(), TOURER, 20, 6), "No feasible route.")

    def test_destination_reserve_and_conservative_rounding(self):
        route = Route("A", "B", {"A": [Leg("B", 5, 8)]}, {})
        # 1.25 kWh rounds to 2, leaving 6 whole kWh.
        self.assertEqual(plan_trip(route, TOURER, 8.9, 6.1), "No feasible route.")
        self.assertEqual(plan_trip(route, TOURER, 8.9, 6).stops[-1].arrival_kwh, 6)

    def test_taper_makes_a_second_stop_worthwhile(self):
        route = corridor()
        del route.chargers_kw["Copper Lake"]
        trip = plan_trip(route, TOURER, 45, 6)
        self.assertAlmostEqual(trip.total_minutes, 337.6)
        self.assertIn("17.6 min charging", explain(trip))

    def test_compact_caps_power_and_tapers_at_32_kwh(self):
        self.assertAlmostEqual(charge_step_minutes(COMPACT, 150, 31), 0.8)
        self.assertAlmostEqual(charge_step_minutes(COMPACT, 150, 32), 1.6)
        self.assertAlmostEqual(plan_trip(corridor(), COMPACT, 40, 6).total_minutes, 344)

    def test_driving_time_counts_too(self):
        route = Route("A", "B", {"A": [Leg("B", 10, 30), Leg("C", 8, 10)],
                                 "C": [Leg("B", 8, 10)]}, {})
        self.assertEqual(plan_trip(route, TOURER, 10, 6).total_minutes, 20)
