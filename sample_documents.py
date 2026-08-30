"""
Sample maintenance task cards.
Real project lo ivi OCR/PDF extraction nunchi vastayi (structured JSON).
Ippudu MVP kosam manual ga konni sample entries create chesam —
kondaru correct, kondaru intentional errors tho (missing/invalid/mismatch).
"""

SAMPLE_TASK_CARDS = [
    {
        "id": "TC-001",
        "aircraft_model": "B737",
        "ata_chapter": "32",
        "task_code": "32-410-00",
        "description": "Main landing gear shock strut servicing",
    },
    {
        "id": "TC-002",
        "aircraft_model": "B737",
        "ata_chapter": "80",
        "task_code": "80-100-00",
        "description": "APU starter inspection",
    },
    {
        "id": "TC-003",
        "aircraft_model": "A320",
        "ata_chapter": "80",  # invalid for A320 in our applicability matrix
        "task_code": "80-100-00",
        "description": "APU starter inspection",
    },
    {
        "id": "TC-004",
        "aircraft_model": "B737",
        "ata_chapter": "",  # missing chapter
        "task_code": "24-310-00",
        "description": "Electrical power distribution check",
    },
    {
        "id": "TC-005",
        "aircraft_model": "B737",
        "ata_chapter": "99",  # invalid chapter (not in ATA reference)
        "task_code": "99-000-00",
        "description": "Unknown system check",
    },
    {
        "id": "TC-006",
        "aircraft_model": "B737",
        "ata_chapter": "29",
        "task_code": "HYD-29-01",  # invalid code format
        "description": "Hydraulic system pressure test",
    },
    {
        "id": "TC-007",
        "aircraft_model": "A320",
        "ata_chapter": "27",
        "task_code": "27-210-00",
        "description": "Flight control surface rigging check",
    },
]
