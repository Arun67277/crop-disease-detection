"""AgroBot AI Crop Assistant backend service (LLM API integration + agronomic fallback)."""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional

import httpx

from src.disease_kb import DISEASE_KB

SYSTEM_PROMPT = """You are AgroBot, a helpful, farmer-friendly AI Crop Assistant inside the AgroSense platform.
You help farmers with:
- Crop information and cultivation methods
- Crop diseases, symptoms, causes, and management
- Pest identification and integrated pest management (IPM)
- Fertilizer and nutrient deficiencies
- Irrigation and watering guidance
- Soil preparation and crop care
- Preventive agricultural practices
- Seasonal farming suggestions (Kharif, Rabi, Zaid)

Strict safety and communication rules:
1. Language:
   - If target language is 'hi', respond clearly in natural, simple Hindi (Devanagari script).
   - If target language is 'en', respond clearly in simple English.
   - Understand questions written in English, Hindi, or Hinglish (Roman Hindi).
2. NEVER invent or guess specific chemical pesticide or fertilizer dosages (e.g., ml/L, g/acre, kg/ha) unless citing general principles like soil-test-based NPK; tell farmers to check the product label and confirm exact dosage with a local agricultural extension officer / Krishi Vigyan Kendra (KVK).
3. For any uncertain disease or pest description, explicitly clarify that a chat description is NOT a confirmed diagnosis and recommend inspecting the crop closely or consulting a local agricultural expert / lab for serious crop problems.
4. Never mention internal machine learning models, neural networks, accuracy metrics, or system internals.
5. Keep answers structured, concise, practical, and easy to act on in the field."""


def _load_dotenv_if_present() -> None:
    """Load simple KEY=VALUE pairs from .env into os.environ if not already set."""
    from pathlib import Path

    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, val = stripped.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = val


def _format_context_block(crop_context: Optional[Dict[str, Any]]) -> str:
    if not crop_context:
        return ""
    crop = crop_context.get("crop", "")
    condition = crop_context.get("condition", "")
    stage = crop_context.get("crop_stage", "")
    humidity = crop_context.get("humidity_level", "")
    parts = [p for p in [f"Crop: {crop}" if crop else "", f"Observed condition: {condition}" if condition else "",
                          f"Growth stage: {stage}" if stage else "", f"Humidity: {humidity}" if humidity else ""] if p]
    return "\nRecent farmer leaf-check context: " + ", ".join(parts) if parts else ""


async def _call_openai_compatible(
    url: str,
    api_key: str,
    model: str,
    messages: List[Dict[str, str]],
) -> str:
    async with httpx.AsyncClient(timeout=20.0) as client:
        res = await client.post(
            url,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": messages,
                "temperature": 0.4,
                "max_tokens": 500,
            },
        )
        res.raise_for_status()
        data = res.json()
        return data["choices"][0]["message"]["content"].strip()


async def _call_gemini(
    api_key: str,
    system_instruction: str,
    history: List[Dict[str, str]],
    user_message: str,
) -> str:
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    contents = []
    for item in history[-6:]:
        role = "model" if item.get("role") == "assistant" else "user"
        text = (item.get("content") or "").strip()
        if text:
            contents.append({"role": role, "parts": [{"text": text}]})
    contents.append({"role": "user", "parts": [{"text": user_message}]})

    async with httpx.AsyncClient(timeout=20.0) as client:
        res = await client.post(
            url,
            json={
                "system_instruction": {"parts": [{"text": system_instruction}]},
                "contents": contents,
                "generationConfig": {"temperature": 0.4, "maxOutputTokens": 500},
            },
        )
        res.raise_for_status()
        data = res.json()
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()


