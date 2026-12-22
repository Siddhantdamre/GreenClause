"""The held-out list: 8 building types x 3 climates each x 2 scenarios. None was used while building Evenkeel."""
import os, sys
import pyenergyplus
D = os.path.join(os.path.dirname(pyenergyplus.__file__), "data")
S = os.environ.get("SINERGYM_WEATHER", "/tmp/ep/sgx/sinergym/data/weather")   # weather files from the sinergym 3.12.2 wheel
MODELS = [f"RefBldg{b}New2004_Chicago.idf" for b in ("LargeHotel", "Hospital", "SuperMarket", "SecondarySchool", "Stand-aloneRetail")] + \
         [f"ASHRAE901_{b}_STD2019_Denver.idf" for b in ("OfficeMedium", "OfficeLarge", "HotelLarge")]
WX = [f"{S}/FIN_Helsinki.029740_IWEC.epw", f"{S}/JPN_Tokyo.Hyakuri.477150_IWEC.epw", f"{S}/AUS_NSW.Sydney.947670_IWEC.epw",
      f"{S}/PRT_Lisboa.085360_INETI.epw", f"{S}/USA_IL_Chicago-OHare.Intl.AP.725300_TMY3.epw",
      f"{D}/weather/USA_CA_San.Francisco.Intl.AP.724940_TMY3.epw", f"{D}/weather/USA_CA_Fresno.Air.Terminal.723890_TMY3.epw",
      f"{S}/MDG_Antananarivo.670830_IWEC.epw"]
SITES = [(m, WX[(i + 3 * j) % 8]) for i, m in enumerate(MODELS) for j in range(3)]
if __name__ == "__main__":
    out = sys.argv[1]
    for n, (m, w) in enumerate(SITES):
        for s in ("stable", "change"):
            print(f"{D}/model/{m}", w, s, 100 + n, f"{out}/{n:02d}_{s}.json")
