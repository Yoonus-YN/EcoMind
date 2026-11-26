"""Sri Lanka-specific defaults and reference data for EcoMind AI.

Appliance wattages are editable planning estimates, not manufacturer specifications.
"""
from __future__ import annotations

COUNTRY = {
    "code": "LK",
    "name": "Sri Lanka",
    "currency": "LKR",
    "currency_symbol": "Rs.",
    "timezone": "Asia/Colombo",
    "locale": "en-LK",
    "utc_offset_note": "Sri Lanka Standard Time (UTC+05:30)",
}

PROVINCES_AND_DISTRICTS: dict[str, list[str]] = {
    "Central Province": ["Kandy", "Matale", "Nuwara Eliya"],
    "Eastern Province": ["Ampara", "Batticaloa", "Trincomalee"],
    "North Central Province": ["Anuradhapura", "Polonnaruwa"],
    "Northern Province": ["Jaffna", "Kilinochchi", "Mannar", "Mullaitivu", "Vavuniya"],
    "North Western Province": ["Kurunegala", "Puttalam"],
    "Sabaragamuwa Province": ["Kegalle", "Ratnapura"],
    "Southern Province": ["Galle", "Hambantota", "Matara"],
    "Uva Province": ["Badulla", "Monaragala"],
    "Western Province": ["Colombo", "Gampaha", "Kalutara"],
}

UTILITY_PROVIDERS = ["CEB", "LECO"]
BUILDING_TYPES = [
    {"value": "household", "label": "Household / Home"},
    {"value": "apartment", "label": "Apartment"},
    {"value": "university", "label": "University / Campus"},
    {"value": "school", "label": "School"},
    {"value": "office", "label": "Office"},
    {"value": "shop", "label": "Shop / Retail"},
    {"value": "small_business", "label": "Small business"},
    {"value": "hotel", "label": "Hotel / Guesthouse"},
    {"value": "religious", "label": "Religious / Community building"},
    {"value": "government", "label": "Government building"},
    {"value": "agriculture", "label": "Agricultural facility"},
]

LANGUAGES = [
    {"value": "en", "label": "English"},
    {"value": "si", "label": "සිංහල"},
    {"value": "ta", "label": "தமிழ்"},
]

# Typical planning estimates only. Users should replace rated power/hours with
# the values on their own appliance labels and actual usage patterns.
APPLIANCE_PRESETS = [
    {"id": "ceiling_fan", "name": "Ceiling fan", "name_si": "සිවිලිම් විදුලි පංකාව", "name_ta": "மின்விசிறி", "category": "Cooling", "power_watts": 60, "hours_per_day": 8, "flexible_schedule": True},
    {"id": "table_fan", "name": "Table fan", "name_si": "මේස විදුලි පංකාව", "name_ta": "மேசை மின்விசிறி", "category": "Cooling", "power_watts": 45, "hours_per_day": 6, "flexible_schedule": True},
    {"id": "led_bulb", "name": "LED bulb", "name_si": "LED බල්බය", "name_ta": "LED மின்விளக்கு", "category": "Lighting", "power_watts": 9, "hours_per_day": 5, "flexible_schedule": True},
    {"id": "refrigerator", "name": "Refrigerator", "name_si": "ශීතකරණය", "name_ta": "குளிர்சாதனப் பெட்டி", "category": "Kitchen", "power_watts": 150, "hours_per_day": 10, "flexible_schedule": False},
    {"id": "rice_cooker", "name": "Rice cooker", "name_si": "බත් උයන උපකරණය", "name_ta": "மின்சாதம் சமைப்பான்", "category": "Kitchen", "power_watts": 700, "hours_per_day": 1, "flexible_schedule": True},
    {"id": "electric_kettle", "name": "Electric kettle", "name_si": "විදුලි කේතලය", "name_ta": "மின்கெத்தல்", "category": "Kitchen", "power_watts": 1500, "hours_per_day": 0.2, "flexible_schedule": True},
    {"id": "washing_machine", "name": "Washing machine", "name_si": "රෙදි සෝදන යන්ත්‍රය", "name_ta": "சலவை இயந்திரம்", "category": "Laundry", "power_watts": 500, "hours_per_day": 1, "flexible_schedule": True},
    {"id": "electric_iron", "name": "Electric iron", "name_si": "විදුලි ඉස්ත්‍රික්කය", "name_ta": "மின்இஸ்திரி", "category": "Household", "power_watts": 1000, "hours_per_day": 0.3, "flexible_schedule": True},
    {"id": "water_pump", "name": "Water pump", "name_si": "ජල පොම්පය", "name_ta": "நீர்ப்பம்பி", "category": "Water", "power_watts": 750, "hours_per_day": 0.7, "flexible_schedule": True},
    {"id": "air_conditioner", "name": "Air conditioner", "name_si": "වායු සමීකරණ යන්ත්‍රය", "name_ta": "குளிரூட்டி", "category": "Cooling", "power_watts": 1200, "hours_per_day": 4, "flexible_schedule": True},
    {"id": "television", "name": "LED television", "name_si": "LED රූපවාහිනිය", "name_ta": "LED தொலைக்காட்சி", "category": "Electronics", "power_watts": 100, "hours_per_day": 4, "flexible_schedule": True},
    {"id": "router", "name": "Wi-Fi router", "name_si": "Wi-Fi රවුටරය", "name_ta": "Wi-Fi திசைவி", "category": "Electronics", "power_watts": 12, "hours_per_day": 24, "flexible_schedule": False},
    {"id": "laptop", "name": "Laptop", "name_si": "ලැප්ටොප් පරිගණකය", "name_ta": "மடிக்கணினி", "category": "Electronics", "power_watts": 65, "hours_per_day": 6, "flexible_schedule": True},
    {"id": "desktop_pc", "name": "Desktop computer", "name_si": "ඩෙස්ක්ටොප් පරිගණකය", "name_ta": "மேசைக் கணினி", "category": "Electronics", "power_watts": 200, "hours_per_day": 6, "flexible_schedule": True},
]

DEFAULT_REGION_SETTINGS = {
    "country_code": "LK",
    "country": "Sri Lanka",
    "currency": "LKR",
    "timezone": "Asia/Colombo",
    "locale": "en-LK",
    "language": "en",
    "utility_provider": "CEB",
    "province": "",
    "district": "",
    "building_type": "household",
    "customer_category": "domestic",
    "tariff_mode": "block",
}