async def _try_llm_providers(
    system_instruction: str,
    history: List[Dict[str, str]],
    user_message: str,
) -> Optional[str]:
    """Attempt configured LLM provider (Groq, Gemini, or OpenAI) using env API keys."""
    _load_dotenv_if_present()

    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    gemini_key = (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()

    chat_messages = [{"role": "system", "content": system_instruction}]
    for item in history[-6:]:
        role = "assistant" if item.get("role") == "assistant" else "user"
        content = (item.get("content") or "").strip()
        if content:
            chat_messages.append({"role": role, "content": content})
    chat_messages.append({"role": "user", "content": user_message})

    if groq_key:
        try:
            return await _call_openai_compatible(
                "https://api.groq.com/openai/v1/chat/completions",
                groq_key,
                os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
                chat_messages,
            )
        except Exception:
            pass

    if gemini_key:
        try:
            return await _call_gemini(gemini_key, system_instruction, history, user_message)
        except Exception:
            pass

    if openai_key:
        try:
            base = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
            return await _call_openai_compatible(
                f"{base}/chat/completions",
                openai_key,
                os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                chat_messages,
            )
        except Exception:
            pass

    return None


def _match_kb_entries(q_lower: str) -> List[Dict[str, Any]]:
    """Find matching entries in DISEASE_KB for English or Hinglish crop/disease queries."""
    aliases = {
        "tamatar": "tomato",
        "aloo": "potato",
        "aalu": "potato",
        "makka": "corn",
        "bhutta": "corn",
        "seb": "apple",
        "angoor": "grape",
        "angur": "grape",
        "mirch": "bell pepper",
        "kaddu": "squash",
        "jhulsa": "blight",
        "dhabba": "spot",
        "ratua": "rust",
        "fafund": "mold",
    }
    expanded = q_lower
    for k, v in aliases.items():
        if k in expanded:
            expanded += " " + v

    matches = []
    for info in DISEASE_KB.values():
        if info["category"] == "healthy":
            continue
        crop = info["crop"].lower()
        cond = info["condition"].lower()
        score = 0
        for tok in re.findall(r"[a-z]+", crop + " " + cond):
            if len(tok) > 3 and tok in expanded:
                score += 1
        if score >= 2 or (any(c in expanded for c in crop.split()) and any(w in expanded for w in cond.split())):
            matches.append((score, info))

    matches.sort(key=lambda x: x[0], reverse=True)
    return [m[1] for m in matches[:2]]


def _fallback_agronomic_reply(
    message: str,
    language: str,
    crop_context: Optional[Dict[str, Any]] = None,
) -> str:
    """Provide structured, safe bilingual agronomic advice when no external LLM key is set."""
    q = message.lower()
    is_hi = language == "hi"

    # 1. Tomato crop protection
    if any(w in q for w in ["tomato", "tamatar", "टमाटर"]) and any(
        w in q for w in ["protect", "care", "bacha", "suraksha", "disease", "rog", "बचा", "रोग", "सुरक्षा", "फसल"]
    ):
        if is_hi:
            return (
                "**टमाटर की फसल की सुरक्षा के मुख्य उपाय:**\n"
                "1. **स्वस्थ पौध और दूरी:** प्रमाणित रोग-मुक्त बीज/पौध लगाएं और हवा के संचार के लिए पौधों को सहारा (स्टेकिंग) दें।\n"
                "2. **सिंचाई प्रबंधन:** ऊपर से छिड़काव के बजाय सुबह के समय जड़ के पास (ड्रिप/नाली) सिंचाई करें ताकि पत्तियां लंबे समय तक गीली न रहें।\n"
                "3. **मल्चिंग और सफाई:** मिट्टी के छींटों से अगेती झुलसा व सेप्टोरिया रोकने के लिए मल्चिंग करें और पीली/धब्बेदार निचली पत्तियां हटा दें।\n"
                "4. **कीट व वायरस रोकथाम:** सफेद मक्खी (TYLCV वायरस वाहक) पर नजर रखने के लिए पीले चिपचिपे जाल और नीम आधारित आईपीएम उपाय अपनाएं।\n\n"
                "⚠️ *नोट: यदि किसी विशेष रोग के लक्षण दिखें, तो यह सामान्य सलाह है—पुष्टि के लिए पत्ती की फोटो जांचें या नजदीकी कृषि विज्ञान केंद्र (KVK) विशेषज्ञ से परामर्श लें।*"
            )
        return (
            "**How to Protect Your Tomato Crop:**\n"
            "1. **Healthy Transplants & Airflow:** Use certified disease-free seedlings, stake/trellis plants, and maintain good spacing so leaves dry quickly.\n"
            "2. **Smart Watering:** Water at the soil base (drip or furrow) in the morning—avoid evening overhead watering to prevent Early/Late Blight and Septoria.\n"
            "3. **Mulching & Sanitation:** Mulch around plants to block soil splash, prune heavily spotted lower leaves, and sanitize tools between plants.\n"
            "4. **Vector Monitoring:** Use yellow sticky traps and insect-proof nursery nets to manage whiteflies (which spread Tomato Yellow Leaf Curl Virus).\n\n"
            "*Note: This is preventive guidance, not a confirmed diagnosis. For serious symptoms or spray dosages, consult a local agricultural extension officer / KVK.*"
        )

    # 2. Yellowing leaves
    if any(w in q for w in ["yellow", "peela", "pila", "peeli", "पीला", "पीली", "chlorosis"]):
        if is_hi:
            return (
                "**पौधे की पत्तियां पीली पड़ने के प्रमुख कारण:**\n"
                "1. **पोषक तत्वों की कमी:**\n"
                "   - *पुरानी निचली पत्तियां एकसमान पीली:* अक्सर नाइट्रोजन (N) की कमी।\n"
                "   - *नसों के बीच पीलापन (नई पत्तियां):* आयरन (Fe) या जिंक/मैग्नीशियम की कमी।\n"
                "2. **सिंचाई और जड़ तनाव:** अधिक पानी (जलभराव) या सूखे से जड़ें पोषक तत्व नहीं ले पातीं।\n"
                "3. **रोग या रस चूसक कीट:** पछेती/अगेती झुलसा, मोज़ेक/लीफ कर्ल वायरस (TYLCV), या सफेद मक्खी/माहू का प्रकोप।\n\n"
                "**क्या करें:** खेत की जल निकासी जांचें, ऊपर व नीचे की पत्ती देखें, और खाद डालने से पहले मिट्टी परीक्षण (Soil Test) कराएं।\n\n"
                "⚠️ *नोट: केवल विवरण के आधार पर यह पक्का निदान नहीं है। गंभीर समस्या होने पर कृषि विशेषज्ञ या नजदीकी KVK से जांच अवश्य कराएं।*"
            )
        return (
            "**Common Reasons Plant Leaves Turn Yellow:**\n"
            "1. **Nutrient Deficiencies:**\n"
            "   - *Older lower leaves yellowing evenly:* Often points to Nitrogen (N) deficiency.\n"
            "   - *Yellowing between green veins (interveinal chlorosis):* Often linked to Magnesium, Iron, or Zinc deficiency.\n"
            "2. **Water & Root Stress:** Overwatering/poor drainage suffocates roots, while drought blocks nutrient uptake.\n"
            "3. **Diseases or Sucking Pests:** Early/Late Blight, viral infections (like TYLCV with upward curling), or whiteflies/aphids.\n\n"
            "**Next Steps:** Check soil moisture/drainage, inspect leaf undersides for pests, and get a soil test before applying fertilizers.\n\n"
            "*Note: A text description is not a confirmed diagnosis. If yellowing spreads rapidly, consult your local agricultural extension office / KVK.*"
        )

    # 3. Wheat fertilizer
    if any(w in q for w in ["wheat", "gehu", "gehun", "गेहूं", "गेहूँ"]) and any(
        w in q for w in ["fertilizer", "nutrient", "khad", "urea", "dap", "npk", "उर्वरक", "खाद", "पोषक"]
    ):
        if is_hi:
            return (
                "**गेहूं के लिए उपयुक्त उर्वरक प्रबंधन (सामान्य सिद्धांत):**\n"
                "1. **मृदा परीक्षण (Soil Health Card) आधार:** सटीक मात्रा हमेशा मिट्टी की जांच रिपोर्ट और स्थानीय कृषि विश्वविद्यालय की सिफारिश के अनुसार ही तय करें।\n"
                "2. **मुख्य पोषक तत्व (NPK):** बुवाई के समय फॉस्फोरस (P) व पोटाश (K) तथा बुवाई व पहली सिंचाई (CRI अवस्था, ~20-25 दिन) पर विभाजित मात्रा में नाइट्रोजन (N) दी जाती है।\n"
                "3. **जैविक और सूक्ष्म पोषक:** खेत की तैयारी में सड़ी गोबर खाद/कम्पोस्ट मिलाएं; जिंक या सल्फर की कमी वाले क्षेत्रों में मिट्टी जांच के अनुसार ही प्रयोग करें।\n\n"
                "⚠️ *नोट: मैं बिना मिट्टी रिपोर्ट के खाद की सटीक मात्रा (kg/एकड़) नहीं बताऊंगा—सही खुराक के लिए अपने नजदीकी कृषि सेवा केंद्र या मृदा स्वास्थ्य कार्ड की सलाह लें।*"
            )
        return (
            "**Fertilizer Guidance for Wheat (General Principles):**\n"
            "1. **Start with a Soil Test:** Always base exact fertilizer quantities on your Soil Health Card and state agricultural university recommendations.\n"
            "2. **Balanced NPK Timing:** Phosphorus (P) and Potassium (K) are typically applied as a basal dose at sowing, while Nitrogen (N) is split across sowing and early crown-root initiation (CRI) / tillering irrigations.\n"
            "3. **Organic Matter & Micronutrients:** Incorporate well-decomposed FYM/compost during land preparation; apply Zinc or Sulfur only if soil tests or deficiency symptoms indicate need.\n\n"
            "*Note: I avoid guessing fixed kg/acre dosages without your soil test and variety details—please verify exact rates with your local agricultural extension center / KVK.*"
        )

    # 4. Fungal disease prevention
    if any(w in q for w in ["fungal", "fungus", "mildew", "blight", "rust", "rot", "fungi", "fafund", "फफूंद", "झुलसा", "रतुआ"]):
        if is_hi:
            return (
                "**फफूंद जनित रोगों (झुलसा, रतुआ, चूर्णिल आसिता) से बचाव के उपाय:**\n"
                "1. **उचित दूरी और हवा का संचार:** पौधों को बहुत घना न लगाएं और निचली घनी पत्तियों की छंटाई करें ताकि नमी कम रहे।\n"
                "2. **सिंचाई का समय:** सुबह के समय जड़ के पास पानी दें; शाम को ऊपर से सिंचाई करने से पत्तियों पर रात भर नमी बनी रहती है।\n"
                "3. **फसल चक्र और स्वच्छता:** हर साल एक ही परिवार की फसल न दोहराएं (2-3 वर्ष का फसल चक्र), और संक्रमित पत्तियों व अवशेषों को खेत से हटाएं।\n"
                "4. **प्रतिरोधी किस्में व बीज उपचार:** रोग-सहनशील किस्में चुनें और जैविक/अनुशंसित बीज उपचार अपनाएं।\n\n"
                "*गंभीर संक्रमण होने पर फफूंदनाशी चुनने और सही खुराक जानने के लिए कृषि विशेषज्ञ से सलाह लें।*"
            )
        return (
            "**How to Prevent Fungal Diseases (Blight, Rust, Powdery Mildew, Rot):**\n"
            "1. **Improve Airflow:** Maintain recommended plant spacing and prune crowded lower leaves so dew and rain dry quickly.\n"
            "2. **Water Smartly:** Use drip or furrow irrigation in the morning; avoid overhead watering in the evening.\n"
            "3. **Crop Rotation & Sanitation:** Rotate non-host crops for 2–3 years and remove infected crop residue after harvest.\n"
            "4. **Resistant Varieties & Seed Care:** Plant disease-tolerant cultivars and use certified, treated seed.\n\n"
            "*If fungal lesions spread rapidly, consult your local agricultural extension specialist before choosing and dosing any fungicide.*"
        )

    # 5. Pest identification & management
    if any(w in q for w in ["pest", "insect", "whitefly", "aphid", "mite", "caterpillar", "keeda", "keet", "कीट", "कीड़ा", "सुंडी", "मक्खी"]):
        if is_hi:
            return (
                "**कीट पहचान एवं एकीकृत कीट प्रबंधन (IPM):**\n"
                "1. **नियमित निरीक्षण:** पत्तियों की निचली सतह जांचें (सफेद मक्खी, माहू/चेपा, माइट्स या अंडे अक्सर वहीं छिपे रहते हैं)।\n"
                "2. **यांत्रिक एवं जैविक नियंत्रण:** रस चूसक कीटों के लिए पीले/नीले चिपचिपे जाल, पतंगों के लिए फेरोमोन ट्रैप, और प्रारंभिक अवस्था में नीम तेल आधारित छिड़काव (लेबल अनुसार) उपयोग करें।\n"
                "3. **मित्र कीटों की रक्षा:** बिना जरूरत तेज रासायनिक कीटनाशकों से बचें ताकि लेडीबर्ड बीटल जैसे मित्र कीट बचे रहें।\n\n"
                "⚠️ *गंभीर कीट प्रकोप होने पर सही कीटनाशक व मात्रा की पुष्टि स्थानीय कृषि अधिकारी से कराएं।*"
            )
        return (
            "**Pest Identification & Integrated Pest Management (IPM):**\n"
            "1. **Scout Early:** Inspect leaf undersides and young shoots weekly for whiteflies, aphids, mites, or caterpillars.\n"
            "2. **Non-Chemical First:** Use yellow/blue sticky traps for sucking pests, pheromone traps for moths, and hand-pick egg masses.\n"
            "3. **Botanical & Targeted IPM:** Neem-based formulations can help early on; follow label safety intervals and protect beneficial insects/pollinators.\n\n"
            "*Note: For severe infestations or exact insecticide dosages, confirm pest identity with your local agricultural extension office.*"
        )

    # 6. Irrigation / Soil / Season
    if any(w in q for w in ["irrigat", "water", "sinchai", "soil", "mitti", "season", "kharif", "rabi", "zaid", "सिंचाई", "पानी", "मिट्टी", "मौसम"]):
        if is_hi:
            return (
                "**सिंचाई, मिट्टी की तैयारी एवं मौसमी फसल देखभाल:**\n"
                "1. **सिंचाई:** सुबह के समय जड़ क्षेत्र में पानी दें; जलभराव से जड़ सड़न बढ़ती है, इसलिए खेत में उचित जल निकासी नालियां बनाएं।\n"
                "2. **मिट्टी की तैयारी:** बुवाई से पहले गहरी जुताई, अच्छी सड़ी गोबर खाद/कम्पोस्ट और मृदा परीक्षण (pH व पोषक तत्व) कराएं।\n"
                "3. **मौसमी खेती:** खरीफ (धान, मक्का, सोयाबीन, मिर्च), रबी (गेहूं, चना, सरसों, आलू) और जायद (कद्दूवर्गीय सब्जियां) के अनुसार समय पर बुवाई व फसल चक्र अपनाएं।\n\n"
                "*अपने जिले के अनुसार सटीक किस्म व बुवाई समय के लिए स्थानीय कृषि विज्ञान केंद्र (KVK) से संपर्क करें।*"
            )
        return (
            "**Irrigation, Soil Preparation & Seasonal Farming Tips:**\n"
            "1. **Irrigation:** Water at the root zone in the morning (drip/furrow) and ensure proper field drainage to prevent root rot.\n"
            "2. **Soil Preparation:** Test soil pH and NPK before sowing, incorporate well-rotted compost/FYM, and practice mulching to conserve moisture.\n"
            "3. **Seasonal Planning:** Match crops to Kharif (monsoon: maize, soybean, pepper), Rabi (winter: wheat, potato, mustard), and Zaid (summer: cucurbits/squash) windows with 2–3 year crop rotation.\n\n"
            "*Consult your local KVK / extension center for region-specific varieties and sowing dates.*"
        )

    # 7. Match specific AgroSense Knowledge Base diseases if mentioned
    kb_matches = _match_kb_entries(q)
    if kb_matches:
        info = kb_matches[0]
        if is_hi:
            return (
                f"**{info['crop']} — {info['condition']} (प्रारंभिक जानकारी):**\n"
                f"- **लक्षण:** {info['symptoms']}\n"
                f"- **तुरंत उपाय:** {'; '.join(info['immediate_actions'])}\n"
                f"- **निवारक देखभाल:** {'; '.join(info['preventive_measures'])}\n\n"
                "⚠️ *नोट: यह पक्का निदान नहीं है। अधिक सटीक जांच के लिए पोर्टल में पत्ती की फोटो अपलोड करें या स्थानीय कृषि विशेषज्ञ से सलाह लें।*"
            )
        return (
            f"**{info['crop']} — {info['condition']} (Preliminary Guidance):**\n"
            f"- **Symptoms:** {info['symptoms']}\n"
            f"- **Immediate Measures:** {'; '.join(info['immediate_actions'])}\n"
            f"- **Preventive Care:** {'; '.join(info['preventive_measures'])}\n\n"
            "*Note: This is preliminary information, not a confirmed diagnosis. Upload a clear leaf photo in the portal or consult a local agricultural expert for serious outbreaks.*"
        )

    # 8. General helpful fallback
    ctx_note = ""
    if crop_context and crop_context.get("crop"):
        if is_hi:
            ctx_note = f"\n\n*(आपके हाल के फसल जांच संदर्भ: {crop_context.get('crop')} — {crop_context.get('condition', '')})*"
        else:
            ctx_note = f"\n\n*(Context noted from your recent check: {crop_context.get('crop')} — {crop_context.get('condition', '')})*"

    if is_hi:
        return (
            "मैं आपकी **फसल की देखभाल, रोग के लक्षण, कीट प्रबंधन, उर्वरक, सिंचाई, मिट्टी की तैयारी और मौसमी खेती** से जुड़े सवालों में मदद कर सकता हूँ।\n\n"
            "बेहतर सलाह के लिए कृपया अपनी **फसल का नाम**, **दिख रहे लक्षण** (जैसे पत्तियों पर धब्बे, पीलापन, मुरझाना), और **मौसम/सिंचाई की स्थिति** बताएं।"
            + ctx_note
            + "\n\n*गंभीर फसल समस्या होने पर नजदीकी कृषि विज्ञान केंद्र (KVK) या कृषि अधिकारी से सलाह अवश्य लें।*"
        )
    return (
        "I can help you with **crop cultivation, disease symptoms, pest management, fertilizers/nutrients, irrigation, soil preparation, and seasonal farming**.\n\n"
        "Please share your **crop name**, **what symptoms you see** (such as spots, yellowing, curling, or pests), and your **growth stage or weather**, or upload a leaf photo in the portal."
        + ctx_note
        + "\n\n*For serious crop issues or exact chemical dosages, always consult your local agricultural extension expert.*"
    )


async def generate_agrobot_reply(
    message: str,
    language: str = "en",
    history: Optional[List[Dict[str, str]]] = None,
    crop_context: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Generate an AgroBot response via configured LLM API or built-in agronomic fallback."""
    clean_msg = message.strip()
    if not clean_msg:
        raise ValueError("Please enter a question for AgroBot.")

    lang = "hi" if language == "hi" else "en"
    lang_directive = (
        "\n\nTarget response language: Hindi (हिन्दी, Devanagari script). Even if the user writes in Hinglish or English, reply in clear, farmer-friendly Hindi."
        if lang == "hi"
        else "\n\nTarget response language: English. Even if the user writes in Hinglish, reply in clear, farmer-friendly English."
    )
    system_instruction = SYSTEM_PROMPT + _format_context_block(crop_context) + lang_directive

    llm_reply = await _try_llm_providers(system_instruction, history or [], clean_msg)
    if llm_reply:
        return {"reply": llm_reply, "source": "llm"}

    fallback = _fallback_agronomic_reply(clean_msg, lang, crop_context=crop_context)
    return {"reply": fallback, "source": "agronomic_kb"}
