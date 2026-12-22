import copy, json, math, random
import numpy as np
import pytest
from evenkeel.autopilot import Autopilot, SEASON_DAYS, TRY_DAYS, daytype
from evenkeel.knobs import Knob, busy_hours, discover, write_value
from evenkeel.ledger import Ledger
from evenkeel.stats import History, fit, total

KN = [Knob("zone_cooling_setpoint"), Knob("supply_air_temp"), Knob("fan_schedule")]


def building(effects, seed, days=364, carry=0.0, discomfort=0.0, step=None, pilot_seed=1, history=True, noise=20):
    """A toy building: weather-driven cost plus a known effect per knob. Returns pilot and true saving."""
    r = random.Random(seed)
    def weather(y): return [12 + 12 * math.sin((d - 100) / 58) + r.gauss(0, 3) for d in range(days)]
    def base(T, d): return (1000 if d % 7 < 5 else 500) + 12 * max(12 - T, 0) + 15 * max(T - 15, 0) + r.gauss(0, noise)
    hist = [dict(temp=T, dew=5, sun=100, type=daytype(d % 7), cost=base(T, d), co2=base(T, d)) for d, T in enumerate(weather(0))]
    p = Autopilot(KN, pilot_seed, history=hist if history else None); true = 0; prev = 0
    for d, T in enumerate(weather(1)):
        on = p.settings(d); b = base(T, d) * (step if step and d > 150 else 1)
        now = sum(e * o for e, o in zip(effects, on)); e = now + carry * prev; prev = now
        if d % SEASON_DAYS >= TRY_DAYS: true -= e
        p.record(d, cost=b + e, co2=b + e, discomfort=2 + discomfort * on[0] + r.gauss(0, .3), temp=T, weekday=d % 7, dew=5, sun=100)
    return p, true


def test_finds_and_proves_a_real_saving():
    over = 0
    for seed in range(60):
        p, true = building([-60, -30, 0], seed, pilot_seed=seed); s = p.statement()
        assert s["proven"] and abs(s["saved"] / true - 1) < 0.25 and s["ledger_ok"]
        over += s["billable"] > true
    assert over <= 5                            # 1.5 expected (2.5 %); above 5 happens by chance 0.4 % of the time

def test_drops_a_knob_that_costs_more():
    p, _ = building([-60, +80, 0], 2)
    assert all(s["package"][1] == 0 and s["package"][0] == 1 for s in p.seasons if s["package"])

def test_drops_a_knob_that_hurts_comfort():
    p, _ = building([-60, -30, 0], 3, discomfort=8)
    assert all(s["package"][0] == 0 for s in p.seasons if s["package"])

def test_no_bill_when_nothing_works():
    bills = [building([0, 0, 0], s, pilot_seed=s)[0].statement()["proven"] for s in range(40)]
    assert sum(bills) <= 4                      # 2.5 % expected; 4 of 40 is the 99.8th percentile

def test_range_covers_truth_even_when_use_jumps_midyear():
    hit = 0
    for s in range(30):
        p, true = building([-50, -20, 0], s, step=1.25, pilot_seed=s); x = p.statement(); hit += x["low"] <= true <= x["high"]
    assert hit >= 25

def test_yesterdays_setting_is_counted():
    err = []
    for s in range(20):
        p, true = building([-60, -30, 0], s, carry=-0.4, pilot_seed=s); err.append(p.statement()["saved"] / true - 1)
    assert abs(np.mean(err)) < 0.08             # ignoring carry-over would overstate the saving

def test_schedule_is_fixed_before_the_day_and_logged():
    p = Autopilot(KN, 5); a = [p.settings(d) for d in range(TRY_DAYS)]
    log = [e for e in p.ledger.entries if e["kind"] == "schedule"]
    assert log[0]["days"] == a and p.ledger.verify()

def test_every_proving_week_has_two_old_setting_days():
    p, _ = building([-60, -30, 0], 1)
    for s in p.seasons:
        if "result" in s:
            w = [any(p.plan[s["start"] + TRY_DAYS + i]) for i in range(SEASON_DAYS - TRY_DAYS)]
            assert all(sum(w[i:i + 7]) == 5 for i in range(0, len(w), 7))

def test_ledger_detects_any_edit():
    p, _ = building([-60, -30, 0], 1); L = p.ledger.entries; assert Ledger(L).verify()
    for i in range(len(L)):
        x = copy.deepcopy(L); x[i]["kind"] = "edited"; assert not Ledger(x).verify()
    assert not Ledger(L[1:]).verify()

def test_works_without_history():
    p, true = building([-60, -30, 0], 4, history=False); s = p.statement(); assert s["low"] <= true <= s["high"]

