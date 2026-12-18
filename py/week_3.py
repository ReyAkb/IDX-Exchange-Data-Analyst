import pandas as pd


# ---------- Settings ----------

folder = r'C:\Users\oybek\Downloads\IDX\csv'   # folder with the CSV files

# 30-year fixed mortgage rate from FRED (weekly)
url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=MORTGAGE30US"


# ---------- Load the data ----------

# The Residential datasets from Week 1
sold = pd.read_csv(folder + r'\sold_residential_202401-202604.csv', low_memory=False)
listing = pd.read_csv(folder + r'\listing_residential_202401-202604.csv', low_memory=False)

print("Sold rows loaded:", len(sold))        # should be 414,054
print("Listing rows loaded:", len(listing))  # should be 522,931


# ---------- Fetch the mortgage rates from FRED ----------

mortgage = pd.read_csv(url, parse_dates=['observation_date'])
mortgage.columns = ['date', 'rate_30yr_fixed']

# Weekly rates -> monthly average
mortgage['year_month'] = mortgage['date'].dt.to_period('M')
mortgage_monthly = mortgage.groupby('year_month')['rate_30yr_fixed'].mean().reset_index()

print("\nMortgage monthly rates:\n", mortgage_monthly.head())
print("Months in the rate table:", mortgage_monthly['year_month'].min(), "to", mortgage_monthly['year_month'].max())


# ---------- Create a matching year_month key ----------

# Sold data: key off CloseDate
sold['year_month'] = pd.to_datetime(sold['CloseDate']).dt.to_period('M')

# Listing data: key off ListingContractDate
listing['year_month'] = pd.to_datetime(listing['ListingContractDate']).dt.to_period('M')

print("\nSold months:", sold['year_month'].min(), "to", sold['year_month'].max())
print("Listing months:", listing['year_month'].min(), "to", listing['year_month'].max())


# ---------- Merge ----------

# Left merge keeps every row of the MLS data and adds the rate
sold_with_rates = sold.merge(mortgage_monthly, on='year_month', how='left')
listing_with_rates = listing.merge(mortgage_monthly, on='year_month', how='left')


# ---------- Validate the merge ----------

# The rate should not be missing for any row
print("\nSold rows with missing rates:", sold_with_rates['rate_30yr_fixed'].isnull().sum())
print("Listing rows with missing rates:", listing_with_rates['rate_30yr_fixed'].isnull().sum())

# A left merge should not add or remove rows
print("\nSold rows:", len(sold), "->", len(sold_with_rates))
print("Listing rows:", len(listing), "->", len(listing_with_rates))

# Preview
print("\nSold data with mortgage rates:")
print(sold_with_rates[['CloseDate', 'year_month', 'ClosePrice', 'rate_30yr_fixed']].head())

print("\nListing data with mortgage rates:")
print(listing_with_rates[['ListingContractDate', 'year_month', 'ListPrice', 'rate_30yr_fixed']].head())


# ---------- Save ----------

sold_with_rates.to_csv(folder + r'\sold_with_rates.csv', index=False)
listing_with_rates.to_csv(folder + r'\listings_with_rates.csv', index=False)


# ---------- Summary of Week 3 ----------

# Method
# - Downloaded the weekly 30-year fixed mortgage rate from FRED (MORTGAGE30US).
# - Averaged the weekly rates by month (year_month).
# - Made a year_month key on each dataset: sold uses CloseDate, listing uses ListingContractDate.
# - Added the monthly rate with a left merge on year_month (new column: rate_30yr_fixed).

# Validation
# - Missing rates: 0 in sold_with_rates and 0 in listing_with_rates.
# - Row counts are the same before and after the merge (sold 414,054, listing 522,931).
# - Example: every row closed in January 2024 gets a rate of 6.6425.

# Notes
# - The FRED data runs from 1971-04 to 2026-11, so it covers every month in our data (2024-01 to 2026-04).
#   Only the months that exist in our data are used in the merge.
# - The 2026-11 rate is an average of the weeks so far, but it is not used (our data ends in 2026-04).
# - The rate is a monthly average, so all rows in the same month get the same rate.
# - The rate is downloaded from FRED each time the script runs.
