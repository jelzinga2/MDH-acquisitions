# Chicago Listing Intake + Screen (v1)

1. Fill `data/templates/listing_intake_template.csv` from broker MLS export.
2. Run:

```powershell
$env:PYTHONPATH='c:\Users\Jack Elzinga\projects\acquisitions\src'
python "c:\Users\Jack Elzinga\projects\acquisitions\src\pipeline\chicago_screen.py"
```

3. Review output file:
- `data/templates/chicago_screen_results.csv`

This is a basic buy-box gate. Next version should add:
- property-type normalization
- dedupe by parcel/geocode/address hash
- preliminary underwriting score pre-sort
- confidence and data completeness flags
