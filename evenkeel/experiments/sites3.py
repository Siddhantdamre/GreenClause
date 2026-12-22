"""Third held-out list, for version 3: the weekday-only types where version 2 failed on comfort, plus shops, in climates new to each type."""
import os, sys
from sites import D, S
W = dict(hel=f"{S}/FIN_Helsinki.029740_IWEC.epw", tyo=f"{S}/JPN_Tokyo.Hyakuri.477150_IWEC.epw", syd=f"{S}/AUS_NSW.Sydney.947670_IWEC.epw",
         lis=f"{S}/PRT_Lisboa.085360_INETI.epw", bog=f"{S}/COL_Bogota.802220_IWEC.epw", sto=f"{S}/SWE_Stockholm.Arlanda.024600_IWEC.epw",
         mia=f"{D}/weather/USA_FL_Miami.Intl.AP.722020_TMY3.epw", las=f"{D}/weather/USA_NV_Las.Vegas-McCarran.Intl.AP.723860_TMY3.epw",
         okc=f"{D}/weather/USA_OK_Oklahoma.City-Will.Rogers.World.AP.723530_TMY3.epw", dul=f"{D}/weather/USA_VA_Sterling-Washington.Dulles.Intl.AP.724030_TMY3.epw")
PLAN = dict(PrimarySchool=("hel", "mia", "tyo"), SecondarySchool=("dul", "okc", "syd"), LargeOffice=("tyo", "lis", "mia"),
            MediumOffice=("sto", "syd", "las"), **{"Stand-aloneRetail": ("okc", "hel", "mia")})
SITES = [(f"RefBldg{b}New2004_Chicago.idf", W[w]) for b, ws in PLAN.items() for w in ws]
if __name__ == "__main__":
    for n, (m, w) in enumerate(SITES):
        for s in ("change", "neglected"): print(f"{D}/model/{m}", w, s, 300 + n, f"{sys.argv[1]}/{n:02d}_{s}.json")
