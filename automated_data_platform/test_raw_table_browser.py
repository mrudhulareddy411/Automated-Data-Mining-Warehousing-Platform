import requests

base_url = 'http://127.0.0.1:5000'
s = requests.Session()

# 1. Fetch warehouse table browser for warehouse_dataset_raw
r_raw = s.get(f'{base_url}/warehouse?table=warehouse_dataset_raw')
print('Raw table browser status:', r_raw.status_code)
html = r_raw.text
checks = ['Patient_ID', 'Admission_Date', 'Patient_Name', 'Department', 'Treatment_Cost', 'Insurance_Covered']
for chk in checks:
    print(f'Column "{chk}" in table browser:', chk in html)

# 2. Fetch warehouse table browser for fact_sales
r_fact = s.get(f'{base_url}/warehouse?table=fact_sales')
print('Fact table status:', r_fact.status_code)
print('Fact table rows present:', 'sales_id' in r_fact.text)
