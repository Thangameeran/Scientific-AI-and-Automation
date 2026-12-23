"""Generate fictional measurements for the provenance demonstration only."""
import csv
import json
from pathlib import Path
from statistics import mean

root = Path(__file__).resolve().parent / 'synthetic_inputs'
root.mkdir(exist_ok=True)
rows = [('SYN_A', 2), ('SYN_B', 4), ('SYN_C', 6), ('SYN_D', 8)]
with (root / 'measurements.csv').open('w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f, lineterminator='\n')
    writer.writerow(['fictional_id', 'value'])
    writer.writerows(rows)
(root / 'summary.json').write_text(json.dumps({'synthetic': True, 'n': len(rows), 'mean': mean(v for _, v in rows)}, indent=2) + '\n', encoding='utf-8')
(root / 'context.txt').write_text('Fictional demonstration; not experimental observations.\n', encoding='utf-8')
entries = [
    {'path': 'measurements.csv', 'role': 'input', 'description': 'Four invented measurements'},
    {'path': 'summary.json', 'role': 'output', 'description': 'Arithmetic summary of invented values'},
    {'path': 'context.txt', 'role': 'documentation', 'description': 'Synthetic example context'}]
(root.parent / 'synthetic_entries.json').write_text(json.dumps(entries, indent=2) + '\n', encoding='utf-8')
