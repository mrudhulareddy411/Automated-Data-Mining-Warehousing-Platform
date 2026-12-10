import requests, os

base_url = 'http://127.0.0.1:5000'
s = requests.Session()

file_path = 'automated_data_platform/sample_data/healthcare_hospital_admissions.csv'
if not os.path.exists(file_path):
    file_path = 'sample_data/healthcare_hospital_admissions.csv'

print('File to upload exists:', os.path.exists(file_path))
with open(file_path, 'rb') as f:
    r = s.post(f'{base_url}/upload/file', files={'dataset_file': f})
    print('Upload status:', r.status_code, r.url)

r_etl = s.post(f'{base_url}/etl/run', data={'missing_strategy': 'mean_mode', 'remove_duplicates': 'on', 'load_warehouse': 'on'})
print('ETL Run status:', r_etl.status_code, r_etl.url)

r_wh = s.get(f'{base_url}/warehouse')
print('Warehouse status:', r_wh.status_code)
content = r_wh.text
checks = [
    'Fact_Hospital_Admissions',
    'Dim_Patient',
    'Dim_Department_Service',
    'Dim_Hospital_Branch',
    'Dim_Admission_Time',
    'treatment_cost',
    'insurance_covered',
    'length_of_stay_days',
    'Healthcare & Hospital Analytics'
]
all_passed = True
for chk in checks:
    present = chk in content
    print(f'Check "{chk}":', present)
    if not present:
        all_passed = False

if all_passed:
    print('ALL DYNAMIC CHECKS PASSED!')
else:
    print('SOME CHECKS FAILED')
