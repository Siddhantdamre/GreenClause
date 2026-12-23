"""Second held-out list, for version 2: building types or climates that neither version was built on."""
import os, sys
from sites import D, S
NEW = [f"RefBldg{b}New2004_Chicago.idf" for b in ("PrimarySchool", "OutPatient", "SmallHotel", "StripMall")]          # types never run
BIG = [f"RefBldg{b}New2004_Chicago.idf" for b in ("SecondarySchool", "LargeHotel", "Stand-aloneRetail", "LargeOffice")]  # new climates only
WX = [f"{S}/SWE_Stockholm.Arlanda.024600_IWEC.epw", f"{S}/ESP_Granada.084190_SWEC.epw", f"{S}/COL_Bogota.802220_IWEC.epw",
      f"{S}/USA_PA_Pittsburgh-Allegheny.County.AP.725205_TMY3.epw", f"{S}/USA_AZ_Davis-Monthan.AFB.722745_TMY3.epw",
      f"{S}/USA_WA_Port.Angeles-William.R.Fairchild.Intl.AP.727885_TMY3.epw"]
SITES = [(m, WX[(i + 2 * j) % 6]) for i, m in enumerate(NEW + BIG) for j in range(3)]
if __name__ == "__main__":
    for n, (m, w) in enumerate(SITES):
        for s in ("change", "neglected"): print(f"{D}/model/{m}", w, s, 200 + n, f"{sys.argv[1]}/{n:02d}_{s}.json")
