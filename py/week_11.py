import pandas as pd


# ---------- Settings ----------

folder = r'C:\Users\oybek\Downloads\IDX\csv'   # folder with the CSV files

AREA = 'Orange'   # county for the market intelligence report
months = ['2024-01', '2024-07', '2025-01', '2025-07', '2026-04']


# ---------- Sold data for the area ----------

sold = pd.read_csv(folder + r'\sold_flagged.csv', low_memory=False)

# Same rows as the dashboards: outliers removed, one county
sold = sold[(sold['any_outlier_flag'] == False) & (sold['CountyOrParish'] == AREA)].copy()
sold['Year'] = sold['YrMo'].str[:4]

print("Sales in", AREA, ":", len(sold))


# ---------- Market overview and pricing trends ----------

monthly = sold.groupby('YrMo').agg(
    median_price=('ClosePrice', 'median'),
    median_ppsf=('price_per_sqft', 'median'),
    avg_dom=('DaysOnMarket', 'mean'),
    avg_ratio=('close_to_original_list_ratio', 'mean'),
    sales=('ListingKey', 'count'))

print("\nMonthly numbers:\n", monthly.loc[months].round(2))


# ---------- Market activity: new listings vs closed sales ----------

listing = pd.read_csv(folder + r'\listing_for_tableau.csv', low_memory=False)
listing = listing[listing['CountyOrParish'] == AREA].copy()
listing['YrMo'] = pd.to_datetime(listing['ListingContractDate']).dt.strftime('%Y-%m')

new_listings = listing.groupby('YrMo')['ListingKey'].count().rename('new_listings')
print("\nNew listings:\n", new_listings.reindex(months))


# ---------- Transaction volume by year ----------

yearly = sold.groupby('Year').agg(total_volume=('ClosePrice', 'sum'), sales=('ListingKey', 'count'))
print("\nVolume by year (2026 is Jan-Apr only):\n", yearly)


# ---------- Summary of Week 11 ----------

# Method
# - Pulled the market numbers for the 1-page market intelligence report on Orange County.
# - Used the same rows as the dashboards (sold data with outliers removed).

# Market overview
# - Median price: 1,000,000 (Jan 2024) -> 1,190,000 (Apr 2026), about +19%
# - Average days on market (months checked): 19.0 (Jul 2024), 34.5 (Jan 2025), 29.6 (Jul 2025), 25.6 (Apr 2026)
#   The dashboard shows a low of 17 days (mid-2024) and a high of 41 days (Dec 2025).

# Pricing trends
# - Median price per sqft: 613.66 -> 683.68, about +11% (slower than the price, about +19%)
# - Average close-to-list ratio: about 0.98 to 1.00 in the months checked
#   (the dashboard shows 97.3% to 101.6%)

# Market activity
# - New listings were higher than closed sales in every month checked
#   (Apr 2026: 2,420 listings vs 1,726 sales)
# - Volume: about $23.5B in 2024 (19,186 sales) and $22.9B in 2025 (18,414 sales).
#   Sales fell about 4% and volume about 2%.
# - 2026 (Jan-Apr) is about $7.25B (5,703 sales). It is not a full year, so it is not compared.

# Notes
# - Jan 2024 listing data and Jan 2026 listing and sold data are incomplete, so I left Jan 2024
#   out of the listings comparison.
# - Sales above about $3.5M were removed as outliers, so luxury volume is understated.