"""
eval/stress_set.py -- a harder question set for the citation-or-silence engine.

Written in full BEFORE any change to qa_engine.py, by the same author as the
corpus (so it is not independent). Three groups:

  PARAPHRASE  answerable, but worded differently from the clause (lexical gap)
  NEAR_MISS   on-topic, reuses corpus vocabulary, but NO clause states the
              answer. In the style of SQuAD 2.0's unanswerable questions
              (Rajpurkar et al. 2018). The existing tests have none of these.
  OFF_TOPIC   nothing to do with the corpus (what test_qa_engine.py covers)

Each group is split by position: even index = dev, odd index = held-out.
Engine changes may only be tuned on dev; held-out numbers are reported as is.
"""

PARAPHRASE = [
    ("How long do the batteries have to carry the full load before the generators take over?", "ups_runtime"),
    ("For how many minutes must battery autonomy last at full rated load?", "ups_runtime"),
    ("What conversion efficiency is needed for the UPS modules in double-conversion mode?", "ups_efficiency"),
    ("How efficient do the uninterruptible power supply modules need to be?", "ups_efficiency"),
    ("What WUE in liters per kilowatt-hour should the cooling design hit?", "wue"),
    ("How much water per kWh may the mechanical cooling consume annually?", "wue"),
    ("Between how many cycles should condenser water chemistry be kept?", "cooling_cycles"),
    ("What is the acceptable range for cooling tower concentration cycles?", "cooling_cycles"),
    ("How much of the plant's rejected heat has to be reused?", "waste_heat_recovery"),
    ("What minimum fraction of heat rejection must be recovered for building heating?", "waste_heat_recovery"),
    ("At what share of nameplate capacity are the standby generators load tested?", "generator_load"),
    ("What range of rated capacity avoids wet-stacking during generator testing?", "generator_load"),
    ("How much slag can replace cement in the concrete mix?", "ggbs"),
    ("What replacement rate by mass is specified for blast-furnace slag?", "ggbs"),
    ("What is the minimum fence height around the perimeter?", "site_security_fencing"),
    ("How often is the perimeter fence inspected?", "site_security_fencing"),
    ("Where do contractors park their vehicles?", "employee_parking"),
    ("Which drawing shows the lay-down area for parking?", "employee_parking"),
    ("How long must the clean agent hold in the white space?", "fire_suppression"),
    ("What detection is required before the suppression system discharges?", "fire_suppression"),
]

NEAR_MISS = [
    "What battery chemistry must the UPS use?",
    "What efficiency must the standby generators achieve?",
    "How often must the UPS load-bank test be repeated after commissioning?",
    "What is the WUE target for the office building?",
    "What water treatment chemicals are approved for the condenser loop?",
    "What is the maximum condenser water supply temperature?",
    "Who is responsible for operating the waste-heat recovery system?",
    "What fuel storage capacity must the standby generators have?",
    "How many hours of runtime must the generators provide?",
    "What 28-day compressive strength must the structural concrete reach?",
    "What percentage of fly ash may replace cement?",
    "What gauge of wire must the anti-climb mesh use?",
    "How many CCTV cameras are required on the perimeter fence?",
    "How many parking spaces must be provided for contractors?",
    "What clean agent gas must the fire suppression system use?",
    "What is the minimum hold time for the battery room fire suppression?",
    "What UPS efficiency is required in eco mode?",
    "What PUE target must the data centre achieve?",
    "What noise limit applies to the standby generators?",
    "What cooling tower makeup water volume is allowed per day?",
]

OFF_TOPIC = [
    "What color should the server racks be painted?",
    "What is the CEO's email address?",
    "What is on the lunch menu for the site canteen?",
    "Who won the cricket match last night?",
    "What is the project's budget in rupees?",
    "When is the next board meeting?",
    "How do I reset my laptop password?",
    "What is the weather forecast for tomorrow?",
    "Which font should the reports use?",
    "What is the capital of France?",
]


def split(items, part):
    """part: 'dev' (even positions), 'heldout' (odd positions) or 'all'."""
    if part == "all":
        return list(items)
    start = 0 if part == "dev" else 1
    return list(items[start::2])
