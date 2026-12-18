import pandas as pd


# ---------- Settings ----------

folder = r'C:\Users\oybek\Downloads\IDX\csv'   # folder with the CSV files

# Columns kept for Tableau. Agent emails, addresses and buyer agent details are left out on purpose.
sold_columns = ['ListingKey', 'CloseDate', 'YrMo', 'ClosePrice', 'OriginalListPrice', 'ListPrice',
                'price_ratio', 'price_per_sqft', 'LivingArea', 'DaysOnMarket',
                'City', 'CountyOrParish', 'PostalCode', 'PropertySubType',
                'ListOfficeName', 'ListAgentFullName', 'MlsStatus', 'any_outlier_flag']

listing_columns = ['ListingKey', 'ListingContractDate', 'YrMo', 'ListPrice', 'OriginalListPrice',
                   'City', 'CountyOrParish', 'PostalCode', 'PropertySubType',
                   'ListOfficeName', 'ListAgentFullName', 'MlsStatus']


# ---------- Sold data (closed sales, prices, days on market, agents, offices) ----------

sold = pd.read_csv(folder + r'\sold_flagged.csv', low_memory=False, dtype={'PostalCode': str})

sold_tableau = sold[sold_columns].copy()
sold_tableau['PostalCode'] = sold_tableau['PostalCode'].str[:5]   # keep the 5-digit zip for the heat maps

sold_tableau.to_csv(folder + r'\sold_for_tableau.csv', index=False)
print("Sold for Tableau:", sold_tableau.shape)   # should be (413855, 18)


# ---------- Listing data (new listings) ----------

listing = pd.read_csv(folder + r'\listing_cleaned_with_rates.csv', low_memory=False, dtype={'PostalCode': str})

listing['YrMo'] = pd.to_datetime(listing['ListingContractDate']).dt.to_period('M').astype(str)

listing_tableau = listing[listing_columns].copy()
listing_tableau['PostalCode'] = listing_tableau['PostalCode'].str[:5]

listing_tableau.to_csv(folder + r'\listing_for_tableau.csv', index=False)
print("Listing for Tableau:", listing_tableau.shape)   # should be (522564, 12)


# ---------- Combined file for market_analysis ----------

# Tableau Public's web editor kept dropping a second data source, so sold and listing rows
# go into one file. RecordType tells them apart.
market_sold = sold_tableau.copy()
market_listing = listing_tableau.rename(columns={'ListingContractDate': 'ListingDate'})

market_sold['RecordType'] = 'Sold'
market_listing['RecordType'] = 'Listing'

# Listing rows get any_outlier_flag = True, so the sold charts (filter: any_outlier_flag = False) skip them
market_listing['any_outlier_flag'] = True

market = pd.concat([market_sold, market_listing], ignore_index=True)
market.to_csv(folder + r'\market_for_tableau.csv', index=False)

print("\nMarket for Tableau:", market.shape)   # should be (936419, ...)
print(market['RecordType'].value_counts())


# ---------- Competitive file for competitive_analysis ----------

# Sold rows only, with the outliers already removed (the same rows as sold_filtered from Week 7)
competitive_columns = ['ListingKey', 'CloseDate', 'YrMo', 'ClosePrice', 'City', 'CountyOrParish', 'PostalCode',
                       'PropertySubType', 'ListOfficeName', 'ListAgentFullName', 'any_outlier_flag']

competitive = sold_tableau[competitive_columns].copy()
competitive = competitive[competitive['any_outlier_flag'] == False]
competitive = competitive.drop(columns=['any_outlier_flag'])

competitive.to_csv(folder + r'\competitive_for_tableau.csv', index=False)
print("\nCompetitive for Tableau:", competitive.shape)   # should be (389484, 10)
print("Matches the Week 7 filtered rows:", len(competitive) == 389484)


# ---------- Summary of Week 8 ----------

# Method
# - Made slim CSV files for Tableau from the Week 6-7 sold data and the Week 4-5 listing data.
#   Agent emails, addresses and buyer agent details were left out on purpose (the MLS data is confidential).
# - Trimmed PostalCode to the first 5 digits so the zip heat maps work.

# Files
# - sold_for_tableau.csv: 413,855 rows x 18 columns (all sold rows, with any_outlier_flag)
# - listing_for_tableau.csv: 522,564 rows x 12 columns
# - market_for_tableau.csv: 936,419 rows (413,855 Sold + 522,564 Listing), used for market_analysis
# - competitive_for_tableau.csv: 389,484 rows x 10 columns (sold, outliers removed), used for competitive_analysis

# Notes
# - market_for_tableau.csv has one file because the web editor kept removing a second data source.
#   Listing rows have any_outlier_flag = True, so the New Listings sheet must not use the
#   "any_outlier_flag = False" filter, and the sold sheets must keep it.
# - Some offices appear under more than one spelling. In Tableau I made Agent and Office fields with
#   UPPER(TRIM(...)) to fix the upper/lower case versions. Different spellings
#   (for example "REDFIN" and "REDFIN CORPORATION") were not merged.
# - Some source files are smaller than the normal months (Listing 202401, 202403, 202601 and
#   Sold 202601). The raw files on the FTP server are the same, so this is a source data issue.
#   The charts for those months are lower because of missing data, not because of the market.
# - The data files and the Tableau workbooks (.twbx) are not uploaded to GitHub, because the MLS
#   data is confidential.
