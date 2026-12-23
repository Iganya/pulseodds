import json
import os
from dotenv import load_dotenv
from collectors import espn, odds_api
from collectors.http import get_json

load_dotenv()
samples = {
    "espn_real.json": get_json(espn.URL),
    "odds_real.json": get_json(odds_api.URL, {"apiKey": os.environ["ODDS_API_KEY"],
                                              "regions": "uk", "markets": "h2h"}),
}
for name, data in samples.items():
    with open(f"tests/fixtures/{name}", "w") as f:
        json.dump(data, f, indent=2)
    print("Saved", name)