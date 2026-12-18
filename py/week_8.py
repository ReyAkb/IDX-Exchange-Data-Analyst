import pandas as pd

folder = r'C:\Users\oybek\Downloads\IDX\csv'

# ---------- Sold data (for closed sales, prices, days on market, agents, offices) ----------
sold = pd.read_csv(folder + r'\sold_flagged.csv', low_memory=False)

sold_columns = ['ListingKey', 'CloseDate', 'YrMo', 'ClosePrice', 'OriginalListPrice', 'ListPrice',
                'price_ratio', 'price_per_sqft', 'LivingArea', 'DaysOnMarket',
                'City', 'CountyOrParish', 'PostalCode', 'PropertySubType',
                'ListOfficeName', 'ListAgentFullName', 'MlsStatus', 'any_outlier_flag']

sold_tableau = sold[sold_columns].copy()
sold_tableau['PostalCode'] = sold_tableau['PostalCode'].str[:5]   # keep the 5-digit zip for the heat maps

sold_tableau.to_csv(folder + r'\sold_for_tableau.csv', index=False)
print("Sold for Tableau:", sold_tableau.shape)

# ---------- Listing data (for new listings) ----------
listing = pd.read_csv(folder + r'\listing_cleaned_with_rates.csv', low_memory=False)

listing['YrMo'] = pd.to_datetime(listing['ListingContractDate']).dt.to_period('M').astype(str)

listing_columns = ['ListingKey', 'ListingContractDate', 'YrMo', 'ListPrice', 'OriginalListPrice',
                   'City', 'CountyOrParish', 'PostalCode', 'PropertySubType',
                   'ListOfficeName', 'ListAgentFullName', 'MlsStatus']

listing_tableau = listing[listing_columns].copy()
listing_tableau['PostalCode'] = listing_tableau['PostalCode'].str[:5]

listing_tableau.to_csv(folder + r'\listing_for_tableau.csv', index=False)
print("Listing for Tableau:", listing_tableau.shape)

sold = pd.read_csv(folder + r'\sold_for_tableau.csv', low_memory=False)
listing = pd.read_csv(folder + r'\listing_for_tableau.csv', low_memory=False)

sold['RecordType'] = 'Sold'
listing['RecordType'] = 'Listing'

listing = listing.rename(columns={'ListingContractDate': 'ListingDate'})
listing['any_outlier_flag'] = True

both = pd.concat([sold, listing], ignore_index=True)
both.to_csv(folder + r'\market_for_tableau.csv', index=False)
print(both['RecordType'].value_counts())
