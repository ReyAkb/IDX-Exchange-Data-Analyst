import pandas as pd


# ---------- Settings ----------

folder = r'C:\Users\oybek\Downloads\IDX\csv'   # folder with the CSV files

# Core columns are kept even if many values are missing (the handbook says to do this)
core_columns = ['ClosePrice', 'CloseDate', 'PurchaseContractDate', 'ContractStatusChangeDate',
                'ListingContractDate', 'ListPrice', 'LivingArea', 'Latitude', 'Longitude']


# ---------- Load the data ----------

# Listing Residential data with the mortgage rate (Week 3)
listing = pd.read_csv(folder + r'\listings_with_rates.csv', low_memory=False)
rows_start = len(listing)
print("Rows loaded:", rows_start)   # should be 522,931


# ---------- Drop the repeated (.1) columns ----------

# The raw listing files repeat 11 column names in the header, and pandas renames the copies to .1
duplicate_columns = [col for col in listing.columns if col.endswith('.1')]
print("\nDuplicate columns:", duplicate_columns)

listing = listing.drop(columns=duplicate_columns)
print("Columns left after dropping duplicates:", listing.shape[1])   # should be 75


# ---------- Listing status check ----------

# Most listings have not closed, so many close fields are empty
print("\nListing status:\n", listing['MlsStatus'].value_counts(dropna=False))


# ---------- Convert date columns ----------

date_columns = ['CloseDate', 'PurchaseContractDate', 'ListingContractDate', 'ContractStatusChangeDate']

for col in date_columns:
    listing[col] = pd.to_datetime(listing[col], errors='coerce')

print("\nData types after conversion:\n", listing[date_columns].dtypes)
print("\nMissing dates after conversion:\n", listing[date_columns].isnull().sum())


# ---------- Drop columns that are more than 90% missing ----------

missing_percent = listing.isnull().mean() * 100
print("\nMissing % of key columns:\n", missing_percent[['ClosePrice', 'CloseDate', 'PurchaseContractDate', 'DaysOnMarket']])

drop_columns = missing_percent[missing_percent > 90].index.tolist()
drop_columns = [c for c in drop_columns if c not in core_columns]

print("\nColumns to drop (more than 90% missing):", len(drop_columns))
print(drop_columns)

listing = listing.drop(columns=drop_columns)


# ---------- Convert numeric columns ----------

numeric_columns = ['ClosePrice', 'ListPrice', 'OriginalListPrice', 'LivingArea', 'LotSizeAcres',
                   'BedroomsTotal', 'BathroomsTotalInteger', 'DaysOnMarket', 'YearBuilt']

for col in numeric_columns:
    listing[col] = pd.to_numeric(listing[col], errors='coerce')

print("\nData types after numeric conversion:\n", listing[numeric_columns].dtypes)


# ---------- Invalid numeric values ----------

# Count each problem first
print("\nClosePrice <= 0:", (listing['ClosePrice'] <= 0).sum())
print("ListPrice <= 0:", (listing['ListPrice'] <= 0).sum())
print("LivingArea <= 0:", (listing['LivingArea'] <= 0).sum())
print("DaysOnMarket < 0:", (listing['DaysOnMarket'] < 0).sum())
print("BedroomsTotal < 0:", (listing['BedroomsTotal'] < 0).sum())
print("BathroomsTotalInteger < 0:", (listing['BathroomsTotalInteger'] < 0).sum())

# These values cannot be real, so the rows are removed
invalid_rows = ((listing['ClosePrice'] <= 0) | (listing['ListPrice'] <= 0) | (listing['LivingArea'] <= 0) |
                (listing['DaysOnMarket'] < 0) | (listing['BedroomsTotal'] < 0) |
                (listing['BathroomsTotalInteger'] < 0))
print("\nInvalid rows to remove:", invalid_rows.sum())

listing = listing[~invalid_rows].copy()
print("Rows remaining after removing invalid values:", len(listing))


# ---------- Date order flags (flagged only, not removed) ----------

# If a date is missing, the comparison is False, so the row is not flagged
# (many listings have no CloseDate, so the close date checks only apply to listings that closed)
listing['listing_after_close_flag'] = listing['ListingContractDate'] > listing['CloseDate']
listing['purchase_after_close_flag'] = listing['PurchaseContractDate'] > listing['CloseDate']

# True if any date is out of order (listing -> purchase -> close)
listing['negative_timeline_flag'] = ((listing['ListingContractDate'] > listing['PurchaseContractDate']) |
                                     (listing['PurchaseContractDate'] > listing['CloseDate']) |
                                     (listing['ListingContractDate'] > listing['CloseDate']))