def test_protected_points_are_refused():
    pts = [dict(name="SWHSys1-Loop-Temp-Schedule", kind="hot_water_temp", serves="SWHSys1"),
           dict(name="CLGSETP_SCH_BathCorrMechKitchen", kind="zone_cooling_setpoint", serves=""),
           dict(name="HVACOperationSchd", kind="fan_schedule", serves="VAV_1 Availability Manager"),
           dict(name="CLGSETP", kind="zone_cooling_setpoint", serves="Office_1")]
    k, r = discover(pts); assert [x.kind for x in k] == ["zone_cooling_setpoint", "setback", "fan_schedule"] and k[0].points == ["CLGSETP"] and len(r) == 2

def test_clinical_rooms_block_central_plant():
    pts = [dict(name="CLG", kind="zone_cooling_setpoint", serves="ICU_Flr_2"), dict(name="CW", kind="chilled_water_temp", serves="CoolSys1"),
           dict(name="ADMIN", kind="zone_cooling_setpoint", serves="Lobby")]
    k, r = discover(pts); assert [x.points for x in k] == [["ADMIN"], ["ADMIN"]]

def test_points_run_by_another_program_are_left_alone():
    k, r = discover([dict(name="CLG", kind="zone_cooling_setpoint", serves="Office", driven=True)]); assert not k and "another program" in r[0]["reason"]

def test_steps_stay_in_limits_and_never_go_the_wrong_way():
    c, h, sa = Knob("zone_cooling_setpoint"), Knob("zone_heating_setpoint"), Knob("supply_air_temp")
    assert c.apply(24) == 25.5 and c.apply(26.7) == 26.7 and h.apply(21) == 19.5 and h.apply(15.6) == 15.6 and sa.apply(17) == 18 and sa.apply(19) == 19

def test_empty_building_rules():
    k = [Knob("zone_cooling_setpoint", ["C"]), Knob("zone_heating_setpoint", ["H"]), Knob("setback", ["C", "H"]), Knob("fan_schedule", ["F"])]
    on = [1, 1, 1, 1]; w = lambda p, b, occ: write_value(k, on, p, b, occ)
    assert (w("C", 24, True), w("C", 24, False), w("H", 21, True), w("H", 21, False)) == (25.5, 28.0, 19.5, 16.0)
    assert (w("F", 1, True), w("F", 1, False)) == (1, 0) and write_value(k, [0] * 4, "C", 24, False) == 24
    assert w("H", 15.6, False) == 15.6 and w("C", 30, False) == 30      # already further back: leave it

def test_busy_hours_starts_an_hour_early():
    day = [0] * 8 + [10] * 10 + [0] * 6; h = busy_hours([dict(type="week", people=day), dict(type="sun", people=[0] * 24)])
    assert h["week"] == [False] * 7 + [True] * 11 + [False] * 6 and not any(h["sun"])

def test_a_season_that_hurt_comfort_is_not_billed():
    p, _ = building([-60, -30, 0], 1); full = p.statement()["billable"]
    p.seasons[1]["result"]["status"] = "saves, but comfort not protected"; s = p.statement()
    assert s["billable"] < full * 0.85 and s["seasons"] == 4

def run_shut_at_weekends(discomfort):
    """Seven knobs and only 15 occupied days per trial, like an office or a school."""
    r = random.Random(4); p = Autopilot([Knob(k) for k in ("zone_cooling_setpoint", "zone_heating_setpoint", "setback",
        "supply_air_temp", "chilled_water_temp", "hot_water_temp", "fan_schedule")], 4)
    for d in range(SEASON_DAYS):
        on = p.settings(d); wk = d % 7; T = 15 + r.gauss(0, 3)
        bad = 2 + discomfort(d, on) + r.gauss(0, .3)
        c = 1000 - 30 * sum(on) + r.gauss(0, 5)
        p.record(d, cost=c, co2=c, discomfort=bad if wk < 5 else None, temp=T, weekday=wk)
    return p

def test_comfort_is_checked_when_the_building_shuts_at_weekends():
    p = run_shut_at_weekends(lambda d, on: 6 * on[1])
    s = p.seasons[0]
    assert s["package"][1] == 0 and s["trial"][1]["why"] == "comfort" and sum(s["package"]) >= 4

def test_weekly_guard_drops_a_change_that_turns_uncomfortable_later():
    p = run_shut_at_weekends(lambda d, on: (0.4 if d < TRY_DAYS else 9) * on[2])    # looks nearly harmless in the trial
    s = p.seasons[0]
    assert s["package"][2] == 1 and "setback" in s["dropped"]
    assert not any(x["on"][2] for x in p.days[-28:]) and p.ledger.verify()
    assert any(e["kind"] == "comfort" for e in p.ledger.entries)
