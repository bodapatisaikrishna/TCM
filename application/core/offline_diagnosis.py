
feature_diagnosis_map = {
    # ══════════════════════════════════════════════════════════════
    # Tongue Body Color
    # ══════════════════════════════════════════════════════════════
    "Pale white tongue": {
        "diagnosis": "Yang Deficiency or Qi Deficiency (Cold/Empty)",
        "western": "Anemia, hypothyroidism, chronic fatigue syndrome, malabsorption",
        "prediction": "Fatigue, cold limbs, pale complexion, loose stools, spontaneous sweating.",
        "advice": "Keep warm. Consume warm, nutritious foods like ginger, lamb, and ginseng. Avoid raw and cold foods."
    },
    "Pale white": {
        "diagnosis": "Yang Deficiency or Qi Deficiency (Cold/Empty)",
        "western": "Anemia, hypothyroidism, chronic fatigue syndrome",
        "prediction": "Fatigue, cold limbs, pale complexion, loose stools, spontaneous sweating.",
        "advice": "Keep warm. Consume warm, nutritious foods like ginger, lamb, and ginseng. Avoid raw and cold foods."
    },
    "Light red tongue": {
        "diagnosis": "Normal Healthy State (or slight deficiency)",
        "western": "Healthy — no significant pathology indicated",
        "prediction": "Generally healthy. If symptoms exist, they may be mild.",
        "advice": "Maintain a balanced diet and regular exercise. No specific intervention needed."
    },
    "Light red": {
        "diagnosis": "Normal Healthy State (or slight deficiency)",
        "western": "Healthy — no significant pathology indicated",
        "prediction": "Generally healthy. If symptoms exist, they may be mild.",
        "advice": "Maintain a balanced diet and regular exercise. No specific intervention needed."
    },
    "Red tongue": {
        "diagnosis": "Heat Syndrome (Excess Heat or Yin Deficiency)",
        "western": "Infection, inflammation, fever, dehydration, vitamin B deficiency",
        "prediction": "Irritability, thirst, constipation, red face, night sweats (if Yin deficient).",
        "advice": "Eat cooling foods like mung beans, cucumber, and lotus root. Drink plenty of water. Avoid spicy and fried foods."
    },
    "Deep red": {
        "diagnosis": "Severe Heat / Ying-Xue Level Heat",
        "western": "Severe infection, autoimmune flare, high fever, sepsis risk",
        "prediction": "High fever, bleeding risks, confusion, skin rashes, severe thirst.",
        "advice": "Seek professional medical help immediately. Cool the blood with appropriate herbs/foods. Avoid all heating foods."
    },
    "Crimson tongue": {
        "diagnosis": "Severe Heat / Ying-Xue Heat",
        "western": "Severe infection, autoimmune flare, high fever",
        "prediction": "High fever, bleeding risks, confusion, skin rashes, severe thirst.",
        "advice": "Seek professional medical help immediately. Cool the blood with appropriate herbs/foods. Avoid all heating foods."
    },
    "Purple tongue": {
        "diagnosis": "Blood Stasis or Severe Cold",
        "western": "Circulatory disorders, cyanosis, thrombosis risk, Raynaud's phenomenon",
        "prediction": "Pain (sharp/stabbing), poor circulation, dysmenorrhea, chest pain.",
        "advice": "Promote blood circulation. Exercise moderately. Consume hawthorn tea, turmeric, and brown sugar. Keep warm."
    },
    "Bluish-purple tongue": {
        "diagnosis": "Blood Stasis or Severe Cold",
        "western": "Circulatory disorders, cyanosis, thrombosis risk",
        "prediction": "Pain (sharp/stabbing), poor circulation, dysmenorrhea, chest pain.",
        "advice": "Promote blood circulation. Exercise moderately. Consume hawthorn tea, turmeric, and brown sugar. Keep warm."
    },

    # ══════════════════════════════════════════════════════════════
    # Coating Color
    # ══════════════════════════════════════════════════════════════
    "White coating": {
        "diagnosis": "Cold Syndrome or Normal (if thin)",
        "western": "Mild upper respiratory infection, oral candidiasis (if thick/curd-like)",
        "prediction": "Chills, bloating, phlegm-dampness if thick.",
        "advice": "Avoid cold/raw foods. Drink ginger tea."
    },
    "Yellow tongue coating": {
        "diagnosis": "Heat Syndrome",
        "western": "Bacterial infection, gastritis, hepatobiliary disorders",
        "prediction": "Bad breath, bitter taste, thirst, inflammation.",
        "advice": "Clear heat. Eat vegetables and fruits. Limit alcohol and greasy food."
    },
    "Yellow coating": {
        "diagnosis": "Heat Syndrome",
        "western": "Bacterial infection, gastritis, hepatobiliary disorders",
        "prediction": "Bad breath, bitter taste, thirst, inflammation.",
        "advice": "Clear heat. Eat vegetables and fruits. Limit alcohol and greasy food."
    },
    "Black coating": {
        "diagnosis": "Extreme Heat or Severe Cold (Critical)",
        "western": "Severe dehydration, medication side effects, fungal overgrowth",
        "prediction": "Severe dehydration or internal organ failure risks.",
        "advice": "**Consult a doctor immediately.** This often indicates a serious condition requiring precise diagnosis."
    },
    "Gray-black tongue coating": {
        "diagnosis": "Extreme Heat or Severe Cold (Critical)",
        "western": "Severe dehydration, medication side effects, organ stress",
        "prediction": "Severe dehydration or internal organ failure risks.",
        "advice": "**Consult a doctor.** This often indicates a more serious condition requiring precise diagnosis."
    },

    # ══════════════════════════════════════════════════════════════
    # Coating Thickness
    # ══════════════════════════════════════════════════════════════
    "Thin": {
        "diagnosis": "Normal or Deficiency",
        "western": "Normal variant; if thin and peeling, possible vitamin deficiency",
        "prediction": "If accompanied by other signs, could mean slight Qi/Yin deficiency.",
        "advice": "Maintain healthy habits."
    },
    "Thick": {
        "diagnosis": "Excess Pathogen (Dampness/Phlegm/Food Stagnation)",
        "western": "Indigestion, GERD, food intolerance, metabolic syndrome",
        "prediction": "Indigestion, heavy limbs, brain fog, nausea.",
        "advice": "Eat light, easy-to-digest meals. Use hawthorn or radish to aid digestion. Avoid dairy and sweets."
    },

    # ══════════════════════════════════════════════════════════════
    # Coating Texture (Rot/Greasy)
    # ══════════════════════════════════════════════════════════════
    "Decay/Putrefaction": {
        "diagnosis": "Stomach Qi Exhaustion / Severe Damp-Heat",
        "western": "Chronic gastritis, peptic ulcer, oral infection",
        "prediction": "Ulcers, severe digestive issues.",
        "advice": "Urgent medical attention may be needed to restore Stomach Qi."
    },
    "Putrefaction": {
        "diagnosis": "Stomach Qi Exhaustion / Severe Damp-Heat",
        "western": "Chronic gastritis, peptic ulcer",
        "prediction": "Ulcers, severe digestive issues.",
        "advice": "Urgent medical attention may be needed to restore Stomach Qi."
    },
    "Greasy": {
        "diagnosis": "Damp-Phlegm Accumulation",
        "western": "Dyslipidemia, fatty liver, metabolic syndrome, obesity",
        "prediction": "Poor digestion, brain fog, phlegm production, obesity risk.",
        "advice": "Light diet. Barley tea, cardio exercise. Avoid fried and sweet foods."
    },
    "decay": {
        "diagnosis": "Damp-Phlegm Accumulation",
        "western": "Metabolic syndrome, obesity",
        "prediction": "Obesity risk, productive cough, dizziness.",
        "advice": "Resolve dampness. Barley tea, cardio exercise. Avoid heavy, oily, and sugary foods."
    },

    # ══════════════════════════════════════════════════════════════
    # Body Shape Features (from LLaVA Vision AI)
    # ══════════════════════════════════════════════════════════════
    "swollen": {
        "diagnosis": "Spleen Qi Deficiency / Fluid Retention",
        "western": "Hypothyroidism, nephrotic syndrome, congestive heart failure",
        "prediction": "Bloating, heavy limbs, poor appetite, fatigue.",
        "advice": "Avoid cold/raw foods. Eat warm, cooked meals. Ginger and astragalus tea."
    },
    "Fat/Swollen tongue": {
        "diagnosis": "Spleen Qi Deficiency with Dampness",
        "western": "Hypothyroidism, fluid retention, metabolic disorder",
        "prediction": "Bloating, edema, heavy limbs, poor appetite.",
        "advice": "Avoid cold/raw foods. Eat warm, cooked meals. Ginger and astragalus tea."
    },
    "tooth_marks": {
        "diagnosis": "Spleen Qi Deficiency / Poor Fluid Metabolism",
        "western": "Digestive weakness, IBS, chronic fatigue",
        "prediction": "Digestive weakness, loose stools, fatigue after meals.",
        "advice": "Strengthen digestion. Eat warm, easy-to-digest foods. Avoid dairy and raw vegetables."
    },
    "Tooth marked tongue": {
        "diagnosis": "Spleen Qi Deficiency / Poor Fluid Metabolism",
        "western": "Digestive weakness, IBS, chronic fatigue",
        "prediction": "Digestive weakness, loose stools, fatigue after meals.",
        "advice": "Strengthen digestion. Eat warm, easy-to-digest foods. Avoid dairy and raw vegetables."
    },
    "cracks": {
        "diagnosis": "Yin Deficiency / Fluid Depletion",
        "western": "Chronic dehydration, Sjögren's syndrome, vitamin B deficiency",
        "prediction": "Dry mouth, night sweats, hot flashes, chronic dryness.",
        "advice": "Nourish Yin. Drink water frequently. Eat pears, lily bulbs, and sesame. Avoid spicy food."
    },
    "Cracked/fissured tongue": {
        "diagnosis": "Yin Deficiency with Fluid Depletion",
        "western": "Fissured tongue, chronic dehydration, Sjögren's syndrome, B-vitamin deficiency",
        "prediction": "Dry mouth, night sweats, hot flashes, chronic dryness.",
        "advice": "Nourish Yin. Drink water frequently. Eat pears, lily bulbs, and sesame. Avoid spicy food."
    },

    # ══════════════════════════════════════════════════════════════
    # Moisture Features
    # ══════════════════════════════════════════════════════════════
    "dry": {
        "diagnosis": "Fluid Deficiency / Excess Heat",
        "western": "Dehydration, diabetes (polydipsia), Sjögren's syndrome",
        "prediction": "Dehydration, constipation, dry skin and lips.",
        "advice": "Increase water intake. Eat hydrating foods like watermelon, cucumber. Avoid caffeine."
    },
    "wet_slippery": {
        "diagnosis": "Dampness Accumulation / Cold Syndrome",
        "western": "Fluid retention, lymphatic congestion, hypothyroidism",
        "prediction": "Water retention, heavy sensation, loose stool.",
        "advice": "Reduce dampness. Avoid dairy, sugar, and greasy food. Eat barley and adzuki beans."
    },
    "peeled": {
        "diagnosis": "Stomach Yin Deficiency",
        "western": "Geographic tongue, atrophic gastritis, vitamin deficiency",
        "prediction": "Poor appetite, dry mouth, stomach discomfort.",
        "advice": "Nourish stomach fluids. Eat congee, honey, and mildly sweet foods."
    },
    "Slippery/peeled coating": {
        "diagnosis": "Stomach Qi/Yin Deficiency",
        "western": "Geographic tongue, atrophic gastritis",
        "prediction": "Poor appetite, dry mouth, stomach discomfort.",
        "advice": "Nourish stomach fluids. Eat congee, honey, and mildly sweet foods."
    },

    # ══════════════════════════════════════════════════════════════
    # Pathological Features (Red prickles, etc.)
    # ══════════════════════════════════════════════════════════════
    "Red prickles/spots": {
        "diagnosis": "Blood Heat or Toxic Heat",
        "western": "Active infection, allergic reaction, autoimmune flare",
        "prediction": "Bleeding tendency, skin eruptions, inflammation, fever.",
        "advice": "Clear heat and cool blood. Eat chrysanthemum tea, celery, and bitter melon. Avoid alcohol and spicy food."
    },
    "Thin/Shrunken tongue": {
        "diagnosis": "Qi and Blood Deficiency or Yin Deficiency",
        "western": "Malnutrition, chronic wasting disease, anemia",
        "prediction": "Fatigue, dizziness, poor memory, dry skin.",
        "advice": "Nourish blood and Qi. Eat red dates, goji berries, eggs, and dark leafy greens."
    },

    # ══════════════════════════════════════════════════════════════
    # Sublingual Vein Features (from LLaVA)
    # ══════════════════════════════════════════════════════════════
    "sublingual": {
        "diagnosis": "Blood Stasis (if engorged/dark sublingual veins)",
        "western": "Venous congestion, cardiovascular disease risk, varicose veins",
        "prediction": "Poor circulation, chest tightness, dark complexion, fixed pain.",
        "advice": "Promote blood circulation. Dan Shen tea, moderate exercise, avoid prolonged sitting."
    },

    # ══════════════════════════════════════════════════════════════
    # Organ-Specific Topography (from YOLO11m)
    # ══════════════════════════════════════════════════════════════
    "Kidney area depression": {
        "diagnosis": "Kidney Qi Deficiency",
        "western": "Chronic kidney disease, adrenal fatigue, lower back problems",
        "prediction": "Lower back pain, fatigue, urinary frequency, premature aging.",
        "advice": "Nourish kidneys. Eat black sesame, walnuts, and kidney beans. Avoid excessive salt."
    },
    "Kidney area protrusion": {
        "diagnosis": "Kidney Yang Excess / Damp-Heat in Lower Jiao",
        "western": "UTI, prostatitis, kidney inflammation",
        "prediction": "Urinary tract discomfort, lower abdominal heat, turbid urine.",
        "advice": "Clear damp-heat. Corn silk tea, adequate water intake. Avoid spicy food and alcohol."
    },
    "Liver/Gallbladder area depression": {
        "diagnosis": "Liver Qi Stagnation / Liver Blood Deficiency",
        "western": "Stress, depression, chronic liver conditions, eye strain",
        "prediction": "Irritability, rib-side distension, irregular menses, blurred vision.",
        "advice": "Smooth Liver Qi. Rose tea, light exercise, stress management. Avoid anger and alcohol."
    },
    "Liver/Gallbladder area protrusion": {
        "diagnosis": "Liver Fire Rising / Liver Yang Hyperactivity",
        "western": "Hypertension, migraine, hepatitis, gallbladder inflammation",
        "prediction": "Headaches, dizziness, tinnitus, red eyes, outbursts of anger.",
        "advice": "Clear Liver Fire. Chrysanthemum tea, celery, green leafy vegetables. Avoid fried and spicy foods."
    },
    "Spleen/Stomach area depression": {
        "diagnosis": "Spleen/Stomach Qi Deficiency",
        "western": "Chronic gastritis, IBS, malabsorption syndrome, functional dyspepsia",
        "prediction": "Poor digestion, bloating after meals, chronic fatigue, loose stools.",
        "advice": "Strengthen Spleen. Eat cooked root vegetables, congee, and ginger. Avoid cold and raw foods."
    },
    "Heart/Lung area protrusion": {
        "diagnosis": "Heart Fire / Lung Heat",
        "western": "Anxiety, insomnia, upper respiratory infection, bronchitis",
        "prediction": "Anxiety, insomnia, mouth sores, cough with yellow phlegm.",
        "advice": "Clear Heart Fire. Lotus seed tea, deep breathing exercises. Avoid caffeine and stimulants."
    },
    "Heart/Lung area depression": {
        "diagnosis": "Heart Qi/Yang Deficiency or Lung Qi Deficiency",
        "western": "Chronic fatigue, COPD, heart failure, shortness of breath",
        "prediction": "Shortness of breath, palpitations, spontaneous sweating, weak voice.",
        "advice": "Tonify Heart and Lung Qi. Astragalus tea, tai chi, adequate rest. Avoid overexertion."
    }
}

