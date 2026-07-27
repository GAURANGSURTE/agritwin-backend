"""
Combines disease diagnosis + live weather + crop growth stage into one
actionable recommendation, in English. Translation to the farmer's SMS
languages happens afterwards in services/translations.py.
"""

DISEASE_ADVICE = {
    "healthy": "Your crop looks healthy. Continue your regular watering and monitoring schedule.",
    "early_blight": "Early blight detected. Remove and destroy affected leaves. Apply a copper-based or chlorothalonil fungicide. Avoid overhead watering.",
    "late_blight": "Late blight detected - this spreads fast in wet weather. Apply a systemic fungicide (e.g. metalaxyl + mancozeb) within 24 hours and improve field drainage.",
    "powdery_mildew": "Powdery mildew detected. Spray sulfur-based or neem oil fungicide. Increase plant spacing for better airflow.",
    "leaf_spot": "Leaf spot detected. Remove infected leaves, avoid wetting foliage, and apply a recommended fungicide.",
    "bacterial_blight": "Bacterial blight detected. Avoid working in wet fields, remove infected plants, and use copper-based bactericide.",
    "rust": "Rust detected. Apply a triazole fungicide and remove volunteer plants/weeds nearby that can host the fungus.",
    "nutrient_deficiency": "Signs of nutrient deficiency (likely nitrogen). Consider a balanced NPK top-dressing and get a soil test done.",
}

SEVERITY_URGENCY = {
    "high": "Act within 24 hours.",
    "medium": "Act within 2-3 days.",
    "low": "Monitor closely over the next few days.",
    "none": "",
}


def weather_advice(weather):
    """weather: dict with temp_c, humidity_pct, rain_mm, wind_kmh, condition, is_severe, severe_reason"""
    tips = []
    if weather.get("is_severe"):
        tips.append(f"SEVERE WEATHER WARNING: {weather.get('severe_reason')}. Take protective action now.")
    if weather.get("rain_mm", 0) and weather["rain_mm"] > 10:
        tips.append("Heavy rain expected - delay fertilizer/pesticide spraying and check drainage.")
    if weather.get("humidity_pct", 0) and weather["humidity_pct"] > 80:
        tips.append("High humidity favors fungal disease - inspect crop closely this week.")
    if weather.get("temp_c") is not None and weather["temp_c"] > 38:
        tips.append("Heatwave conditions - irrigate early morning or evening to reduce water stress.")
    if weather.get("wind_kmh", 0) and weather["wind_kmh"] > 40:
        tips.append("Strong winds expected - stake young/tall plants and secure any covers.")
    if not tips:
        tips.append("Weather looks stable - proceed with your normal farming schedule.")
    return tips


def growth_stage_advice(growth_days, crop):
    if growth_days is None:
        return "Add your planting date in your profile to get growth-stage-specific tips."
    if growth_days < 15:
        return f"Your {crop or 'crop'} is in the seedling stage ({growth_days} days). Keep soil consistently moist, avoid waterlogging."
    if growth_days < 45:
        return f"Your {crop or 'crop'} is in the vegetative stage ({growth_days} days). This is a good window for nitrogen-rich fertilizer."
    if growth_days < 90:
        return f"Your {crop or 'crop'} is in the flowering/fruiting stage ({growth_days} days). Ensure steady irrigation, avoid water stress now."
    return f"Your {crop or 'crop'} is nearing maturity ({growth_days} days). Start planning harvest logistics and reduce irrigation gradually."


def build_recommendation(diagnosis=None, weather=None, growth_days=None, crop=None, has_recent_photo=True):
    """
    Returns a single combined English recommendation string plus a
    structured breakdown, following the docx logic:
    - if a photo was uploaded -> combine disease + weather + growth advice
    - if no recent photo -> weather-only advice + a reminder to upload a photo
    """
    parts = []

    if not has_recent_photo:
        parts.append("We haven't received a farm photo from you recently, so this update covers weather only.")
        parts += weather_advice(weather or {})
        parts.append("Please upload a photo of your current crop condition so we can also check plant health.")
        return {
            "summary": " ".join(parts),
            "sections": {"weather": weather_advice(weather or {}), "disease": None, "growth": None},
        }

    disease_label = (diagnosis or {}).get("label", "healthy")
    severity = (diagnosis or {}).get("severity", "none")
    disease_line = DISEASE_ADVICE.get(disease_label, "Could not classify the image confidently - please try a clearer, well-lit photo.")
    urgency = SEVERITY_URGENCY.get(severity, "")
    if urgency:
        disease_line = f"{disease_line} {urgency}"

    parts.append(disease_line)
    w_tips = weather_advice(weather or {})
    parts += w_tips
    g_tip = growth_stage_advice(growth_days, crop)
    parts.append(g_tip)

    return {
        "summary": " ".join(parts),
        "sections": {"weather": w_tips, "disease": disease_line, "growth": g_tip},
    }
