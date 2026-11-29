
#### TOP 1,000 OPENING WEEKENDS PYTHON SCRIPT ####


### Import packages and reference Box Office Mojo webpage
import requests
import pandas as pd
from bs4 import BeautifulSoup
from datetime import datetime
import time

URL = "https://www.boxofficemojo.com/chart/top_opening_weekend/"
OUTPUT_FILE = "box_office_top_1000_opening_weekend.csv"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


### Create a function to collect movie info from webpage 
def scrape_page(offset):

    url = URL + f"?offset={offset}"

    response = requests.get(
        url,
        headers=HEADERS,
        timeout=30
    )

    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    ## Locate the chart table using its column headers
    table = None

    for candidate in soup.find_all("table"):
        header = candidate.find("tr")

        if header:
            headings = [
                cell.get_text(" ", strip=True)
                for cell in header.find_all(["th", "td"])
            ]

            if "Rank" in headings and "Release" in headings:
                table = candidate
                break

    if table is None:
        raise ValueError(
            f"Could not find chart table at offset {offset}. "
            "Box Office Mojo may have changed its page structure."
        )

    records = []
    
    ## Extracting movie information from the webpage table
    for row in table.find_all("tr")[1:]:

        cells = row.find_all("td")

        if len(cells) != 9:
            continue

        values = [
            cell.get_text(" ", strip=True)
            for cell in cells
        ]

        # Extract the original variables
        rank = values[0]
        title = values[1]
        opening = values[2]
        total_gross = values[3]
        percent = values[4]
        theaters = values[5]
        average = values[6]
        release_date = values[7]
        distributor = values[8]

       
        # Putting the release date in MM/DD/YY format
        if release_date == "-":
            release_date_mmddyy = "-"
        else:
            date_object = datetime.strptime(
                release_date,
                "%a %b %d, %Y"
            )
        
            release_date_mmddyy = (
                f"{date_object.month}/"
                f"{date_object.day}/"
                f"{date_object.strftime('%y')}"
    )
      
        
        # Add movie information to dataset using append() function
        records.append({
            "Opening_Weekend_Rank": int(rank.replace(",", "")),
            "title": title,
            "Opening_Weekend_Gross": opening,
            "Total_Domestic_Gross": total_gross,
            "Percent_of_Total": (
                f"{float(percent.rstrip('%')):.2f}%"
            ),
            "Theaters": theaters.replace(",", ""),
            "Per_Theater_Average": average,
            "Release_Date": release_date,
            "Release_Date_MMDDYY": release_date_mmddyy,
            "Distributor": distributor
        })

    return records


### Scrape data from all 1,000 films
all_records = []

for offset in range(0, 1000, 200):

    print(
        f"Scraping films {offset + 1} "
        f"through {offset + 200}..."
    )

    page_records = scrape_page(offset)

    all_records.extend(page_records)

    # Brief pause between requests
    time.sleep(2)


### Creating the dataframe
opening_weekend_1000 = pd.DataFrame(all_records)

### Ensure correct column order
opening_weekend_1000_updated = opening_weekend_1000[
    [
        "Opening_Weekend_Rank",
        "title",
        "Opening_Weekend_Gross",
        "Total_Domestic_Gross",
        "Percent_of_Total",
        "Theaters",
        "Per_Theater_Average",
        "Release_Date",
        "Release_Date_MMDDYY",
        "Distributor"
    ]
]

### Export dataset 
opening_weekend_1000_updated.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\nScraping complete!")
print(f"Total films collected: {len(opening_weekend_1000_updated)}")
print(f"Dataset saved as: {OUTPUT_FILE}")

print("\nFirst 10 observations:")
print(opening_weekend_1000_updated.head(10))


### Validation check 
assert len(opening_weekend_1000_updated) == 1000, (
    f"Expected 1000 films, but collected {len(opening_weekend_1000_updated)}"
)

### Convert to csv
opening_weekend_1000_updated.to_csv("box_office_top_1000_opening_weekend.csv", index=False)


## NOTE: Release Date information for "Harry Potter and the Prisoner of Azkaban" needs to be entered manually in the csv 
##       as that information is not on the referenced Box Office Mojo page.

