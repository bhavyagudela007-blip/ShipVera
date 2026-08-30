"""
ATA Spec 100 Chapter Reference Data
------------------------------------
Idi standard ATA chapters (aircraft-model agnostic, industry standard)
Real project lo idi OEM manual (Boeing 737 AMM) nunchi pull cheyali.
Ippudu MVP kosam common chapters + sample task code ranges pettam.
"""

# ATA Chapter -> (Description, Valid Task Code Prefix Range)
ATA_CHAPTERS = {
    "21": {"name": "Air Conditioning", "task_range": (21000, 21999)},
    "22": {"name": "Auto Flight", "task_range": (22000, 22999)},
    "23": {"name": "Communications", "task_range": (23000, 23999)},
    "24": {"name": "Electrical Power", "task_range": (24000, 24999)},
    "25": {"name": "Equipment/Furnishings", "task_range": (25000, 25999)},
    "26": {"name": "Fire Protection", "task_range": (26000, 26999)},
    "27": {"name": "Flight Controls", "task_range": (27000, 27999)},
    "28": {"name": "Fuel", "task_range": (28000, 28999)},
    "29": {"name": "Hydraulic Power", "task_range": (29000, 29999)},
    "30": {"name": "Ice and Rain Protection", "task_range": (30000, 30999)},
    "32": {"name": "Landing Gear", "task_range": (32000, 32999)},
    "34": {"name": "Navigation", "task_range": (34000, 34999)},
    "35": {"name": "Oxygen", "task_range": (35000, 35999)},
    "36": {"name": "Pneumatic", "task_range": (36000, 36999)},
    "49": {"name": "Airborne Auxiliary Power (APU)", "task_range": (49000, 49999)},
    "52": {"name": "Doors", "task_range": (52000, 52999)},
    "53": {"name": "Fuselage", "task_range": (53000, 53999)},
    "56": {"name": "Windows", "task_range": (56000, 56999)},
    "57": {"name": "Wings", "task_range": (57000, 57999)},
    "71": {"name": "Power Plant", "task_range": (71000, 71999)},
    "72": {"name": "Engine", "task_range": (72000, 72999)},
    "73": {"name": "Engine Fuel and Control", "task_range": (73000, 73999)},
    "79": {"name": "Oil", "task_range": (79000, 79999)},
    "80": {"name": "Starting", "task_range": (80000, 80999)},
}

# Which ATA chapters are valid/applicable for which aircraft model.
# Real project lo idi OEM applicability matrix nunchi build cheyali.
MODEL_APPLICABILITY = {
    "B737": {
        "valid_chapters": list(ATA_CHAPTERS.keys()),  # 737 supports all listed chapters
        "not_applicable": [],  # e.g. some chapters unique to other models
    },
    "A320": {
        # Example: A320 doesn't use "49" APU code the same way in this demo,
        # and doesn't have "80" (Starting) as a separate chapter in this simplified set.
        "valid_chapters": [c for c in ATA_CHAPTERS if c not in ("80",)],
        "not_applicable": ["80"],
    },
}
