# Aircraft Maintenance Document Validator (MVP)

Rule-based validator for aircraft maintenance task cards — checks:
1. Task code format correctness (`XX-XXX-XX`)
2. ATA chapter validity
3. Aircraft model ↔ ATA chapter applicability match
4. Missing required fields
5. Task code prefix vs stated chapter mismatch

## Files
- `ata_reference.py` — ATA chapter reference data + aircraft model applicability matrix
- `sample_documents.py` — sample task card data (simulates OCR/PDF-extracted input)
- `validator.py` — core rule-based validation engine
- `run_report.py` — runs validation on sample data, prints report

## Run locally
```
python3 run_report.py
```

## Next steps (roadmap)
- [ ] Replace `sample_documents.py` with real OCR/PDF extraction pipeline
- [ ] Expand `ata_reference.py` with full OEM manual data (per aircraft model)
- [ ] Add RAG/LLM semantic layer to cross-check task descriptions against
      actual AMM (Aircraft Maintenance Manual) text, not just codes
- [ ] Build web dashboard (upload document → see validation report)
- [ ] Add audit trail / human sign-off workflow (required for real aviation use)

## Important
This is a **first-pass automated check only**. All FAIL/REVIEW results
must be verified by a certified maintenance inspector before any sign-off.
Not a replacement for certified human review — aviation maintenance is
safety-critical and regulated (FAA/EASA/DGCA).
