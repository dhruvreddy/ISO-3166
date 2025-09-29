import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

header = {
    "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"
}

def get_iso_1():
    iso = requests.get("https://en.wikipedia.org/wiki/ISO_3166-2", headers=header)
    soup = BeautifulSoup(iso.text, "html.parser")
    table = soup.find("table", class_="wikitable sortable")
    countries = []
    for row in table.tbody.find_all("tr"):
        columns = row.find_all("td")
        if columns:
            country_gcp = columns[0].text.strip()
            country = columns[1].text.strip()
            countries.append({"country_gcp": country_gcp, "country": country})
    return countries


def get_iso_2(countries):
    all_data = []
    for c in countries:
        country_gcp = c["country_gcp"]
        country_name = c["country"]

        print(f"🌍 Fetching subdivisions for {country_gcp} ({country_name})...")
        iso = requests.get(f"https://en.wikipedia.org/wiki/ISO_3166-2:{country_gcp}", headers=header)
        soup = BeautifulSoup(iso.text, "html.parser")

        table = soup.find("table", class_="wikitable")
        if not table:
            print(f"⚠ No table found for {country_gcp}, skipping")
            continue

        for row in table.find_all("tr"):
            columns = row.find_all("td")
            if len(columns) >= 2:
                region_gcp = columns[0].text.strip()
                region = columns[1].text.strip()
                all_data.append([country_name, country_gcp, region, region_gcp])

        time.sleep(0.5)

    df = pd.DataFrame(all_data, columns=["country", "country_gcp", "region", "region_gcp"])
    print(f"✅ Collected {len(df)} rows")
    return df

countries = get_iso_1()
df_iso2 = get_iso_2(countries)

df_iso2.to_csv("iso.csv", mode="w")