print("\nListing after close:", listing['listing_after_close_flag'].sum())
print("Purchase after close:", listing['purchase_after_close_flag'].sum())
print("Negative timeline:", listing['negative_timeline_flag'].sum())


# ---------- Geographic flags (flagged only, not removed) ----------

listing['missing_coordinates_flag'] = listing['Latitude'].isnull() | listing['Longitude'].isnull()
listing['zero_coordinates_flag'] = (listing['Latitude'] == 0) | (listing['Longitude'] == 0)
listing['positive_longitude_flag'] = listing['Longitude'] > 0   # longitude should be negative in California

# Out of state flag: the state is not CA OR the coordinates are outside the California box
has_coordinates = ~listing['missing_coordinates_flag']
state_not_ca = listing['StateOrProvince'] != 'CA'
state_missing = listing['StateOrProvince'].isnull()
outside_california = has_coordinates & ((listing['Longitude'] > -114.1312) | (listing['Longitude'] < -124.4096) |
                                        (listing['Latitude'] < 32.5343) | (listing['Latitude'] > 42.0095))
listing['out_of_state_flag'] = outside_california | state_not_ca

print("\nGeographic validation counts:")
print("Missing coordinates:", listing['missing_coordinates_flag'].sum())
print("Zero coordinates:", listing['zero_coordinates_flag'].sum())
print("Positive longitude:", listing['positive_longitude_flag'].sum())
print("Out of state:", listing['out_of_state_flag'].sum())

print("\nOut of state breakdown:")
print("State is not CA:", state_not_ca.sum())
print("  - state is missing:", state_missing.sum())
print("  - state is another value:", (state_not_ca & ~state_missing).sum())
print("Coordinates outside the California box:", outside_california.sum())
print("In both groups:", (state_not_ca & outside_california).sum())

print("\nTop state values:\n", listing['StateOrProvince'].value_counts(dropna=False).head())


# ---------- Save ----------

print("\nRows: start =", rows_start, "| final =", len(listing))

listing.to_csv(folder + r'\listing_cleaned_with_rates.csv', index=False)
print("File saved.")


# ---------- Summary of Week 5 ----------

# Method
# - Loaded the listing Residential data with the mortgage rate (Week 3).
# - Dropped the 11 repeated (.1) columns, converted the date and numeric columns,
#   and dropped columns that were more than 90% missing (core columns are always kept).
# - Removed rows with invalid values. Date and coordinate problems were only flagged, not removed.

# Duplicate columns
# - All raw listing files have 11 column names repeated in the header
#   (BuyerOfficeName, CloseDate, DaysOnMarket, Latitude, ListAgentFirstName, ListAgentLastName,
#   ListPrice, LivingArea, Longitude, PropertyType, UnparsedAddress).
# - Pandas renamed the second copies to .1. The values matched the main columns
#   (only 1 row differed, in BuyerOfficeName), so I dropped the .1 copies and kept the originals.
#   75 columns were left after that.

# Row counts
# - Started with 522,931 rows.
# - Removed 367 rows with invalid values, so 522,564 rows are left.
#   (346 rows had LivingArea <= 0, 21 rows had DaysOnMarket < 0)
# - No row had ClosePrice <= 0, ListPrice <= 0, or a negative number of bedrooms or bathrooms.

# Columns
# - Dropped 13 columns that were more than 90% empty.
# - Kept the core columns even if many values are missing (the handbook says to do this).

# Listing status
# - Closed: 122,435 | Active: 272,296 | Pending: 84,665
#   ActiveUnderContract: 41,358 | ComingSoon: 1,810
# - Most listings have not closed yet, so CloseDate is about 73% missing.

# Missing dates
# - CloseDate: 379,433 missing
# - PurchaseContractDate: 280,340 missing
# - ContractStatusChangeDate: 6,106 missing
# - ListingContractDate: none missing

# Date order checks (flagged only, not deleted)
# - listing_after_close_flag: 71 rows
# - purchase_after_close_flag: 243 rows
# - negative_timeline_flag: 499 rows
#   This flag is True when the dates are in the wrong order (listing -> purchase -> close).
#   If a date is missing, the row is not flagged, so the close date checks only apply to listings that closed.

# Coordinate checks (flagged only, not deleted)
# - Missing latitude or longitude: 73,194 rows (about 14%)
# - Latitude or longitude equal to 0: 64 rows
# - Positive longitude: 71 rows
# - Out of state or outside the California area: 346 rows
#   - 197 rows have a state that is not CA (51 of them have a missing state)
#   - 303 rows have coordinates outside the California box
#   - 154 rows are in both groups, so 43 + 149 + 154 = 346
#   - Rows with a missing state are flagged only because the state is unknown.
