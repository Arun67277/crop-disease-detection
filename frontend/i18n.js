/* Centralized English / Hindi translation dictionary and language state manager for AgroSense */

(function (global) {
  "use strict";

  const STORAGE_KEY = "agrosense_lang";

  const TRANSLATIONS = {
    en: {
      page_title: "AgroSense — Crop Health & Field Care Portal",
      brand_name: "AgroSense",
      auth_subtitle: "Crop Health Diagnosis & Field Care Measures",
      auth_tab_signin: "Sign In",
      auth_tab_register: "Create Account",
      label_email: "Email Address",
      placeholder_login_email: "farmer@agrosense.in",
      label_password: "Password",
      placeholder_login_password: "Enter your password",
      btn_signin: "Sign In to Portal",
      demo_account_title: "Demo Farmer Account",
      btn_demo_signin: "Quick Demo Sign In",
      label_full_name: "Full Name",
      placeholder_full_name: "e.g. Arun Rajak",
      placeholder_reg_email: "you@example.com",
      label_location: "Village / District (Optional)",
      placeholder_location: "e.g. Sehore, Madhya Pradesh",
      label_reg_password: "Password (min. 6 characters)",
      placeholder_reg_password: "Create a password",
      btn_create_account: "Create Farmer Account",

      portal_subtitle: "Crop Health Diagnosis & Preventive Field Measures",
      btn_signout: "Sign Out",
      tab_diagnose: "Crop Leaf Check & Measures",
      tab_catalog: "Crop Care Guide",
      nav_agrobot: "AgroBot AI Assistant",
      sidebar_language_label: "Language",
      sidebar_menu_label: "Navigation",

      upload_heading: "1. Upload Crop Leaf Photo",
      upload_desc:
        "Upload a clear photo of the affected or healthy leaf (JPG or PNG, up to 10 MB) to see recommended crop care measures.",
      dropzone_aria: "Upload leaf image",
      dropzone_prompt_html:
        "<strong>Click to choose</strong> or drag &amp; drop a leaf photo",
      dropzone_hint:
        "Supports Tomato, Potato, Corn, Apple, Grape, Bell Pepper, Squash & more",
      preview_alt: "Selected leaf preview",

      label_crop_stage: "Crop Growth Stage",
      stage_seedling: "Seedling / Nursery",
      stage_vegetative: "Vegetative Growth",
      stage_flowering: "Flowering",
      stage_fruiting: "Fruiting / Grain Fill",

      label_humidity: "Weather / Field Humidity",
      humidity_low: "Low (Dry)",
      humidity_moderate: "Moderate",
      humidity_high: "High (Humid / Rainy)",

      btn_check_crop: "Check Crop & Get Measures",
      btn_reset: "Reset",
      samples_heading: "Try Sample Crop Leaves",

      result_heading: "2. Crop Status & Recommended Measures",
      result_empty_html:
        "Upload a leaf photo and click <strong>Check Crop &amp; Get Measures</strong> to get immediate field actions, preventive steps, and safe input guidance for your crop.",
      result_loading:
        "Checking crop leaf symptoms and preparing field care measures...",

      badge_healthy_crop: "Healthy Crop",
      badge_issue_suffix: "Issue",
      severity_none: "No Disease Risk",
      severity_prefix: "Severity",
      context_stage_label: "Stage",
      context_humidity_label: "Humidity",
      leaf_symptoms_prefix: "Leaf Symptoms",

      immediate_heading: "Immediate Measures to Take",
      preventive_heading: "Preventive Measures for Your Field",
      safe_input_heading: "Safe Input & Spray Guidance:",
      other_conditions_heading: "Other Possible Crop Conditions to Rule Out",

      catalog_heading: "Crop Care & Disease Management Guide",
      catalog_desc:
        "Browse symptoms, immediate actions, and preventive measures across supported crops.",
      catalog_search_placeholder: "Search crop, symptom, or measure...",
      filter_all_crops: "All Crops",
      card_healthy: "Healthy",
      card_immediate_label: "Immediate Measures:",
      card_preventive_label: "Preventive Care:",

      footer_text:
        "AgroSense — Early Crop Disease Detection & Farmer Field Care Portal",

      err_signin_default: "Unable to sign in.",
      err_register_default: "Registration failed.",
      err_session_expired: "Your session expired. Please sign in again.",
      err_analyze_default: "Unable to analyze this leaf photo.",
      cat_healthy: "healthy",
      cat_fungal: "fungal",
      cat_bacterial: "bacterial",
      cat_viral: "viral",
      sev_None: "None",
      sev_Moderate: "Moderate",
      sev_High: "High",

      agrobot_title: "AgroBot – AI Crop Assistant 🌱",
      agrobot_subtitle: "Ask about crops, diseases, pests, fertilizers & farming",
      agrobot_welcome:
        "Namaste! I am AgroBot, your AI Crop Assistant. Ask me anything about crops, diseases, fertilizers, and farming.",
      agrobot_placeholder: "Ask in English, Hindi, or Hinglish...",
      agrobot_send: "Send",
      agrobot_clear: "Clear Chat",
      agrobot_close: "Close chat",
      agrobot_open: "Open AgroBot AI Crop Assistant",
      agrobot_typing: "AgroBot is typing...",
      agrobot_suggestions_label: "Suggested Questions",
      agrobot_q1: "How can I protect my tomato crop?",
      agrobot_q2: "Why are my plant leaves turning yellow?",
      agrobot_q3: "Which fertilizer is suitable for wheat?",
      agrobot_q4: "How can I prevent fungal diseases?",
      agrobot_error: "Unable to reach AgroBot right now. Please try again.",
    },

    hi: {
      page_title: "AgroSense — फसल स्वास्थ्य एवं खेत देखभाल पोर्टल",
      brand_name: "AgroSense",
      auth_subtitle: "फसल रोग पहचान एवं खेत देखभाल उपाय",
      auth_tab_signin: "लॉग इन करें",
      auth_tab_register: "नया खाता बनाएं",
      label_email: "ईमेल पता",
      placeholder_login_email: "farmer@agrosense.in",
      label_password: "पासवर्ड",
      placeholder_login_password: "अपना पासवर्ड दर्ज करें",
      btn_signin: "पोर्टल में प्रवेश करें",
      demo_account_title: "डेमो किसान खाता",
      btn_demo_signin: "त्वरित डेमो लॉग इन",
      label_full_name: "पूरा नाम",
      placeholder_full_name: "जैसे: अरुण रजक",
      placeholder_reg_email: "you@example.com",
      label_location: "गाँव / जिला (वैकल्पिक)",
      placeholder_location: "जैसे: सीहोर, मध्य प्रदेश",
      label_reg_password: "पासवर्ड (न्यूनतम 6 अक्षर)",
      placeholder_reg_password: "नया पासवर्ड बनाएं",
      btn_create_account: "किसान खाता बनाएं",

      portal_subtitle: "फसल स्वास्थ्य पहचान एवं निवारक खेत उपाय",
      btn_signout: "लॉग आउट",
      tab_diagnose: "पत्ती जांच एवं उपाय",
      tab_catalog: "फसल देखभाल मार्गदर्शिका",
      nav_agrobot: "एग्रोबॉट एआई सहायक",
      sidebar_language_label: "भाषा",
      sidebar_menu_label: "नेविगेशन",

      upload_heading: "1. फसल की पत्ती की फोटो अपलोड करें",
      upload_desc:
        "सुझाए गए फसल देखभाल उपाय देखने के लिए प्रभावित या स्वस्थ पत्ती की स्पष्ट फोटो (JPG या PNG, 10 MB तक) अपलोड करें।",
      dropzone_aria: "पत्ती की फोटो अपलोड करें",
      dropzone_prompt_html:
        "<strong>फोटो चुनने के लिए क्लिक करें</strong> या पत्ती की तस्वीर यहाँ खींचकर छोड़ें",
      dropzone_hint:
        "टमाटर, आलू, मक्का, सेब, अंगूर, शिमला मिर्च, कद्दू आदि फसलों के लिए उपयोगी",
      preview_alt: "चुनी गई पत्ती का पूर्वावलोकन",

      label_crop_stage: "फसल वृद्धि अवस्था",
      stage_seedling: "पौध / नर्सरी अवस्था",
      stage_vegetative: "वानस्पतिक वृद्धि अवस्था",
      stage_flowering: "फूल आने की अवस्था",
      stage_fruiting: "फल / दाना भरने की अवस्था",

      label_humidity: "मौसम / खेत की नमी",
      humidity_low: "कम (शुष्क)",
      humidity_moderate: "मध्यम",
      humidity_high: "अधिक (नमी / बरसाती)",

      btn_check_crop: "फसल जांचें और उपाय देखें",
      btn_reset: "रीसेट करें",
      samples_heading: "नमूना पत्तियों पर आज़माएं",

      result_heading: "2. फसल की स्थिति एवं सुझाए गए उपाय",
      result_empty_html:
        "अपनी फसल के लिए तुरंत करने योग्य कदम, निवारक उपाय और सुरक्षित छिड़काव मार्गदर्शन पाने के लिए पत्ती की फोटो अपलोड करें और <strong>फसल जांचें और उपाय देखें</strong> पर क्लिक करें।",
      result_loading:
        "पत्ती के लक्षणों की जांच की जा रही है और खेत देखभाल उपाय तैयार किए जा रहे हैं...",

      badge_healthy_crop: "स्वस्थ फसल",
      badge_issue_suffix: "समस्या",
      severity_none: "कोई रोग जोखिम नहीं",
      severity_prefix: "गंभीरता",
      context_stage_label: "अवस्था",
      context_humidity_label: "नमी",
      leaf_symptoms_prefix: "पत्ती के लक्षण",

      immediate_heading: "तुरंत करने योग्य उपाय",
      preventive_heading: "खेत की सुरक्षा के लिए निवारक उपाय",
      safe_input_heading: "सुरक्षित उपयोग एवं छिड़काव मार्गदर्शन:",
      other_conditions_heading: "जांच के लिए अन्य संभावित फसल स्थितियां",

      catalog_heading: "फसल देखभाल एवं रोग प्रबंधन मार्गदर्शिका",
      catalog_desc:
        "सभी समर्थित फसलों के लक्षण, त्वरित उपाय और निवारक देखभाल निर्देश देखें।",
      catalog_search_placeholder: "फसल, लक्षण या उपाय खोजें...",
      filter_all_crops: "सभी फसलें",
      card_healthy: "स्वस्थ",
      card_immediate_label: "तुरंत उपाय:",
      card_preventive_label: "निवारक देखभाल:",

      footer_text:
        "AgroSense — प्रारंभिक फसल रोग पहचान एवं किसान खेत देखभाल पोर्टल",

      err_signin_default: "लॉग इन करने में असमर्थ।",
      err_register_default: "पंजीकरण विफल रहा।",
      err_session_expired: "आपका सत्र समाप्त हो गया है। कृपया पुनः लॉग इन करें।",
      err_analyze_default: "इस पत्ती की फोटो का विश्लेषण नहीं हो सका।",
      cat_healthy: "स्वस्थ",
      cat_fungal: "फफूंद जनित",
      cat_bacterial: "जीवाणु जनित",
      cat_viral: "विषाणु जनित",
      sev_None: "कोई नहीं",
      sev_Moderate: "मध्यम",
      sev_High: "उच्च",

      agrobot_title: "एग्रोबॉट – एआई फसल सहायक 🌱",
      agrobot_subtitle: "फसलों, रोगों, कीटों, उर्वरक और खेती से जुड़े सवाल पूछें",
      agrobot_welcome:
        "नमस्ते! मैं एग्रोबॉट हूँ, आपका एआई फसल सहायक। मुझसे फसलों, रोगों, उर्वरकों और खेती से जुड़ा कोई भी सवाल पूछें।",
      agrobot_placeholder: "अंग्रेजी, हिन्दी या हिंग्लिश में सवाल लिखें...",
      agrobot_send: "भेजें",
      agrobot_clear: "चैट साफ़ करें",
      agrobot_close: "चैट बंद करें",
      agrobot_open: "एग्रोबॉट एआई फसल सहायक खोलें",
      agrobot_typing: "एग्रोबॉट जवाब लिख रहा है...",
      agrobot_suggestions_label: "सुझाए गए सवाल",
      agrobot_q1: "मैं अपनी टमाटर की फसल की सुरक्षा कैसे कर सकता हूँ?",
      agrobot_q2: "मेरे पौधे की पत्तियां पीली क्यों पड़ रही हैं?",
      agrobot_q3: "गेहूं के लिए कौन-सा उर्वरक उपयुक्त है?",
      agrobot_q4: "मैं फफूंद जनित रोगों से बचाव कैसे कर सकता हूँ?",
      agrobot_error: "अभी एग्रोबॉट से संपर्क नहीं हो पा रहा है। कृपया पुनः प्रयास करें।",

      dynamic: {
        "Please enter a question for AgroBot.": "कृपया एग्रोबॉट के लिए कोई प्रश्न लिखें।",
        // Growth stages & humidity values (for context badge)
        seedling: "पौध / नर्सरी अवस्था",
        vegetative: "वानस्पतिक वृद्धि अवस्था",
        flowering: "फूल आने की अवस्था",
        fruiting: "फल / दाना भरने की अवस्था",
        low: "कम (शुष्क)",
        moderate: "मध्यम",
        high: "अधिक (नमी / बरसाती)",

        // Backend auth & validation messages
        "Invalid email or password.": "अमान्य ईमेल या पासवर्ड।",
        "An account with this email already exists.":
          "इस ईमेल से पहले से एक खाता मौजूद है।",
        "Please enter your full name (at least 2 characters).":
          "कृपया अपना पूरा नाम दर्ज करें (कम से कम 2 अक्षर)।",
        "Please enter a valid email address.":
          "कृपया एक मान्य ईमेल पता दर्ज करें।",
        "Password must be at least 6 characters long.":
          "पासवर्ड कम से कम 6 अक्षरों का होना चाहिए।",
        "Please sign in to access crop advisory.":
          "फसल सलाह देखने के लिए कृपया लॉग इन करें।",
        "Crop advisory service is temporarily unavailable.":
          "फसल सलाह सेवा अस्थायी रूप से अनुपलब्ध है।",
        "Image exceeds the 10 MB upload limit.":
          "छवि 10 MB की अपलोड सीमा से अधिक है।",
        "Invalid or corrupted image file. Please upload a JPG or PNG image.":
          "अमान्य या खराब छवि फ़ाइल। कृपया JPG या PNG छवि अपलोड करें।",
        "Uploaded image file is empty.": "अपलोड की गई छवि फ़ाइल खाली है।",

        // Sample leaf card names
        "Apple Scab": "सेब का स्कैब",
        "Corn Gray Leaf Spot": "मक्का ग्रे लीफ स्पॉट",
        "Grape Black Rot": "अंगूर काला सड़न (ब्लैक रॉट)",
        "Potato Late Blight": "आलू पछेती झुलसा",
        "Tomato Early Blight": "टमाटर अगेती झुलसा",
        "Tomato Healthy": "स्वस्थ टमाटर पत्ती",

        // 13 Crop Names
        Apple: "सेब",
        "Bell Pepper": "शिमला मिर्च",
        Blueberry: "ब्लूबेरी",
        Cherry: "चेरी",
        "Corn (Maize)": "मक्का",
        Potato: "आलू",
        Peach: "आड़ू",
        Raspberry: "रसभरी",
        Soybean: "सोयाबीन",
        Squash: "कद्दू / स्क्वैश",
        Strawberry: "स्ट्रॉबेरी",
        Tomato: "टमाटर",
        Grape: "अंगूर",

        // Conditions
        "Healthy Leaf": "स्वस्थ पत्ती",
        "Cedar Apple Rust": "सीडर एप्पल रस्ट (रतुआ)",
        "Bacterial Leaf Spot": "जीवाणु पत्ती धब्बा रोग",
        "Gray Leaf Spot": "ग्रे लीफ स्पॉट (भूरा पत्ती धब्बा)",
        "Northern Corn Leaf Blight": "उत्तरी मक्का पत्ती झुलसा",
        "Common Corn Rust": "मक्का का सामान्य रतुआ रोग",
        "Early Blight (Alternaria)": "अगेती झुलसा (अल्टरनेरिया)",
        "Late Blight (Phytophthora)": "पछेती झुलसा (फाइटोफ्थोरा)",
        "Powdery Mildew": "चूर्णिल आसिता (पाउडरी मिल्ड्यू)",
        "Early Blight": "अगेती झुलसा",
        "Septoria Leaf Spot": "सेप्टोरिया पत्ती धब्बा",
        "Bacterial Spot": "जीवाणु धब्बा रोग",
        "Late Blight": "पछेती झुलसा",
        "Tomato Mosaic Virus (ToMV)": "टमाटर मोज़ेक वायरस (ToMV)",
        "Tomato Yellow Leaf Curl Virus (TYLCV)":
          "टमाटर पीला पत्ती मरोड़ वायरस (TYLCV)",
        "Leaf Mold (Passalora fulva)": "पत्ती फफूंदी (लीफ मोल्ड)",
        "Black Rot": "ब्लैक रॉट (काला सड़न)",

        // Contextual Risk Alert Sentences
        "Low visual confidence (<45%): retake a closer, well-lit leaf photo against a plain background or consult an extension officer.":
          "स्पष्टता कम (<45%): कृपया सादे बैकग्राउंड में अच्छी रोशनी में पत्ती की नज़दीकी फोटो दोबारा लें या कृषि विस्तार अधिकारी से सलाह लें।",
        "High humidity amplifies fungal/bacterial sporulation - prioritize morning scouting and avoid overhead watering.":
          "अधिक नमी से फफूंद/जीवाणु रोग तेजी से फैलते हैं - सुबह खेत का निरीक्षण करें और ऊपर से पानी छिड़कने से बचें।",
        "Crop is in reproductive stage - verify pre-harvest intervals and pollinator safety before applying any spray.":
          "फसल फूल/फल अवस्था में है - किसी भी छिड़काव से पहले कटाई-पूर्व अंतराल और मधुमक्खी/परागण सुरक्षा अवश्य जांचें।",
        "No disease risk triggered; continue routine weekly monitoring.":
          "कोई रोग जोखिम नहीं पाया गया; नियमित साप्ताहिक निरीक्षण जारी रखें।",
        "Moderate spread risk; inspect adjacent plants within 5 meters for early symptoms.":
          "फैलाव का मध्यम जोखिम; प्रारंभिक लक्षणों के लिए 5 मीटर के दायरे में आसपास के पौधों की जांच करें।",

        // 27 KB Symptoms, Immediate Actions, Preventive Measures & Safe Input Guidance
        "Olive-green to dark brown velvety lesions on upper or lower leaf surfaces, leading to premature leaf drop.":
          "पत्ती की ऊपरी या निचली सतह पर जैतूनी-हरे से गहरे भूरे मखमली धब्बे, जिससे समय से पहले पत्तियां झड़ने लगती हैं।",
        "Prune and destroy heavily infected leaves and fallen orchard litter to reduce spore carryover.":
          "बीजाणु फैलाव कम करने के लिए अत्यधिक संक्रमित पत्तियों और बाग में गिरे पत्तों को काटकर नष्ट करें।",
        "Apply a recommended protective fungicide (e.g., captan or sulfur-based spray) during wet spring weather.":
          "नम मौसम के दौरान अनुशंसित सुरक्षात्मक फफूंदनाशी (जैसे कैप्टान या सल्फर आधारित स्प्रे) का छिड़काव करें।",
        "Improve canopy airflow through dormant pruning.":
          "सुसुप्तावस्था में छंटाई करके पौधों के बीच हवा का संचार बेहतर बनाएं।",
        "Avoid overhead irrigation late in the day and plant scab-resistant apple cultivars.":
          "शाम के समय ऊपर से सिंचाई से बचें और स्कैब-प्रतिरोधी सेब की किस्में लगाएं।",
        "Rotate fungicide FRAC groups to prevent resistance and follow label pre-harvest intervals.":
          "प्रतिरोधक क्षमता रोकने के लिए फफूंदनाशी के FRAC समूह बदल-बदल कर उपयोग करें और लेबल पर दिए कटाई-पूर्व अंतराल का पालन करें।",

        "Uniform green foliage with no necrotic lesions, rust pustules, or fungal coatings.":
          "एकसमान हरी पत्तियां, जिनमें कोई सूखे धब्बे, रतुआ दाने या फफूंदी की परत नहीं है।",
        "No chemical treatment required; continue routine weekly field scouting.":
          "किसी रासायनिक उपचार की आवश्यकता नहीं है; नियमित साप्ताहिक खेत निरीक्षण जारी रखें।",
        "Maintain balanced NPK fertilization, drip irrigation, and orchard floor sanitation.":
          "संतुलित एनपीके (NPK) उर्वरक, ड्रिप सिंचाई और बाग की स्वच्छता बनाए रखें।",
        "Avoid preventive broad-spectrum pesticide sprays when no disease or pest pressure is present.":
          "जब कोई रोग या कीट प्रकोप न हो तो अनावश्यक कीटनाशक छिड़काव से बचें।",

        "Bright yellow-orange spots on the upper leaf surface, often with tiny black dots in the center.":
          "पत्ती की ऊपरी सतह पर चमकीले पीले-नारंगी धब्बे, जिनके बीच में अक्सर छोटे काले बिंदु होते हैं।",
        "Remove nearby alternate host galls (juniper/cedar) within 300 m if feasible.":
          "यदि संभव हो तो 300 मीटर के दायरे में पास के वैकल्पिक मेजबान पौधों (जुनिपर/देवदार) की गांठें हटा दें।",
        "Apply targeted fungicide (e.g., myclobutanil or mancozeb) from pink-bud through early cover stages.":
          "पिंक-बड से प्रारंभिक अवस्था तक लक्षित फफूंदनाशी (जैसे माइक्लोब्यूटानिल या मैंकोज़ेब) का छिड़काव करें।",
        "Select rust-resistant apple varieties and monitor spring rainfall infection periods.":
          "रतुआ-प्रतिरोधी सेब की किस्में चुनें और वसंत की बारिश के दौरान संक्रमण की निगरानी करें।",
        "Do not spray during active bee pollination; follow local agricultural extension dosage guidelines.":
          "मधुमक्खियों के परागण समय के दौरान छिड़काव न करें; स्थानीय कृषि विस्तार केंद्र की मात्रा संबंधी सलाह का पालन करें।",

        "Smooth, vibrant green leaves free of water-soaked spots or yellowing halos.":
          "चिकनी, चमकदार हरी पत्तियां जिनमें पानी से भीगे धब्बे या पीलापन नहीं है।",
        "No intervention needed; maintain regular moisture monitoring.":
          "किसी उपचार की आवश्यकता नहीं; नियमित नमी की निगरानी बनाए रखें।",
        "Use certified disease-free seeds, mulch soil to prevent splash, and space plants for airflow.":
          "प्रमाणित रोग-मुक्त बीज का उपयोग करें, मिट्टी के छींटे रोकने के लिए मल्चिंग करें और हवा के लिए पौधों में उचित दूरी रखें।",
        "Keep chemical inputs at zero while foliage remains healthy.":
          "जब तक पत्तियां स्वस्थ रहें, रासायनिक दवाओं का उपयोग शून्य रखें।",

        "Small water-soaked spots that turn dark brown to black with yellow halos, causing defoliation.":
          "पानी से भीगे छोटे धब्बे जो पीले घेरे के साथ गहरे भूरे-काले हो जाते हैं और पत्तियां झड़ने लगती हैं।",
        "Remove severely spotted lower leaves and avoid working in the field when foliage is wet.":
          "अधिक धब्बेदार निचली पत्तियों को हटा दें और पत्तियां गीली होने पर खेत में काम करने से बचें।",
        "Spray fixed copper bactericide mixed with mancozeb as advised by local extension officers.":
          "स्थानीय कृषि अधिकारी की सलाह अनुसार मैंकोज़ेब के साथ कॉपर बैक्टीरिसाइड का छिड़काव करें।",
        "Rotate peppers out of solanaceous crops (tomato/eggplant) for 2-3 years.":
          "2-3 वर्षों तक मिर्च को सोलेनेसी फसलों (टमाटर/बैंगन) के साथ फसल चक्र में बदलें।",
        "Switch from overhead sprinklers to drip irrigation.":
          "ऊपरी स्प्रिंकलर के बजाय ड्रिप सिंचाई का उपयोग करें।",
        "Excessive copper use can cause phytotoxicity and soil buildup; apply only at recommended intervals.":
          "अधिक कॉपर के उपयोग से पौधों को नुकसान और मिट्टी में जमाव हो सकता है; केवल अनुशंसित अंतराल पर ही प्रयोग करें।",

        "Intact glossy green leaves without blight, scorch, or powdery lesions.":
          "झुलसा, झुलसन या सफेद पाउडर धब्बों के बिना स्वस्थ चमकदार हरी पत्तियां।",
        "No treatment required; continue soil pH (4.5-5.5) and moisture checks.":
          "किसी उपचार की आवश्यकता नहीं; मिट्टी का pH (4.5-5.5) और नमी जांच जारी रखें।",
        "Apply pine bark mulch and prune dead canes annually to maintain airflow.":
          "मल्चिंग करें और हवा का संचार बनाए रखने के लिए सूखी टहनियों की वार्षिक छंटाई करें।",
        "Use acidifying fertilizers carefully and avoid unnecessary foliar sprays.":
          "अम्लीय उर्वरकों का सावधानी से उपयोग करें और अनावश्यक पर्ण छिड़काव से बचें।",

        "Healthy serrated green cherry foliage without powdery mildew or shot-hole lesions.":
          "चूर्णिल आसिता या छेद वाले धब्बों से मुक्त स्वस्थ हरी चेरी की पत्तियां।",
        "No intervention needed; continue periodic canopy inspections.":
          "किसी उपचार की आवश्यकता नहीं; समय-समय पर पौधों की जांच जारी रखें।",
        "Ensure good drainage, balanced pruning, and fall leaf cleanup.":
          "अच्छी जल निकासी, संतुलित छंटाई और गिरे पत्तों की सफाई सुनिश्चित करें।",
        "No pesticide application required.":
          "किसी कीटनाशक के उपयोग की आवश्यकता नहीं है।",

        "Distinct rectangular gray-to-tan lesions restricted by leaf veins, coalescing under high humidity.":
          "पत्ती की नसों के बीच आयताकार भूरे-स्लेटी धब्बे, जो अधिक नमी में आपस में मिल जाते हैं।",
        "Scout ear-leaf and upper canopy; if threshold is exceeded before tasseling, apply a strobilurin/triazole fungicide.":
          "भुट्टे की पत्ती और ऊपरी हिस्से की जांच करें; मंजर आने से पहले प्रकोप बढ़ने पर स्ट्रोबिल्यूरिन/ट्रायाज़ोल फफूंदनाशी का छिड़काव करें।",
        "Prioritize harvesting heavily affected blocks early to reduce lodging risk.":
          "पौधों के गिरने से बचाने के लिए अधिक प्रभावित हिस्सों की कटाई प्राथमिकता से पहले करें।",
        "Plant tolerant maize hybrids and practice crop rotation with non-host legumes.":
          "सहनशील मक्का संकर किस्में लगाएं और दलहनी फसलों के साथ फसल चक्र अपनाएं।",
        "Incorporate or manage infected crop residue after harvest.":
          "कटाई के बाद संक्रमित फसल अवशेषों को मिट्टी में दबाएं या नष्ट करें।",
        "Follow label application rates and combine fungicides with resistant hybrids to avoid resistance.":
          "दवा के लेबल की मात्रा का पालन करें और रोग प्रतिरोधकता रोकने के लिए प्रतिरोधी किस्मों के साथ प्रयोग करें।",

        "Long, elliptical grayish-green to tan cigar-shaped lesions running along the leaf.":
          "पत्ती की लंबाई के साथ लंबे, सिगार के आकार के भूरे-हरे से हल्के भूरे धब्बे।",
        "Assess lesion spread on upper leaves; apply labeled foliar fungicide if infection threatens ear-fill.":
          "ऊपरी पत्तियों पर फैलाव जांचें; दाना भरने पर असर पड़ने की स्थिति में अनुशंसित फफूंदनाशी छिड़कें।",
        "Use resistant hybrids, balanced potassium nutrition, and 1-2 year rotation out of corn.":
          "रोग-प्रतिरोधी संकर किस्में, संतुलित पोटाश पोषण और 1-2 वर्ष का फसल चक्र अपनाएं।",
        "Wear protective gear during spraying and observe pre-harvest intervals.":
          "छिड़काव के समय सुरक्षा उपकरण पहनें और कटाई-पूर्व अंतराल का पालन करें।",

        "Cinnamon-brown powdery pustules scattered on both upper and lower leaf surfaces.":
          "पत्ती की ऊपरी और निचली दोनों सतहों पर दालचीनी-भूरे रंग के पाउडर जैसे उभरे दाने।",
        "Monitor cool, humid conditions; apply fungicide only on susceptible sweet corn or seed crops when pustules spread rapidly.":
          "ठंडे और नम मौसम में निगरानी रखें; तेजी से फैलने पर ही संवेदनशील स्वीट कॉर्न या बीज फसल पर फफूंदनाशी छिड़कें।",
        "Grow rust-resistant maize hybrids and plant early to escape peak windborne spore arrival.":
          "रतुआ-प्रतिरोधी मक्का किस्में उगाएं और हवा से आने वाले बीजाणुओं से बचने के लिए समय से बुवाई करें।",
        "Avoid spraying late-stage field corn unless economic thresholds are confirmed by an agronomist.":
          "कृषि विशेषज्ञ की पुष्टि के बिना देर से तैयार होने वाले मक्का में छिड़काव न करें।",

        "Dark brown lesions with concentric target-board rings surrounded by yellowing tissue on older leaves.":
          "पुरानी पत्तियों पर गहरे भूरे धब्बे जिनमें गोल छल्लेदार घेरे होते हैं और चारों ओर पत्ती पीली पड़ती है।",
        "Remove heavily blighted lower leaves and ensure adequate nitrogen/potassium nutrition to reduce plant stress.":
          "अधिक प्रभावित निचली पत्तियां हटाएं और पौधे का तनाव कम करने के लिए उचित नाइट्रोजन/पोटाश पोषण दें।",
        "Apply protectant fungicide (e.g., chlorothalonil or azoxystrobin) at 7-10 day intervals if spreading.":
          "रोग फैलने पर 7-10 दिन के अंतराल पर सुरक्षात्मक फफूंदनाशी (जैसे क्लोरोथालोनिल या एज़ोक्सीस्ट्रोबिन) का छिड़काव करें।",
        "Practice a 3-year crop rotation and avoid overhead watering in the evening.":
          "3 साल का फसल चक्र अपनाएं और शाम के समय ऊपर से सिंचाई न करें।",
        "Alternate fungicide modes of action and maintain strict label spray intervals.":
          "अलग-अलग कार्यप्रणाली वाले फफूंदनाशी बदलकर प्रयोग करें और छिड़काव अंतराल का सख्ती से पालन करें।",

        "Water-soaked dark green/black blotches with white cottony mold on leaf undersides in cool, wet weather.":
          "ठंडे व नम मौसम में पानी से भीगे गहरे हरे/काले धब्बे और पत्ती के नीचे सफेद रुई जैसी फफूंद।",
        "Urgent: isolate and destroy severely infected plants/haulms immediately to stop rapid field-wide spread.":
          "अत्यावश्यक: पूरे खेत में तेजी से फैलाव रोकने के लिए गंभीर रूप से संक्रमित पौधों को तुरंत अलग करके नष्ट करें।",
        "Apply systemic + protectant oomycete fungicide (e.g., cymoxanil + mancozeb) promptly.":
          "तुरंत सिस्टमिक + प्रोटेक्टेंट फफूंदनाशी (जैसे साइमोक्सानिल + मैंकोज़ेब) का छिड़काव करें।",
        "Plant certified blight-free seed tubers, hill soil well, and eliminate volunteer potato piles.":
          "प्रमाणित रोग-मुक्त बीज कंद लगाएं, मिट्टी ठीक से चढ़ाएं और खेत के पास पुराने आलू के ढेर हटाएं।",
        "Late blight spreads within days; consult local agricultural extension immediately and adhere to safety intervals.":
          "पछेती झुलसा कुछ ही दिनों में फैल जाता है; तुरंत कृषि विशेषज्ञ से सलाह लें और सुरक्षा अंतराल का पालन करें।",

        "Smooth, lance-shaped green peach leaves without curling, blistering, or shot-hole spots.":
          "मुड़ने, फफोले या छेद के धब्बों के बिना चिकनी, स्वस्थ हरी आड़ू की पत्तियां।",
        "No treatment required; continue regular orchard monitoring.":
          "किसी उपचार की आवश्यकता नहीं; बाग की नियमित निगरानी जारी रखें।",
        "Maintain dormant pruning and timely irrigation.":
          "सुसुप्तावस्था में छंटाई और समय पर सिंचाई बनाए रखें।",
        "No chemical sprays needed while foliage is healthy.":
          "पत्तियों के स्वस्थ रहने तक किसी रासायनिक छिड़काव की आवश्यकता नहीं है।",

        "Clean compound green raspberry leaves free of rust pustules or viral mottling.":
          "रतुआ दानों या वायरल चितकबरेपन से मुक्त साफ हरी रसभरी की पत्तियां।",
        "No treatment needed; keep trellis rows weed-free.":
          "किसी उपचार की आवश्यकता नहीं; कतारों को खरपतवार-मुक्त रखें।",
        "Prune spent floricanes after harvest to promote air circulation.":
          "हवा के संचार के लिए कटाई के बाद पुरानी टहनियों की छंटाई करें।",
        "Avoid unnecessary pesticide applications.":
          "अनावश्यक कीटनाशक छिड़काव से बचें।",

        "Uniform trifoliate green soybean leaves with no rust, frogeye spot, or mosaic symptoms.":
          "रतुआ, फ्रॉगआई धब्बे या मोज़ेक लक्षणों के बिना एकसमान हरी सोयाबीन की पत्तियां।",
        "No treatment required; continue routine pest and moisture scouting.":
          "किसी उपचार की आवश्यकता नहीं; नियमित कीट एवं नमी की जांच जारी रखें।",
        "Rotate with cereal crops and maintain balanced rhizobium inoculation.":
          "अनाज फसलों के साथ फसल चक्र अपनाएं और संतुलित राइज़ोबियम टीकाकरण बनाए रखें।",
        "Preserve beneficial insects by avoiding unprompted insecticide sprays.":
          "बिना जरूरत कीटनाशक छिड़काव से बचकर मित्र कीटों की रक्षा करें।",

        "White talcum-like powdery fungal patches on upper and lower leaf surfaces, leading to leaf yellowing.":
          "पत्ती की ऊपरी और निचली सतह पर सफेद पाउडर जैसे फफूंदी के धब्बे, जिससे पत्तियां पीली पड़ने लगती हैं।",
        "Remove worst-affected older leaves and apply neem oil, potassium bicarbonate, or wettable sulfur.":
          "सबसे अधिक प्रभावित पुरानी पत्तियों को हटाएं और नीम तेल, पोटैशियम बाइकार्बोनेट या घुलनशील सल्फर का छिड़काव करें।",
        "Increase plant spacing, avoid excess nitrogen, and plant mildew-tolerant squash varieties.":
          "पौधों के बीच दूरी बढ़ाएं, अधिक नाइट्रोजन से बचें और रोग-सहनशील किस्में लगाएं।",
        "Do not apply sulfur when temperatures exceed 32 C to avoid leaf burn.":
          "पत्तियों को जलने से बचाने के लिए 32°C से अधिक तापमान होने पर सल्फर का छिड़काव न करें।",

        "Crisp, healthy green trifoliate leaves without purple-bordered leaf scorch or spots.":
          "बैंगनी किनारों वाले धब्बों या झुलसन के बिना स्वस्थ हरी स्ट्रॉबेरी की पत्तियां।",
        "No treatment needed; maintain straw mulch and drip irrigation.":
          "किसी उपचार की आवश्यकता नहीं; पुआल मल्चिंग और ड्रिप सिंचाई बनाए रखें।",
        "Renovate beds post-harvest and remove old senescent foliage.":
          "कटाई के बाद क्यारियों को संवारें और पुरानी सूखी पत्तियां हटा दें।",
        "No chemical treatment required.":
          "किसी रासायनिक उपचार की आवश्यकता नहीं है।",

        "Dark brown-black spots with concentric rings ('bulls-eye') starting on lower, older tomato leaves.":
          "निचली, पुरानी टमाटर पत्तियों से शुरू होने वाले गहरे भूरे-काले धब्बे जिनमें गोल छल्ले ('बुल-आई') दिखते हैं।",
        "Prune affected lower leaves up to 30 cm above soil and dispose away from the field.":
          "मिट्टी से 30 सेमी ऊपर तक की प्रभावित निचली पत्तियां काटकर खेत से दूर नष्ट करें।",
        "Apply copper-based or chlorothalonil/azoxystrobin fungicide per label directions.":
          "लेबल निर्देशों के अनुसार कॉपर आधारित या क्लोरोथालोनिल/एज़ोक्सीस्ट्रोबिन फफूंदनाशी का छिड़काव करें।",
        "Stake/cage plants, mulch soil to prevent rain splash, and water at the base in the morning.":
          "पौधों को सहारा दें, बारिश के छींटों से बचाने के लिए मल्चिंग करें और सुबह जड़ के पास सिंचाई करें।",
        "Observe pre-harvest waiting periods before picking ripe tomatoes.":
          "पके टमाटर तोड़ने से पहले कटाई-पूर्व प्रतीक्षा अवधि का पालन करें।",

        "Numerous small circular spots with dark brown margins and tan/gray centers containing tiny black pycnidia.":
          "गहरे भूरे किनारों वाले कई छोटे गोल धब्बे जिनके भूरे-सफेद केंद्र में छोटे काले बिंदु होते हैं।",
        "Strip infected lower leaves using sanitized shears and avoid touching wet plants.":
          "स्वच्छ कैंची से संक्रमित निचली पत्तियां हटाएं और गीले पौधों को छूने से बचें।",
        "Apply protective bio-fungicide (Bacillus subtilis) or labeled copper/mancozeb spray.":
          "सुरक्षात्मक जैव-फफूंदनाशी (बैसिलस सबटिलिस) या अनुशंसित कॉपर/मैंकोज़ेब का छिड़काव करें।",
        "Rotate out of tomatoes for 2-3 years, control solanaceous weeds, and mulch heavily.":
          "2-3 वर्षों के लिए टमाटर का फसल चक्र बदलें, जंगली खरपतवार नियंत्रित करें और अच्छी मल्चिंग करें।",
        "Wash tools with 10% bleach or alcohol between plants to stop mechanical spread.":
          "रोग का फैलाव रोकने के लिए पौधों के बीच औजारों को 10% ब्लीच या अल्कोहल से साफ करें।",

        "Deep green tomato foliage free of spots, blight, curling, or mosaic mottling.":
          "धब्बों, झुलसा, मुड़ने या चितकबरेपन से मुक्त गहरी हरी टमाटर की पत्तियां।",
        "No treatment required; continue weekly inspection of lower canopy and undersides.":
          "किसी उपचार की आवश्यकता नहीं; निचली पत्तियों और निचली सतह की साप्ताहिक जांच जारी रखें।",
        "Maintain consistent drip watering, staking, and balanced calcium/potassium fertilization.":
          "नियमित ड्रिप सिंचाई, पौधों को सहारा और संतुलित कैल्शियम/पोटाश पोषण बनाए रखें।",
        "No pesticide spray needed.":
          "किसी कीटनाशक छिड़काव की आवश्यकता नहीं है।",

        "Small, greasy water-soaked lesions that turn dark brown/black and may drop out leaving tattered holes.":
          "छोटे, चिकने पानी से भीगे धब्बे जो गहरे भूरे/काले होकर टूट जाते हैं और पत्ती में छेद छोड़ते हैं।",
        "Remove infected transplants/leaves and stop overhead watering immediately.":
          "संक्रमित पौधे/पत्तियां हटा दें और ऊपर से पानी देना तुरंत बंद करें।",
        "Apply copper bactericide tank-mixed with mancozeb early in the infection cycle.":
          "संक्रमण की शुरुआत में मैंकोज़ेब के साथ कॉपर बैक्टीरिसाइड का छिड़काव करें।",
        "Use hot-water-treated or certified pathogen-free seed and sanitize stakes/trays.":
          "गर्म पानी से उपचारित या प्रमाणित रोग-मुक्त बीज उपयोग करें और सहारे की छड़ियों/ट्रे को कीटाणुरहित करें।",
        "Avoid working in wet fields; copper-resistant strains require extension verification.":
          "गीले खेत में काम करने से बचें; कॉपर-प्रतिरोधी रोग की पुष्टि कृषि केंद्र से कराएं।",

        "Irregular pale-green to dark water-soaked patches turning brown-black with fuzzy white mold underneath.":
          "हल्के-हरे से गहरे पानी से भीगे अनियमित धब्बे जो भूरे-काले पड़ जाते हैं और नीचे सफेद फफूंद दिखती है।",
        "Immediately remove and bag/burn heavily infected plants to protect neighboring crops.":
          "पास की फसलों को बचाने के लिए गंभीर रूप से संक्रमित पौधों को तुरंत उखाड़कर थैले में भरकर नष्ट करें।",
        "Apply targeted oomycete fungicide promptly if weather remains cool and humid.":
          "यदि मौसम ठंडा और नम बना रहे तो तुरंत लक्षित फफूंदनाशी का छिड़काव करें।",
        "Ensure wide spacing, avoid planting near potatoes, and choose resistant tomato hybrids.":
          "पौधों में पर्याप्त दूरी रखें, आलू के पास रोपाई से बचें और प्रतिरोधी संकर किस्में चुनें।",
        "Alert nearby farmers/extension staff promptly due to rapid airborne spore spread.":
          "हवा से तेजी से फैलने वाले बीजाणुओं के कारण आसपास के किसानों और कृषि अधिकारी को तुरंत सूचित करें।",

        "Light- and dark-green mottled mosaic pattern with fern-like narrowing or distortion of young leaves.":
          "नई पत्तियों पर हल्के व गहरे हरे रंग का चितकबरा मोज़ेक पैटर्न और पत्तियों का पतला होकर मुड़ना।",
        "Rogue out and destroy infected plants immediately; chemical fungicides/bactericides cannot cure viruses.":
          "संक्रमित पौधों को तुरंत उखाड़कर नष्ट करें; रासायनिक फफूंदनाशी/दवाएं वायरस को ठीक नहीं कर सकतीं।",
        "Wash hands and tools thoroughly with soap/trisodium phosphate before handling healthy plants.":
          "स्वस्थ पौधों को छूने से पहले हाथ और औजार साबुन/ट्राईसोडियम फॉस्फेट से अच्छी तरह धोएं।",
        "Plant ToMV-resistant varieties and prohibit tobacco handling near seedlings.":
          "ToMV-प्रतिरोधी किस्में लगाएं और नर्सरी के पास तंबाकू के उपयोग से बचें।",
        "Do not spray fungicides for viral symptoms; focus strictly on sanitation and roguing.":
          "वायरस लक्षणों पर फफूंदनाशी न छिड़कें; केवल स्वच्छता और संक्रमित पौधे हटाने पर ध्यान दें।",

        "Upward curling and yellowing of leaf margins, stunted shoots, and reduced flower/fruit set.":
          "पत्तियों के किनारों का ऊपर की ओर मुड़ना व पीला पड़ना, पौधे की वृद्धि रुकना और कम फूल/फल लगना।",
        "Uproot and bag infected plants to prevent whiteflies from spreading the virus further.":
          "सफेद मक्खी द्वारा वायरस का फैलाव रोकने के लिए संक्रमित पौधों को उखाड़कर थैले में बंद कर नष्ट करें।",
        "Install yellow sticky traps and manage whitefly vectors using neem oil or targeted IPM insecticides.":
          "पीले चिपचिपे जाल (येलो स्टिकी ट्रैप) लगाएं और नीम तेल या अनुशंसित आईपीएम कीटनाशक से सफेद मक्खी नियंत्रित करें।",
        "Use insect-proof nursery nets, reflective mulches, and TYLCV-resistant hybrids.":
          "कीट-रोधी नर्सरी जाली, रिफ्लेक्टिव मल्च और TYLCV-प्रतिरोधी संकर किस्मों का उपयोग करें।",
        "Manage whitefly vectors judiciously to protect pollinators and avoid resistance.":
          "परागण करने वाले कीटों की रक्षा और प्रतिरोधकता से बचने के लिए सफेद मक्खी नियंत्रण सोच-समझकर करें।",

        "Pale yellow spots on upper leaf surfaces paired with olive-green to velvety brown mold on undersides.":
          "पत्ती की ऊपरी सतह पर हल्के पीले धब्बे और निचली सतह पर जैतूनी-हरे से मखमली भूरे रंग की फफूंद।",
        "Increase greenhouse/polyhouse ventilation immediately to lower relative humidity below 85%.":
          "नमी को 85% से कम करने के लिए ग्रीनहाउस/पॉलीहाउस में तुरंत वेंटिलेशन बढ़ाएं।",
        "Remove lower infected leaves and apply labeled copper or biological fungicide if persistent.":
          "निचली संक्रमित पत्तियां हटाएं और समस्या बनी रहने पर अनुशंसित कॉपर या जैविक फफूंदनाशी छिड़कें।",
        "Avoid leaf wetness, space plants adequately, and grow leaf-mold-resistant hybrids.":
          "पत्तियों को गीला होने से बचाएं, उचित दूरी रखें और लीफ-मोल्ड-प्रतिरोधी किस्में उगाएं।",
        "Humidity management is the primary control; avoid excessive spraying inside closed polyhouses.":
          "नमी नियंत्रण ही मुख्य उपाय है; बंद पॉलीहाउस में अत्यधिक छिड़काव से बचें।",

        "Vibrant green grapevine foliage without black rot, downy mildew, or esca symptoms.":
          "काला सड़न या फफूंदी लक्षणों से मुक्त चमकदार हरी अंगूर की पत्तियां।",
        "No treatment needed; continue shoot positioning and canopy management.":
          "किसी उपचार की आवश्यकता नहीं; बेलों की छंटाई और कैनोपी प्रबंधन जारी रखें।",
        "Maintain open trellis canopy for sunlight penetration and rapid dew drying.":
          "धूप पहुंचने और ओस जल्दी सूखने के लिए बेलों की कैनोपी खुली रखें।",
        "No pesticide application required.":
          "किसी कीटनाशक के उपयोग की आवश्यकता नहीं है।",

        "Circular reddish-brown leaf lesions with dark borders and tiny black spore-bearing dots.":
          "गहरे किनारों वाले गोल लाल-भूरे धब्बे जिनके अंदर छोटे काले बीजाणु बिंदु दिखाई देते हैं।",
        "Remove infected leaves and mummified berries from vines and vineyard floor.":
          "बेलों और जमीन से संक्रमित पत्तियां तथा सूखे सड़े हुए फल हटा दें।",
        "Apply recommended protective fungicide (e.g., mancozeb or myclobutanil) around bloom through early fruit set.":
          "फूल आने से लेकर प्रारंभिक फल बनने तक अनुशंसित सुरक्षात्मक फफूंदनाशी (जैसे मैंकोज़ेब या माइक्लोब्यूटानिल) का छिड़काव करें।",
        "Prune vines to open the canopy and eliminate wild/abandoned grapevines nearby.":
          "हवा और धूप के लिए बेलों की छंटाई करें और आसपास की जंगली अंगूर की बेलें हटा दें।",
        "Follow vineyard spray schedules and strictly observe pre-harvest intervals.":
          "अंगूर बाग के छिड़काव कार्यक्रम का पालन करें और कटाई-पूर्व अंतराल का सख्ती से ध्यान रखें।",
      },
    },
  };

  let currentLang = "en";
  try {
    const saved = global.localStorage && global.localStorage.getItem(STORAGE_KEY);
    if (saved === "hi" || saved === "en") {
      currentLang = saved;
    }
  } catch {
    currentLang = "en";
  }

  const listeners = new Set();

  function getLang() {
    return currentLang;
  }

  function t(key) {
    const table = TRANSLATIONS[currentLang] || TRANSLATIONS.en;
    if (Object.prototype.hasOwnProperty.call(table, key)) {
      return table[key];
    }
    return TRANSLATIONS.en[key] !== undefined ? TRANSLATIONS.en[key] : key;
  }

  function translateValue(text) {
    if (text === null || text === undefined) return "";
    if (currentLang === "en") return text;
    const dict = TRANSLATIONS[currentLang] && TRANSLATIONS[currentLang].dynamic;
    if (dict && Object.prototype.hasOwnProperty.call(dict, text)) {
      return dict[text];
    }
    return text;
  }

  function translateRiskAlert(text) {
    if (!text || currentLang === "en") return text;
    const dict = TRANSLATIONS.hi.dynamic;
    let out = text;
    Object.keys(dict).forEach((enSentence) => {
      if (enSentence.length > 35 && out.includes(enSentence)) {
        out = out.split(enSentence).join(dict[enSentence]);
      }
    });
    return out;
  }

  function applyDomTranslations() {
    document.documentElement.lang = currentLang;
    document.title = t("page_title");

    document.querySelectorAll("[data-i18n]").forEach((el) => {
      el.textContent = t(el.dataset.i18n);
    });
    document.querySelectorAll("[data-i18n-html]").forEach((el) => {
      el.innerHTML = t(el.dataset.i18nHtml);
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      el.placeholder = t(el.dataset.i18nPlaceholder);
    });
    document.querySelectorAll("[data-i18n-aria]").forEach((el) => {
      el.setAttribute("aria-label", t(el.dataset.i18nAria));
    });
    document.querySelectorAll("[data-i18n-alt]").forEach((el) => {
      el.alt = t(el.dataset.i18nAlt);
    });

    document.querySelectorAll(".lang-btn").forEach((btn) => {
      const active = btn.dataset.lang === currentLang;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-pressed", active ? "true" : "false");
    });
  }

  function setLang(lang) {
    const next = lang === "hi" ? "hi" : "en";
    if (next === currentLang) {
      applyDomTranslations();
      return;
    }
    currentLang = next;
    try {
      global.localStorage && global.localStorage.setItem(STORAGE_KEY, currentLang);
    } catch {
      // Ignore storage errors in restricted modes
    }
    applyDomTranslations();
    listeners.forEach((fn) => fn(currentLang));
  }

  function subscribe(fn) {
    listeners.add(fn);
    return () => listeners.delete(fn);
  }

  global.AgroI18n = {
    TRANSLATIONS,
    getLang,
    setLang,
    t,
    translateValue,
    translateRiskAlert,
    applyDomTranslations,
    subscribe,
  };
})(window);