def generate_offline_report(features_text: str) -> str:
    """
    Generates a static report based on the features existing in the input text.
    Supports both legacy format and new Vision AI multi-line format.
    Includes both TCM diagnoses and Western medical condition mappings.
    """

    diagnosis_list = []
    prediction_list = []
    advice_list = []
    lifestyle_list = []

    found_keys = []
    search_text = features_text.lower()

    LIFESTYLE_KEYWORDS = ["exercise", "rest", "sleep", "stress", "tai chi", "warm", "walk", "sitting", "breathing"]

    for key, info in feature_diagnosis_map.items():
        if key.lower() in search_text:
            found_keys.append(key)
            western = f" (Western: {info['western']})" if info.get('western') else ""
            diagnosis_list.append(f"- **{key}**: {info['diagnosis']}{western}")
            prediction_list.append(f"- {info['prediction']}")
            advice_text = info['advice']
            # Split: dietary advice to section 3, lifestyle to section 4
            if any(kw in advice_text.lower() for kw in LIFESTYLE_KEYWORDS):
                lifestyle_list.append(f"- **{key}**: {advice_text}")
            else:
                advice_list.append(f"- **{key}**: {advice_text}")

    if not found_keys:
        return "Unable to generate specific offline advice based on the detected features. Please consult a professional."

    # Assemble the Markdown Report
    report = "### \U0001f3e5 **Offline TCM Analysis (AI Unavailable)**\n\n"

    report += "**Based on the detected features, here is a rule-based assessment:**\n\n"

    report += "#### 1. \u262f\ufe0f TCM Syndrome Differentiation\n"
    report += "\n".join(diagnosis_list) + "\n\n"

    report += "#### 2. \u26a0\ufe0f Disease Prediction (Western Medical Correlates)\n"
    report += "\n".join(prediction_list) + "\n\n"

    report += "#### 3. \U0001f33f TCM / Dietary Treatments\n"
    report += "\n".join(advice_list) if advice_list else "- Follow a balanced, warm-cooked diet appropriate to your constitution."
    report += "\n\n"

    report += "#### 4. \U0001f4a1 Lifestyle Recommendations\n"
    report += "\n".join(lifestyle_list) if lifestyle_list else (
        "- Maintain regular sleep and wake times.\n"
        "- Engage in gentle exercise such as walking, yoga, or tai chi.\n"
        "- Practice stress management: deep breathing, meditation, or journaling."
    )
    report += "\n\n"

    report += "---\n"
    report += "\u2695\ufe0f *Disclaimer: This is an automated report based on TCM diagnostic rules. "
    report += "It does not replace professional medical advice. Please consult a licensed "
    report += "healthcare provider for diagnosis and treatment.*"

    return report
