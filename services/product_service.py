"""
Government-approved products, fertilizers, pesticides, and bio-inputs mapping.
Maps crop diseases, pests, and nutrient deficiencies to official government subsidized products,
dosage recommendations, application safety instructions, and subsidy schemes.
"""

GOVT_PRODUCT_CATALOG = {
    "early_blight": [
        {
            "id": "prod_eb_1",
            "name": "Copper Oxychloride 50% WP",
            "type": "Govt Subsidized Fungicide",
            "target_issue": "Early Blight (Patti Jhulsa)",
            "dosage": "2.0 - 2.5 g per liter of water",
            "gov_scheme": "National Food Security Mission (NFSM) - 50% Agrochemical Subsidy",
            "price_info": "₹180 / 500g (Govt Price)",
            "safety_instructions": "Spray during early morning or late evening. Wear mask and gloves.",
            "application_window": "Spray within 24-48 hours of symptom notice.",
            "is_organic": False,
        },
        {
            "id": "prod_eb_2",
            "name": "Chlorothalonil 75% WP",
            "type": "Contact Protective Fungicide",
            "target_issue": "Early Blight",
            "dosage": "2.0 g per liter of water",
            "gov_scheme": "PM-Kisan Agrochemical Subsidy Scheme",
            "price_info": "₹220 / 500g",
            "safety_instructions": "Avoid spraying if rainfall is expected within 4 hours.",
            "application_window": "Repeat spray after 10-12 days if humidity remains high.",
            "is_organic": False,
        }
    ],
    "late_blight": [
        {
            "id": "prod_lb_1",
            "name": "Metalaxyl 8% + Mancozeb 64% WP (Krilaxyl / Ridomil)",
            "type": "Systemic + Contact Emergency Fungicide",
            "target_issue": "Late Blight (Tevra Jhulsa)",
            "dosage": "2.5 g per liter of water",
            "gov_scheme": "Emergency Plant Protection Assistance Scheme",
            "price_info": "₹340 / 500g",
            "safety_instructions": "High urgency. Ensure thorough coverage of both upper & lower leaf surfaces.",
            "application_window": "Apply immediately within 24 hours of alert.",
            "is_organic": False,
        },
        {
            "id": "prod_lb_2",
            "name": "Cymoxanil 8% + Mancozeb 64% WP",
            "type": "Curative & Protective Fungicide",
            "target_issue": "Late Blight",
            "dosage": "2.0 g per liter of water",
            "gov_scheme": "State Dept of Agriculture Crop Protection Drive",
            "price_info": "₹310 / 500g",
            "safety_instructions": "Drain standing field water prior to spraying.",
            "application_window": "Follow up with a protective contact spray in 7 days.",
            "is_organic": False,
        }
    ],
    "powdery_mildew": [
        {
            "id": "prod_pm_1",
            "name": "Wettable Sulfur 80% WP",
            "type": "Eco-Friendly Fungicide & Acaricide",
            "target_issue": "Powdery Mildew (Safed Fafundi)",
            "dosage": "3.0 g per liter of water",
            "gov_scheme": "Paramparagat Krishi Vikas Yojana (PKVY)",
            "price_info": "₹120 / kg (Govt Controlled Price)",
            "safety_instructions": "Do not apply when temperature exceeds 35°C to prevent leaf burn.",
            "application_window": "Apply at first sign of white powdery spots.",
            "is_organic": True,
        },
        {
            "id": "prod_pm_2",
            "name": "Neem Oil 1500 PPM (Cold Pressed)",
            "type": "Govt Approved Botanical Bio-Pesticide",
            "target_issue": "Powdery Mildew & Aphids",
            "dosage": "5 ml + 1 ml liquid soap per liter of water",
            "gov_scheme": "National Mission on Sustainable Agriculture (NMSA)",
            "price_info": "₹190 / 500ml",
            "safety_instructions": "Safe for honeybees and beneficial insects.",
            "application_window": "Spray weekly during humid, overcast periods.",
            "is_organic": True,
        }
    ],
    "leaf_spot": [
        {
            "id": "prod_ls_1",
            "name": "Carbendazim 50% WP (Bavistin)",
            "type": "Broad Spectrum Systemic Fungicide",
            "target_issue": "Cercospora / Alternaria Leaf Spot",
            "dosage": "1.0 g per liter of water",
            "gov_scheme": "Rashtriya Krishi Vikas Yojana (RKVY)",
            "price_info": "₹160 / 250g",
            "safety_instructions": "Do not mix with strongly alkaline materials.",
            "application_window": "Spray at 14-day intervals upon disease detection.",
            "is_organic": False,
        },
        {
            "id": "prod_ls_2",
            "name": "Mancozeb 75% WP (Indofil M-45)",
            "type": "Protective Multi-Site Fungicide",
            "target_issue": "Leaf Spot & Rust",
            "dosage": "2.5 g per liter of water",
            "gov_scheme": "National Food Security Mission (NFSM)",
            "price_info": "₹210 / 500g",
            "safety_instructions": "Store in dry place away from direct heat.",
            "application_window": "Apply before rain to prevent spore germination.",
            "is_organic": False,
        }
    ],
    "bacterial_blight": [
        {
            "id": "prod_bb_1",
            "name": "Streptocycline (Streptomycin + Tetracycline)",
            "type": "Agricultural Antibiotic / Bactericide",
            "target_issue": "Bacterial Blight / Leaf Streak",
            "dosage": "6 g per 60 liters water + 30 g Copper Oxychloride",
            "gov_scheme": "Horticulture Mission Subsidized Plant Protection",
            "price_info": "₹45 / 6g sachet",
            "safety_instructions": "Avoid working in wet fields to prevent bacterial spread.",
            "application_window": "Apply immediately after pruning or storm damage.",
            "is_organic": False,
        }
    ],
    "rust": [
        {
            "id": "prod_rst_1",
            "name": "Propiconazole 25% EC (Tilt)",
            "type": "Systemic Triazole Fungicide",
            "target_issue": "Rust (Jang Rog)",
            "dosage": "1.0 ml per liter of water",
            "gov_scheme": "NFSM Pulses & Wheat Subsidized Input Scheme",
            "price_info": "₹280 / 250ml",
            "safety_instructions": "Remove nearby wild weeds that host fungal spores.",
            "application_window": "Single spray at initial pustule formation.",
            "is_organic": False,
        }
    ],
    "nutrient_deficiency": [
        {
            "id": "prod_nut_1",
            "name": "Neem Coated Urea (Govt Subsidized)",
            "type": "Nitrogenous Fertilizer",
            "target_issue": "Nitrogen Deficiency & Slow Growth",
            "dosage": "45 kg / acre top dressing (Split Application)",
            "gov_scheme": "PM Fertilizer Subsidy (DBT Statutory Price)",
            "price_info": "₹266.50 / 45kg bag (Statutory Govt Price)",
            "safety_instructions": "Apply when soil has adequate moisture after irrigation.",
            "application_window": "Apply during vegetative growth phase (15-45 days).",
            "is_organic": False,
        },
        {
            "id": "prod_nut_2",
            "name": "Water Soluble NPK 19-19-19",
            "type": "Balanced Micro & Macro Foliar Fertilizer",
            "target_issue": "General Nutrient Deficiency & Leaf Yellowing",
            "dosage": "5.0 g per liter of water (Foliar Spray)",
            "gov_scheme": "Micro-Irrigation & Fertigation Subsidy",
            "price_info": "₹150 / kg",
            "safety_instructions": "Spray during cool morning or evening hours for maximum absorption.",
            "application_window": "Repeat every 15 days during active growth.",
            "is_organic": False,
        },
        {
            "id": "prod_nut_3",
            "name": "Micronutrient Mixture (Zinc + Iron + Boron + Manganese)",
            "type": "Soil Health Micronutrient Supplement",
            "target_issue": "Zinc & Iron Chlorosis (Yellowing)",
            "dosage": "2.5 g per liter of water",
            "gov_scheme": "Soil Health Card Scheme Subsidized Input",
            "price_info": "₹180 / kg",
            "safety_instructions": "Combats soil micronutrient depletion.",
            "application_window": "Apply at early vegetative stage.",
            "is_organic": True,
        }
    ],
    "healthy": [
        {
            "id": "prod_h_1",
            "name": "Azotobacter + PSB Bio-Fertilizer Consortium",
            "type": "Govt Organic Nitrogen-Fixing & Phosphate Bio-Input",
            "target_issue": "Soil Fertility Maintenance",
            "dosage": "200 g / acre seed treatment or 2 L / acre soil application",
            "gov_scheme": "Paramparagat Krishi Vikas Yojana (PKVY 100% Organic Subsidy)",
            "price_info": "₹90 / bottle (Govt Bio-Lab Price)",
            "safety_instructions": "Store in cool shade away from direct sunlight & chemical fertilizers.",
            "application_window": "Apply during sowing or early root growth.",
            "is_organic": True,
        },
        {
            "id": "prod_h_2",
            "name": "Trichoderma Viride Bio-Control Agent",
            "type": "Biological Fungicide & Root Health Booster",
            "target_issue": "Root Rot & Soil-Borne Disease Prevention",
            "dosage": "1 kg / acre mixed with 100kg Well-Rotted FYM / Compost",
            "gov_scheme": "National Mission on Organic Farming (NMOF)",
            "price_info": "₹110 / kg",
            "safety_instructions": "Maintains beneficial soil microflora.",
            "application_window": "Apply to soil before planting or after first irrigation.",
            "is_organic": True,
        }
    ]
}


def get_mapped_products(disease_label):
    """Returns government-approved products mapped to a specific disease/issue."""
    label = disease_label or "healthy"
    return GOVT_PRODUCT_CATALOG.get(label, GOVT_PRODUCT_CATALOG["healthy"])


def get_all_products():
    """Returns flattened catalog of all government products."""
    all_prods = []
    for issue, prods in GOVT_PRODUCT_CATALOG.items():
        for p in prods:
            item = dict(p)
            item["issue_category"] = issue
            all_prods.append(item)
    return all_prods
