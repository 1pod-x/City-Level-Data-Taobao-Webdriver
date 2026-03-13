import requests
import os
import csv
import json
import pandas as pd
from pprint import pprint
df = pd.read_csv('/Users/Lizzy/Downloads/zipcode_district_data-2.csv')
zip_code_dict = df.groupby('city').apply(
    lambda x: x.set_index('district_name')['district_zipcode'].to_dict()
).to_dict()
for i in zip_code_dict:
 for t in  zip_code_dict.values():
  zipcode=t.values()
  for i in t.values():
   zipcode=i
   r=int(i)
   zipcode=str(r)
   print(zipcode)
   payload = {
    'source': 'amazon_search',
    'domain': 'cn',
    'geo_location':"010",
    'query':'pen',
    'parse': True
}
# Get response.
   response = requests.request(
    'POST',
    'https://realtime.oxylabs.io/v1/queries',
    auth=('Lisa730_VvsNa', 'Lisashan=730'),
    json=payload,
)
# Print prettified response to stdout.
   data=response.json()
   pprint(data)

