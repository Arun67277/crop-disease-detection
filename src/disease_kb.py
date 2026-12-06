"""Structured agronomic knowledge base for all 27 canonical PlantDoc classes."""

from __future__ import annotations

from typing import Dict, List, TypedDict


class DiseaseInfo(TypedDict):
    class_name: str
    crop: str
    condition: str
    category: str  # healthy | fungal | bacterial | viral
    severity: str  # None | Moderate | High
    symptoms: str
    immediate_actions: List[str]
    preventive_measures: List[str]
    safe_input_guidance: str


DISEASE_KB: Dict[str, DiseaseInfo] = {
    "Apple Scab Leaf": {
        "class_name": "Apple Scab Leaf",
        "crop": "Apple",
        "condition": "Apple Scab",
        "category": "fungal",
        "severity": "High",
        "symptoms": "Olive-green to dark brown velvety lesions on upper or lower leaf surfaces, leading to premature leaf drop.",
        "immediate_actions": [
            "Prune and destroy heavily infected leaves and fallen orchard litter to reduce spore carryover.",
            "Apply a recommended protective fungicide (e.g., captan or sulfur-based spray) during wet spring weather.",
        ],
        "preventive_measures": [
            "Improve canopy airflow through dormant pruning.",
            "Avoid overhead irrigation late in the day and plant scab-resistant apple cultivars.",
        ],
        "safe_input_guidance": "Rotate fungicide FRAC groups to prevent resistance and follow label pre-harvest intervals.",
    },
    "Apple leaf": {
        "class_name": "Apple leaf",
        "crop": "Apple",
        "condition": "Healthy Leaf",
        "category": "healthy",
        "severity": "None",
        "symptoms": "Uniform green foliage with no necrotic lesions, rust pustules, or fungal coatings.",
        "immediate_actions": [
            "No chemical treatment required; continue routine weekly field scouting.",
        ],
        "preventive_measures": [
            "Maintain balanced NPK fertilization, drip irrigation, and orchard floor sanitation.",
        ],
        "safe_input_guidance": "Avoid preventive broad-spectrum pesticide sprays when no disease or pest pressure is present.",
    },
    "Apple rust leaf": {
        "class_name": "Apple rust leaf",
        "crop": "Apple",
        "condition": "Cedar Apple Rust",
        "category": "fungal",
        "severity": "Moderate",
        "symptoms": "Bright yellow-orange spots on the upper leaf surface, often with tiny black dots in the center.",
        "immediate_actions": [
            "Remove nearby alternate host galls (juniper/cedar) within 300 m if feasible.",
            "Apply targeted fungicide (e.g., myclobutanil or mancozeb) from pink-bud through early cover stages.",
        ],
        "preventive_measures": [
            "Select rust-resistant apple varieties and monitor spring rainfall infection periods.",
        ],
        "safe_input_guidance": "Do not spray during active bee pollination; follow local agricultural extension dosage guidelines.",
    },
    "Bell_pepper leaf": {
        "class_name": "Bell_pepper leaf",
        "crop": "Bell Pepper",
        "condition": "Healthy Leaf",
        "category": "healthy",
        "severity": "None",
        "symptoms": "Smooth, vibrant green leaves free of water-soaked spots or yellowing halos.",
        "immediate_actions": [
            "No intervention needed; maintain regular moisture monitoring.",
        ],
        "preventive_measures": [
            "Use certified disease-free seeds, mulch soil to prevent splash, and space plants for airflow.",
        ],
        "safe_input_guidance": "Keep chemical inputs at zero while foliage remains healthy.",
    },
    "Bell_pepper leaf spot": {
        "class_name": "Bell_pepper leaf spot",
        "crop": "Bell Pepper",
        "condition": "Bacterial Leaf Spot",
        "category": "bacterial",
        "severity": "High",
        "symptoms": "Small water-soaked spots that turn dark brown to black with yellow halos, causing defoliation.",
        "immediate_actions": [
            "Remove severely spotted lower leaves and avoid working in the field when foliage is wet.",
            "Spray fixed copper bactericide mixed with mancozeb as advised by local extension officers.",
        ],
        "preventive_measures": [
            "Rotate peppers out of solanaceous crops (tomato/eggplant) for 2-3 years.",
            "Switch from overhead sprinklers to drip irrigation.",
        ],
        "safe_input_guidance": "Excessive copper use can cause phytotoxicity and soil buildup; apply only at recommended intervals.",
    },
    "Blueberry leaf": {
        "class_name": "Blueberry leaf",
        "crop": "Blueberry",
        "condition": "Healthy Leaf",
        "category": "healthy",
        "severity": "None",
        "symptoms": "Intact glossy green leaves without blight, scorch, or powdery lesions.",
        "immediate_actions": [
            "No treatment required; continue soil pH (4.5-5.5) and moisture checks.",
        ],
        "preventive_measures": [
            "Apply pine bark mulch and prune dead canes annually to maintain airflow.",
        ],
        "safe_input_guidance": "Use acidifying fertilizers carefully and avoid unnecessary foliar sprays.",
    },
    "Cherry leaf": {
        "class_name": "Cherry leaf",
        "crop": "Cherry",
        "condition": "Healthy Leaf",
        "category": "healthy",
        "severity": "None",
        "symptoms": "Healthy serrated green cherry foliage without powdery mildew or shot-hole lesions.",
        "immediate_actions": [
            "No intervention needed; continue periodic canopy inspections.",
        ],
        "preventive_measures": [
            "Ensure good drainage, balanced pruning, and fall leaf cleanup.",
        ],
        "safe_input_guidance": "No pesticide application required.",
    },
    "Corn Gray leaf spot": {
        "class_name": "Corn Gray leaf spot",
        "crop": "Corn (Maize)",
        "condition": "Gray Leaf Spot",
        "category": "fungal",
        "severity": "High",
        "symptoms": "Distinct rectangular gray-to-tan lesions restricted by leaf veins, coalescing under high humidity.",
        "immediate_actions": [
            "Scout ear-leaf and upper canopy; if threshold is exceeded before tasseling, apply a strobilurin/triazole fungicide.",
            "Prioritize harvesting heavily affected blocks early to reduce lodging risk.",
        ],
        "preventive_measures": [
            "Plant tolerant maize hybrids and practice crop rotation with non-host legumes.",
            "Incorporate or manage infected crop residue after harvest.",
        ],
        "safe_input_guidance": "Follow label application rates and combine fungicides with resistant hybrids to avoid resistance.",
    },
    "Corn leaf blight": {
        "class_name": "Corn leaf blight",
        "crop": "Corn (Maize)",
        "condition": "Northern Corn Leaf Blight",
        "category": "fungal",
        "severity": "High",
        "symptoms": "Long, elliptical grayish-green to tan cigar-shaped lesions running along the leaf.",
        "immediate_actions": [
            "Assess lesion spread on upper leaves; apply labeled foliar fungicide if infection threatens ear-fill.",
        ],
        "preventive_measures": [
            "Use resistant hybrids, balanced potassium nutrition, and 1-2 year rotation out of corn.",
        ],
        "safe_input_guidance": "Wear protective gear during spraying and observe pre-harvest intervals.",
    },
    "Corn rust leaf": {
        "class_name": "Corn rust leaf",
        "crop": "Corn (Maize)",
        "condition": "Common Corn Rust",
        "category": "fungal",
        "severity": "Moderate",
        "symptoms": "Cinnamon-brown powdery pustules scattered on both upper and lower leaf surfaces.",
        "immediate_actions": [
            "Monitor cool, humid conditions; apply fungicide only on susceptible sweet corn or seed crops when pustules spread rapidly.",
        ],
        "preventive_measures": [
            "Grow rust-resistant maize hybrids and plant early to escape peak windborne spore arrival.",
        ],
        "safe_input_guidance": "Avoid spraying late-stage field corn unless economic thresholds are confirmed by an agronomist.",
    },
    "Potato leaf early blight": {
        "class_name": "Potato leaf early blight",
        "crop": "Potato",
        "condition": "Early Blight (Alternaria)",
        "category": "fungal",
        "severity": "Moderate",
        "symptoms": "Dark brown lesions with concentric target-board rings surrounded by yellowing tissue on older leaves.",
        "immediate_actions": [
            "Remove heavily blighted lower leaves and ensure adequate nitrogen/potassium nutrition to reduce plant stress.",
            "Apply protectant fungicide (e.g., chlorothalonil or azoxystrobin) at 7-10 day intervals if spreading.",
        ],
        "preventive_measures": [
            "Practice a 3-year crop rotation and avoid overhead watering in the evening.",
        ],
        "safe_input_guidance": "Alternate fungicide modes of action and maintain strict label spray intervals.",
    },
    "Potato leaf late blight": {
        "class_name": "Potato leaf late blight",
        "crop": "Potato",
        "condition": "Late Blight (Phytophthora)",
        "category": "fungal",
        "severity": "High",
        "symptoms": "Water-soaked dark green/black blotches with white cottony mold on leaf undersides in cool, wet weather.",
        "immediate_actions": [
            "Urgent: isolate and destroy severely infected plants/haulms immediately to stop rapid field-wide spread.",
            "Apply systemic + protectant oomycete fungicide (e.g., cymoxanil + mancozeb) promptly.",
        ],
        "preventive_measures": [
            "Plant certified blight-free seed tubers, hill soil well, and eliminate volunteer potato piles.",
        ],
        "safe_input_guidance": "Late blight spreads within days; consult local agricultural extension immediately and adhere to safety intervals.",
    },
    "Peach leaf": {
        "class_name": "Peach leaf",
        "crop": "Peach",
        "condition": "Healthy Leaf",
        "category": "healthy",
        "severity": "None",
        "symptoms": "Smooth, lance-shaped green peach leaves without curling, blistering, or shot-hole spots.",
        "immediate_actions": [
            "No treatment required; continue regular orchard monitoring.",
        ],
        "preventive_measures": [
            "Maintain dormant pruning and timely irrigation.",
        ],
        "safe_input_guidance": "No chemical sprays needed while foliage is healthy.",
    },
    "Raspberry leaf": {
        "class_name": "Raspberry leaf",
        "crop": "Raspberry",
        "condition": "Healthy Leaf",
        "category": "healthy",
        "severity": "None",
        "symptoms": "Clean compound green raspberry leaves free of rust pustules or viral mottling.",
        "immediate_actions": [
            "No treatment needed; keep trellis rows weed-free.",
        ],
        "preventive_measures": [
            "Prune spent floricanes after harvest to promote air circulation.",
        ],
        "safe_input_guidance": "Avoid unnecessary pesticide applications.",
    },
    "Soyabean leaf": {
        "class_name": "Soyabean leaf",
        "crop": "Soybean",
        "condition": "Healthy Leaf",
        "category": "healthy",
        "severity": "None",
        "symptoms": "Uniform trifoliate green soybean leaves with no rust, frogeye spot, or mosaic symptoms.",
        "immediate_actions": [
            "No treatment required; continue routine pest and moisture scouting.",
        ],
        "preventive_measures": [
            "Rotate with cereal crops and maintain balanced rhizobium inoculation.",
        ],
        "safe_input_guidance": "Preserve beneficial insects by avoiding unprompted insecticide sprays.",
    },
    "Squash Powdery mildew leaf": {
        "class_name": "Squash Powdery mildew leaf",
        "crop": "Squash",
        "condition": "Powdery Mildew",
        "category": "fungal",
        "severity": "Moderate",
        "symptoms": "White talcum-like powdery fungal patches on upper and lower leaf surfaces, leading to leaf yellowing.",
        "immediate_actions": [
            "Remove worst-affected older leaves and apply neem oil, potassium bicarbonate, or wettable sulfur.",
        ],
        "preventive_measures": [
            "Increase plant spacing, avoid excess nitrogen, and plant mildew-tolerant squash varieties.",
        ],
        "safe_input_guidance": "Do not apply sulfur when temperatures exceed 32 C to avoid leaf burn.",
    },
    "Strawberry leaf": {
        "class_name": "Strawberry leaf",
        "crop": "Strawberry",
        "condition": "Healthy Leaf",
        "category": "healthy",
        "severity": "None",
        "symptoms": "Crisp, healthy green trifoliate leaves without purple-bordered leaf scorch or spots.",
        "immediate_actions": [
            "No treatment needed; maintain straw mulch and drip irrigation.",
        ],
        "preventive_measures": [
            "Renovate beds post-harvest and remove old senescent foliage.",
        ],
        "safe_input_guidance": "No chemical treatment required.",
    },
    "Tomato Early blight leaf": {
        "class_name": "Tomato Early blight leaf",
        "crop": "Tomato",
        "condition": "Early Blight",
        "category": "fungal",
        "severity": "Moderate",
        "symptoms": "Dark brown-black spots with concentric rings ('bulls-eye') starting on lower, older tomato leaves.",
        "immediate_actions": [
            "Prune affected lower leaves up to 30 cm above soil and dispose away from the field.",
            "Apply copper-based or chlorothalonil/azoxystrobin fungicide per label directions.",
        ],
        "preventive_measures": [
            "Stake/cage plants, mulch soil to prevent rain splash, and water at the base in the morning.",
        ],
        "safe_input_guidance": "Observe pre-harvest waiting periods before picking ripe tomatoes.",
    },
    "Tomato Septoria leaf spot": {
        "class_name": "Tomato Septoria leaf spot",
        "crop": "Tomato",
        "condition": "Septoria Leaf Spot",
        "category": "fungal",
        "severity": "Moderate",
        "symptoms": "Numerous small circular spots with dark brown margins and tan/gray centers containing tiny black pycnidia.",
        "immediate_actions": [
            "Strip infected lower leaves using sanitized shears and avoid touching wet plants.",
            "Apply protective bio-fungicide (Bacillus subtilis) or labeled copper/mancozeb spray.",
        ],
        "preventive_measures": [
            "Rotate out of tomatoes for 2-3 years, control solanaceous weeds, and mulch heavily.",
        ],
        "safe_input_guidance": "Wash tools with 10% bleach or alcohol between plants to stop mechanical spread.",
    },
    "Tomato leaf": {
        "class_name": "Tomato leaf",
        "crop": "Tomato",
        "condition": "Healthy Leaf",
        "category": "healthy",
        "severity": "None",
        "symptoms": "Deep green tomato foliage free of spots, blight, curling, or mosaic mottling.",
        "immediate_actions": [
            "No treatment required; continue weekly inspection of lower canopy and undersides.",
        ],
        "preventive_measures": [
            "Maintain consistent drip watering, staking, and balanced calcium/potassium fertilization.",
        ],
        "safe_input_guidance": "No pesticide spray needed.",
    },
    "Tomato leaf bacterial spot": {
        "class_name": "Tomato leaf bacterial spot",
        "crop": "Tomato",
        "condition": "Bacterial Spot",
        "category": "bacterial",
        "severity": "High",
        "symptoms": "Small, greasy water-soaked lesions that turn dark brown/black and may drop out leaving tattered holes.",
        "immediate_actions": [
            "Remove infected transplants/leaves and stop overhead watering immediately.",
            "Apply copper bactericide tank-mixed with mancozeb early in the infection cycle.",
        ],
        "preventive_measures": [
            "Use hot-water-treated or certified pathogen-free seed and sanitize stakes/trays.",
        ],
        "safe_input_guidance": "Avoid working in wet fields; copper-resistant strains require extension verification.",
    },
    "Tomato leaf late blight": {
        "class_name": "Tomato leaf late blight",
        "crop": "Tomato",
        "condition": "Late Blight",
        "category": "fungal",
        "severity": "High",
        "symptoms": "Irregular pale-green to dark water-soaked patches turning brown-black with fuzzy white mold underneath.",
        "immediate_actions": [
            "Immediately remove and bag/burn heavily infected plants to protect neighboring crops.",
            "Apply targeted oomycete fungicide promptly if weather remains cool and humid.",
        ],
        "preventive_measures": [
            "Ensure wide spacing, avoid planting near potatoes, and choose resistant tomato hybrids.",
        ],
        "safe_input_guidance": "Alert nearby farmers/extension staff promptly due to rapid airborne spore spread.",
    },
    "Tomato leaf mosaic virus": {
        "class_name": "Tomato leaf mosaic virus",
        "crop": "Tomato",
        "condition": "Tomato Mosaic Virus (ToMV)",
        "category": "viral",
        "severity": "High",
        "symptoms": "Light- and dark-green mottled mosaic pattern with fern-like narrowing or distortion of young leaves.",
        "immediate_actions": [
            "Rogue out and destroy infected plants immediately; chemical fungicides/bactericides cannot cure viruses.",
            "Wash hands and tools thoroughly with soap/trisodium phosphate before handling healthy plants.",
        ],
        "preventive_measures": [
            "Plant ToMV-resistant varieties and prohibit tobacco handling near seedlings.",
        ],
        "safe_input_guidance": "Do not spray fungicides for viral symptoms; focus strictly on sanitation and roguing.",
    },
    "Tomato leaf yellow virus": {
        "class_name": "Tomato leaf yellow virus",
        "crop": "Tomato",
        "condition": "Tomato Yellow Leaf Curl Virus (TYLCV)",
        "category": "viral",
        "severity": "High",
        "symptoms": "Upward curling and yellowing of leaf margins, stunted shoots, and reduced flower/fruit set.",
        "immediate_actions": [
            "Uproot and bag infected plants to prevent whiteflies from spreading the virus further.",
            "Install yellow sticky traps and manage whitefly vectors using neem oil or targeted IPM insecticides.",
        ],
        "preventive_measures": [
            "Use insect-proof nursery nets, reflective mulches, and TYLCV-resistant hybrids.",
        ],
        "safe_input_guidance": "Manage whitefly vectors judiciously to protect pollinators and avoid resistance.",
    },
    "Tomato mold leaf": {
        "class_name": "Tomato mold leaf",
        "crop": "Tomato",
        "condition": "Leaf Mold (Passalora fulva)",
        "category": "fungal",
        "severity": "Moderate",
        "symptoms": "Pale yellow spots on upper leaf surfaces paired with olive-green to velvety brown mold on undersides.",
        "immediate_actions": [
            "Increase greenhouse/polyhouse ventilation immediately to lower relative humidity below 85%.",
            "Remove lower infected leaves and apply labeled copper or biological fungicide if persistent.",
        ],
        "preventive_measures": [
            "Avoid leaf wetness, space plants adequately, and grow leaf-mold-resistant hybrids.",
        ],
        "safe_input_guidance": "Humidity management is the primary control; avoid excessive spraying inside closed polyhouses.",
    },
    "grape leaf": {
        "class_name": "grape leaf",
        "crop": "Grape",
        "condition": "Healthy Leaf",
        "category": "healthy",
        "severity": "None",
        "symptoms": "Vibrant green grapevine foliage without black rot, downy mildew, or esca symptoms.",
        "immediate_actions": [
            "No treatment needed; continue shoot positioning and canopy management.",
        ],
        "preventive_measures": [
            "Maintain open trellis canopy for sunlight penetration and rapid dew drying.",
        ],
        "safe_input_guidance": "No pesticide application required.",
    },
    "grape leaf black rot": {
        "class_name": "grape leaf black rot",
        "crop": "Grape",
        "condition": "Black Rot",
        "category": "fungal",
        "severity": "High",
        "symptoms": "Circular reddish-brown leaf lesions with dark borders and tiny black spore-bearing dots.",
        "immediate_actions": [
            "Remove infected leaves and mummified berries from vines and vineyard floor.",
            "Apply recommended protective fungicide (e.g., mancozeb or myclobutanil) around bloom through early fruit set.",
        ],
        "preventive_measures": [
            "Prune vines to open the canopy and eliminate wild/abandoned grapevines nearby.",
        ],
        "safe_input_guidance": "Follow vineyard spray schedules and strictly observe pre-harvest intervals.",
    },
}


def get_disease_info(class_name: str) -> DiseaseInfo:
    """Return structured agronomic guidance for a predicted class name."""
    if class_name in DISEASE_KB:
        return DISEASE_KB[class_name]
    crop = class_name.split()[0].replace("_", " ")
    return {
        "class_name": class_name,
        "crop": crop,
        "condition": class_name,
        "category": "healthy" if class_name.lower().endswith("leaf") else "fungal",
        "severity": "Moderate",
        "symptoms": "Visual symptom detected on leaf sample.",
        "immediate_actions": ["Consult local agricultural extension service for confirmation."],
        "preventive_measures": ["Maintain field sanitation, proper spacing, and balanced irrigation."],
        "safe_input_guidance": "Confirm diagnosis before applying any chemical inputs.",
    }
