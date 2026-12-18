import os
import pandas as pd


# ---------- Settings ----------

folder = r'C:\Users\oybek\Downloads\IDX\csv'   # folder with the monthly CSV files

# Data covers Jan 2024 to Apr 2026 (the latest months available on the FTP server)
START_MONTH = '202401'
END_MONTH = '202604'

all_files = os.listdir(folder)


# ---------- Sold files ----------

sold_list = []

# Keep sold files between the start and end month
for file in sorted(all_files):
    if file.startswith('CRMLSSold') and file.endswith('.csv'):
        month = file[9:15]   # works for CRMLSSold202401.csv and CRMLSSold202401_filled.csv

        if month >= START_MONTH and month <= END_MONTH:
            df = pd.read_csv(os.path.join(folder, file), low_memory=False)
            sold_list.append(df)

print("Sold files loaded:", len(sold_list))   # should be 28

# Rows before concat (add up the rows of every monthly file)
sold_rows_before = 0
for df in sold_list:
    sold_rows_before += len(df)
print("Sold rows before concatenation:", sold_rows_before)

# Put all months together
sold = pd.concat(sold_list, ignore_index=True)
print("Sold rows after concatenation:", len(sold))


# ---------- Listing files ----------

listing_list = []

# Keep listing files between the start and end month
for file in sorted(all_files):
    if file.startswith('CRMLSListing') and file.endswith('.csv'):
        month = file[12:18]   # CRMLSListing is 12 characters long

        if month >= START_MONTH and month <= END_MONTH:
            df = pd.read_csv(os.path.join(folder, file), low_memory=False)
            listing_list.append(df)

print("\nListing files loaded:", len(listing_list))   # should be 28

listing_rows_before = 0
for df in listing_list:
    listing_rows_before += len(df)
print("Listing rows before concatenation:", listing_rows_before)

listing = pd.concat(listing_list, ignore_index=True)
print("Listing rows after concatenation:", len(listing))


# ---------- Check that no rows were lost ----------

print("\nSold rows match:", sold_rows_before == len(sold))
print("Listing rows match:", listing_rows_before == len(listing))


# ---------- Property types (before filtering) ----------

print("\nSold property types:\n", sold['PropertyType'].value_counts(dropna=False))
print("\nSold property type share (%):\n",
      (sold['PropertyType'].value_counts(dropna=False, normalize=True) * 100).round(2))

print("\nListing property types:\n", listing['PropertyType'].value_counts(dropna=False))
print("\nListing property type share (%):\n",
      (listing['PropertyType'].value_counts(dropna=False, normalize=True) * 100).round(2))


# ---------- Filter to Residential ----------

sold_residential = sold[sold['PropertyType'] == 'Residential'].copy()
listing_residential = listing[listing['PropertyType'] == 'Residential'].copy()

print("\nSold: all types =", len(sold), "| Residential =", len(sold_residential))
print("Listing: all types =", len(listing), "| Residential =", len(listing_residential))


# ---------- Save ----------

# Full datasets (all property types)
sold.to_csv(os.path.join(folder, 'sold_202401-202604.csv'), index=False)
listing.to_csv(os.path.join(folder, 'listing_202401-202604.csv'), index=False)

# Residential only
sold_residential.to_csv(os.path.join(folder, 'sold_residential_202401-202604.csv'), index=False)
listing_residential.to_csv(os.path.join(folder, 'listing_residential_202401-202604.csv'), index=False)


# ---------- Summary of Week 1 ----------

# Method
# - Loaded every monthly file from 202401 to 202604 (28 sold files and 28 listing files).
#   The latest months available on the FTP server are April 2026.
# - 7 sold months are saved as _filled files (202401, 202403 to 202407, 202501). The month is read
#   from the front of the file name, so both normal and _filled files are loaded.
# - Stacked the monthly files with pd.concat (ignore_index=True), then kept only
#   PropertyType == 'Residential'.

# Row counts
# - Sold: before concat = 615,707, after concat = 615,707 (no rows lost)
# - Sold: before Residential filter = 615,707, after = 414,054 (67.25% Residential)
# - Listing: before concat = 822,087, after concat = 822,087 (no rows lost)
# - Listing: before Residential filter = 822,087, after = 522,931 (63.61% Residential)

# Property types
# - The raw files have many property types (Residential, Land, ResidentialLease,
#   ResidentialIncome, CommercialSale, CommercialLease, ManufacturedInPark, BusinessOpportunity).
# - The listing data also has 1 row with 'Resid' and 1 row with a missing (NaN) property type.
#   The Residential filter drops them, because the handbook says to keep only 'Residential'.
# - Sold: Residential 67.25%, ResidentialLease 22.89%, Land 3.25%, ManufacturedInPark 2.71%,
#   ResidentialIncome 2.68%, CommercialSale 0.62%, CommercialLease 0.52%, BusinessOpportunity 0.07%
# - Listing: Residential 63.61%, ResidentialLease 20.78%, Land 6.49%, ResidentialIncome 3.71%,
#   ManufacturedInPark 2.85%, CommercialSale 1.35%, CommercialLease 0.89%, BusinessOpportunity 0.32%

# Notes
# - The raw listing files repeat 11 column names in the header. Pandas renames the copies to .1.
#   They are dropped in the Week 4-5 cleaning script.
