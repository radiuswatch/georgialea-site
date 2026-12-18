"""Create the Emma & Bailey products in the Gelato store from dashboard templates.

Gelato's API cannot create templates: make one per product in the Gelato dashboard (upload the print file),
put its ID in products.json, then run:  python3 create_products.py            (dry run, prints the requests)
                                        python3 create_products.py --publish  (creates the products)
The API key is injected by the session proxy for *.gelatoapis.com (X-API-KEY); nothing secret is stored here.
Prices: set each Shopify variant to `price` after creation (Gelato's create-from-template takes no price).
"""
import json, sys, urllib.request, pathlib
cfg = json.loads((pathlib.Path(__file__).parent / "products.json").read_text())
API = "https://ecommerce.gelatoapis.com/v1"
H = {"X-API-KEY": "proxy-injected", "Content-Type": "application/json"}

def call(method, url, body=None):
    req = urllib.request.Request(url, method=method, headers=H, data=json.dumps(body).encode() if body else None)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

publish = "--publish" in sys.argv
for p in cfg["products"]:
    if not p["template_id"]:
        print(f"skip {p['key']}: no template_id yet"); continue
    tmpl = call("GET", f"{API}/templates/{p['template_id']}")
    body = {"templateId": p["template_id"], "title": p["title"],
            "description": p["description"] + cfg["footer"], "isVisibleInTheOnlineStore": True,
            "salesChannels": ["web"], "tags": ["Emma and Bailey", "kids"], "vendor": "Emma and Bailey",
            "variants": [{"templateVariantId": v["id"]} for v in tmpl.get("variants", [])]}
    if not publish:
        print("DRY RUN", p["key"], json.dumps(body)[:400]); continue
    res = call("POST", f"{API}/stores/{cfg['store_id']}/products:create-from-template", body)
    print("created", p["key"], res.get("id"), res.get("status"))
