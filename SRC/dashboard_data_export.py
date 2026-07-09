import pandas as pd
import os

# Define source and destination file mappings.
# Each mapping contains (source_path, destination_path, description)
file_mappings = [
    ('DATA/CLEANED/skill_demand.csv', 'TABLEAU/skills.csv', 'Skill demand data'),
    ('DATA/CLEANED/skill_salary_premium.csv', 'TABLEAU/skill_salary.csv', 'Skill salary premium data'),
    ('DATA/CLEANED/company_salary_summary.csv', 'TABLEAU/companies.csv', 'Company salary summary data'),
    ('DATA/CLEANED/location_salary_summary.csv', 'TABLEAU/locations.csv', 'Location salary summary data'),
]

# Ensure TABLEAU directory exists
os.makedirs('TABLEAU', exist_ok=True)

# Track successful exports
exported_count = 0
failed_count = 0

print('=' * 60)
print('DASHBOARD DATA EXPORT')
print('=' * 60)
print()

# Export each file
for source, destination, description in file_mappings:
    try:
        # Read the source CSV file
        df = pd.read_csv(source)
        
        # Write to destination CSV file
        df.to_csv(destination, index=False)
        
        print(f"✓ {description}")
        print(f"  Source: {source}")
        print(f"  Destination: {destination}")
        print(f"  Records: {len(df)}")
        print()
        
        exported_count += 1
        
    except FileNotFoundError:
        print(f"✗ ERROR: {source} not found")
        failed_count += 1
        print()
    except Exception as e:
        print(f"✗ ERROR processing {source}: {str(e)}")
        failed_count += 1
        print()

# Print summary
print('=' * 60)
print('EXPORT SUMMARY')
print('=' * 60)
print(f"Successfully exported: {exported_count} files")
if failed_count > 0:
    print(f"Failed: {failed_count} files")
print()
print('Exported files in TABLEAU/:')
if os.path.exists('TABLEAU'):
    for file in sorted(os.listdir('TABLEAU')):
        if file.endswith('.csv'):
            file_path = os.path.join('TABLEAU', file)
            file_size = os.path.getsize(file_path)
            print(f"  - {file} ({file_size} bytes)")
print('=' * 60)
