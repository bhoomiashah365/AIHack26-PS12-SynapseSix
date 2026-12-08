"""Lightweight zero-dependency English, Hindi, and Telugu translation helper."""

from __future__ import annotations

from typing import Any

import streamlit as st

LANGUAGE_OPTIONS: dict[str, str] = {
    "en": "🌐 English",
    "hi": "🌐 हिंदी (Hindi)",
    "te": "🌐 తెలుగు (Telugu)",
}

TRANSLATIONS: dict[str, dict[str, str]] = {
    # --- Top Navigation & Brand ---
    "brand_name": {
        "en": "⚡ SynapseSix Energy",
        "hi": "⚡ सिनेप्ससिक्स एनर्जी",
        "te": "⚡ సినాప్స్‌సిక్స్ ఎనర్జీ",
    },
    "nav_home": {
        "en": "🏠 Home",
        "hi": "🏠 होम",
        "te": "🏠 హోమ్",
    },
    "nav_overview": {
        "en": "📊 Overview",
        "hi": "📊 सारांश",
        "te": "📊 అవలోకనం",
    },
    "nav_forecast": {
        "en": "🔮 Power Forecast",
        "hi": "🔮 बिजली अनुमान",
        "te": "🔮 విద్యుత్ అంచనా",
    },
    "nav_anomalies": {
        "en": "🚨 Waste & Alerts",
        "hi": "🚨 बर्बादी और अलर्ट",
        "te": "🚨 వృథా మరియు హెచ్చరికలు",
    },
    "nav_optimisation": {
        "en": "⏰ Smart Schedule",
        "hi": "⏰ स्मार्ट समय-सारणी",
        "te": "⏰ స్మార్ట్ షెడ్యూల్",
    },
    "nav_reports": {
        "en": "📄 Download Reports",
        "hi": "📄 रिपोर्ट डाउनलोड",
        "te": "📄 నివేదికలు డౌన్‌లోడ్",
    },
    # --- Sidebar ---
    "sidebar_data_source_hdr": {
        "en": "## 🔌 Data Source",
        "hi": "## 🔌 डेटा स्रोत",
        "te": "## 🔌 డేటా మూలం",
    },
    "sidebar_data_source": {
        "en": "Data Source",
        "hi": "डेटा स्रोत चुनें",
        "te": "డేటా మూలాన్ని ఎంచుకోండి",
    },
    "ds_live_api": {
        "en": "Live Smart-Meter API",
        "hi": "लाइव स्मार्ट-मीटर API",
        "te": "లైవ్ స్మార్ట్-మీటర్ API",
    },
    "ds_upload": {
        "en": "Upload Judge CSV/Excel",
        "hi": "CSV/Excel फ़ाइल अपलोड करें",
        "te": "CSV/Excel ఫైల్ అప్‌లోడ్ చేయండి",
    },
    "ds_offline": {
        "en": "Offline Demo Data",
        "hi": "ऑफ़लाइन डेमो डेटा",
        "te": "ఆఫ్‌లైన్ డెమో డేటా",
    },
    "api_online_msg": {
        "en": "Smart-Meter API Online ({count:,} readings)",
        "hi": "स्मार्ट-मीटर API चालू है ({count:,} रीडिंग)",
        "te": "స్మార్ట్-మీటర్ API ఆన్‌లైన్‌లో ఉంది ({count:,} రీడింగులు)",
    },
    "api_offline_msg": {
        "en": "Smart-Meter API offline — using local CSV fallback automatically.",
        "hi": "स्मार्ट-मीटर API बंद है — अपने-आप स्थानीय फ़ाइल का उपयोग हो रहा है।",
        "te": "స్మార్ట్-మీటర్ API ఆఫ్‌లైన్‌లో ఉంది — స్వయంచాలకంగా లోకల్ ఫైల్ ఉపయోగించబడుతోంది.",
    },
    "btn_pull_live": {
        "en": "🔄 Pull Live Meter Reading",
        "hi": "🔄 लाइव मीटर रीडिंग लाएं",
        "te": "🔄 లైవ్ మీటర్ రీడింగ్ పొందండి",
    },
    "btn_inject_spike": {
        "en": "⚡ Simulate Live Power Spike",
        "hi": "⚡ लाइव बिजली उछाल टेस्ट करें",
        "te": "⚡ లైవ్ పవర్ స్పైక్ పరీక్షించండి",
    },
    "upload_label": {
        "en": "Upload Factory CSV or Excel",
        "hi": "फ़ैक्टरी CSV या Excel अपलोड करें",
        "te": "ఫ్యాక్టరీ CSV లేదా Excel అప్‌లోడ్ చేయండి",
    },
    "upload_hint": {
        "en": "Upload a CSV/Excel file above, or sample demo data will be used until uploaded.",
        "hi": "ऊपर CSV/Excel फ़ाइल अपलोड करें, या तब तक डेमो डेटा चलेगा।",
        "te": "పైన CSV/Excel ఫైల్ అప్‌లోడ్ చేయండి, లేదా అప్పటివరకు డెమో డేటా ఉపయోగించబడుతుంది.",
    },
    "sidebar_settings_hdr": {
        "en": "## ⚙️ Electricity Rate & Shift Settings",
        "hi": "## ⚙️ बिजली दर और शिफ़्ट सेटिंग्स",
        "te": "## ⚙️ విద్యుత్ ధర మరియు షిఫ్ట్ సెట్టింగులు",
    },
    "sidebar_settings_cap": {
        "en": "Change your factory rates or shift hours, then click Update Results.",
        "hi": "फ़ैक्टरी की बिजली दर या शिफ़्ट समय बदलें और परिणाम अपडेट करें।",
        "te": "ఫ్యాక్టరీ విద్యుత్ ధరలు లేదా షిఫ్ట్ వేళలను మార్చి ఫలితాలను అప్‌డేట్ చేయండి.",
    },
    "granularity_label": {
        "en": "How Detailed Should Forecasts Be?",
        "hi": "अनुमान कितना विस्तृत हो?",
        "te": "అంచనా ఎంత వివరంగా ఉండాలి?",
    },
    "gran_hourly": {
        "en": "Hour-by-Hour (Recommended)",
        "hi": "घंटे-दर-घंटा (सुझाया गया)",
        "te": "గంటల వారీగా (సిఫార్సు చేయబడింది)",
    },
    "gran_daily": {
        "en": "Day-by-Day",
        "hi": "दिन-दर-दिन",
        "te": "రోజువారీగా",
    },
    "rates_hdr": {
        "en": "#### Electricity Prices (₹ per unit)",
        "hi": "#### बिजली की दरें (₹ प्रति यूनिट)",
        "te": "#### విద్యుత్ ధరలు (యూనిట్‌కు ₹)",
    },
    "rate_night": {
        "en": "Night Rate (Cheapest) — ₹/unit",
        "hi": "रात की दर (सबसे सस्ती) — ₹/यूनिट",
        "te": "రాత్రి ధర (అత్యంత చౌక) — ₹/యూనిట్",
    },
    "rate_day": {
        "en": "Day Rate (Normal) — ₹/unit",
        "hi": "दिन की दर (सामान्य) — ₹/यूनिट",
        "te": "పగటి ధర (సాధారణం) — ₹/యూనిట్",
    },
    "rate_evening": {
        "en": "Evening Rate (Most Expensive) — ₹/unit",
        "hi": "शाम की दर (सबसे महंगी) — ₹/यूनिट",
        "te": "సాయంత్రం ధర (అత్యంత ఖరీదైనది) — ₹/యూనిట్",
    },
    "hours_hdr": {
        "en": "#### Factory Working Hours",
        "hi": "#### फ़ैक्टरी काम के घंटे",
        "te": "#### ఫ్యాక్టరీ పని వేళలు",
    },
    "shift_start": {
        "en": "Shift Starts (hr)",
        "hi": "शिफ़्ट शुरू (घंटा)",
        "te": "షిఫ్ట్ ప్రారంభం (గంట)",
    },
    "shift_end": {
        "en": "Shift Ends (hr)",
        "hi": "शिफ़्ट समाप्त (घंटा)",
        "te": "షిఫ్ట్ ముగింపు (గంట)",
    },
    "peak_start": {
        "en": "Expensive Hours Start",
        "hi": "महंगे घंटे शुरू",
        "te": "ఖరీదైన వేళల ప్రారంభం",
    },
    "peak_end": {
        "en": "Expensive Hours End",
        "hi": "महंगे घंटे समाप्त",
        "te": "ఖరీదైన వేళల ముగింపు",
    },
    "limits_hdr": {
        "en": "#### Machine Limits & Alert Sensitivity",
        "hi": "#### मशीन सीमा और अलर्ट संवेदनशीलता",
        "te": "#### యంత్ర పరిమితులు మరియు హెచ్చరిక సున్నితత్వం",
    },
    "power_limit": {
        "en": "Factory Power Safety Limit",
        "hi": "फ़ैक्टरी पावर सुरक्षा सीमा",
        "te": "ఫ్యాక్టరీ విద్యుత్ సురక్షిత పరిమితి",
    },
    "prod_goal": {
        "en": "Daily Production Goal (%)",
        "hi": "दैनिक उत्पादन लक्ष्य (%)",
        "te": "రోజువారీ ఉత్పత్తి లక్ష్యం (%)",
    },
    "alert_sens": {
        "en": "Alert Sensitivity (%)",
        "hi": "अलर्ट संवेदनशीलता (%)",
        "te": "హెచ్చరిక సున్నితత్వం (%)",
    },
    "btn_update": {
        "en": "Update Results",
        "hi": "परिणाम अपडेट करें",
        "te": "ఫలితాలను అప్‌డేట్ చేయండి",
    },
    "spinner_updating": {
        "en": "Updating your factory savings, forecast, and alerts...",
        "hi": "आपकी फ़ैक्टरी की बचत, अनुमान और अलर्ट अपडेट हो रहे हैं...",
        "te": "మీ ఫ్యాక్టరీ ఆదా, అంచనా మరియు హెచ్చరికలు అప్‌డేట్ అవుతున్నాయి...",
    },
    "updated_in": {
        "en": "⏱ Updated in **{sec:.2f} seconds**",
        "hi": "⏱ **{sec:.2f} सेकंड** में अपडेट हुआ",
        "te": "⏱ **{sec:.2f} సెకన్లలో** అప్‌డేట్ అయింది",
    },
    # --- Home Page ---
    "home_badge": {
        "en": "⚡ Smart Factory Electricity Helper",
        "hi": "⚡ स्मार्ट फ़ैक्टरी बिजली सहायक",
        "te": "⚡ స్మార్ట్ ఫ్యాక్టరీ విద్యుత్ సహాయకుడు",
    },
    "home_headline": {
        "en": "Save Electricity & Cut Factory Power Bills Automatically",
        "hi": "बिजली बचाएं और फ़ैक्टरी का बिजली बिल अपने-आप कम करें",
        "te": "విద్యుత్ ఆదా చేయండి మరియు ఫ్యాక్టరీ కరెంట్ బిల్లును సులభంగా తగ్గించండి",
    },
    "home_subtitle": {
        "en": "Check tomorrow's power usage, spot wasted electricity right away, and run heavy machines during cheaper hours.",
        "hi": "कल की बिजली खपत देखें, तुरंत बिजली की बर्बादी पकड़ें, और भारी मशीनों को सस्ते घंटों में चलाएं।",
        "te": "రేపటి విద్యుత్ వినియోగాన్ని చూడండి, వృథాను వెంటనే గుర్తించండి మరియు భారీ యంత్రాలను చౌకైన వేళల్లో నడపండి.",
    },
    "home_btn_dashboard": {
        "en": "🚀 Open Full Dashboard",
        "hi": "🚀 पूरा डैशबोर्ड खोलें",
        "te": "🚀 పూర్తి డాష్‌బోర్డ్ తెరవండి",
    },
    "home_btn_schedule": {
        "en": "⏰ See Money-Saving Schedule",
        "hi": "⏰ पैसे बचाने वाली समय-सारणी देखें",
        "te": "⏰ డబ్బు ఆదా చేసే షెడ్యూల్ చూడండి",
    },
    "guide_heading": {
        "en": "### How to Use This Website in 3 Easy Steps",
        "hi": "### इस वेबसाइट का उपयोग 3 आसान चरणों में करें",
        "te": "### ఈ వెబ్‌సైట్‌ను 3 సులభమైన దశల్లో ఎలా ఉపయోగించాలి",
    },
    "step1_tag": {
        "en": "Step 1",
        "hi": "चरण 1",
        "te": "దశ 1",
    },
    "step1_title": {
        "en": "Check Your Power (📊 Overview & 🔮 Power Forecast)",
        "hi": "अपनी बिजली जांचें (📊 सारांश और 🔮 बिजली अनुमान)",
        "te": "మీ విద్యుత్‌ను తనిఖీ చేయండి (📊 అవలోకనం & 🔮 విద్యుత్ అంచనా)",
    },
    "step1_text": {
        "en": "Click Overview or Power Forecast in the top bar to see how much electricity your factory uses and what tomorrow's bill will look like.",
        "hi": "ऊपर बार में सारांश या बिजली अनुमान पर क्लिक करें और देखें कि आपकी फ़ैक्टरी कितनी बिजली खर्च करती है और कल कितनी जरूरत होगी।",
        "te": "పై బార్‌లో అవలోకనం లేదా విద్యుత్ అంచనాపై క్లిక్ చేసి, మీ ఫ్యాక్టరీ ఎంత విద్యుత్ వాడుతుందో మరియు రేపు ఎంత అవసరమో చూడండి.",
    },
    "step2_tag": {
        "en": "Step 2",
        "hi": "चरण 2",
        "te": "దశ 2",
    },
    "step2_title": {
        "en": "Spot Wasted Electricity (🚨 Waste & Alerts)",
        "hi": "बिजली की बर्बादी पकड़ें (🚨 बर्बादी और अलर्ट)",
        "te": "విద్యుత్ వృథాను గుర్తించండి (🚨 వృథా మరియు హెచ్చరికలు)",
    },
    "step2_text": {
        "en": "Open Waste & Alerts to see red warnings whenever a machine uses too much power or is left running during idle hours.",
        "hi": "जब कोई मशीन अचानक ज़्यादा बिजली ले या बिना काम के चालू रह जाए, तो लाल चेतावनी देखने के लिए बर्बादी और अलर्ट खोलें।",
        "te": "ఏదైనా యంత్రం అకస్మాత్తుగా ఎక్కువ విద్యుత్ వాడినా లేదా ఖాళీ సమయంలో ఆన్‌లో ఉన్నా ఎరుపు హెచ్చరికలు చూడటానికి వృథా & హెచ్చరికలు తెరవండి.",
    },
    "step3_tag": {
        "en": "Step 3",
        "hi": "चरण 3",
        "te": "దశ 3",
    },
    "step3_title": {
        "en": "Move Machines & Save Money (⏰ Smart Schedule)",
        "hi": "मशीनों का समय बदलें और पैसे बचाएं (⏰ स्मार्ट समय-सारणी)",
        "te": "యంత్రాల వేళలు మార్చి డబ్బు ఆదా చేయండి (⏰ స్మార్ట్ షెడ్యూల్)",
    },
    "step3_text": {
        "en": "Open Smart Schedule to see which machines to shift to cheaper night hours, or adjust your electricity rates in the left sidebar.",
        "hi": "यह जानने के लिए स्मार्ट समय-सारणी खोलें कि किन मशीनों को सस्ते रात के घंटों में चलाना है, या बाईं ओर बिजली दरें बदलें।",
        "te": "చౌకైన రాత్రి వేళలకు ఏ యంత్రాలను మార్చాలో చూడటానికి స్మార్ట్ షెడ్యూల్ తెరవండి, లేదా ఎడమవైపు విద్యుత్ ధరలను మార్చుకోండి.",
    },
    "shortcuts_heading": {
        "en": "### Quick Shortcuts",
        "hi": "### त्वरित शॉर्टकट",
        "te": "### త్వరిత షార్ట్‌కట్‌లు",
    },
    "sc_overview_title": {"en": "Overview", "hi": "सारांश", "te": "అవలోకనం"},
    "sc_overview_desc": {
        "en": "See big picture and monthly savings",
        "hi": "मासिक बचत और पूरा हाल देखें",
        "te": "నెలవారీ ఆదా మరియు పూర్తి వివరాలు",
    },
    "sc_forecast_title": {"en": "Power Forecast", "hi": "बिजली अनुमान", "te": "విద్యుత్ అంచనా"},
    "sc_forecast_desc": {
        "en": "Check tomorrow's expected factory power",
        "hi": "कल की संभावित बिजली खपत जांचें",
        "te": "రేపటి ఫ్యాక్టరీ విద్యుత్ అవసరం చూడండి",
    },
    "sc_anomalies_title": {"en": "Waste & Alerts", "hi": "बर्बादी और अलर्ट", "te": "వృథా & హెచ్చరికలు"},
    "sc_anomalies_desc": {
        "en": "Find sudden spikes and idle waste",
        "hi": "अचानक उछाल और खाली बर्बादी पकड़ें",
        "te": "అకస్మాత్తుగా పెరుగుదల మరియు వృథాను కనుగొనండి",
    },
    "sc_opt_title": {"en": "Smart Schedule", "hi": "स्मार्ट समय-सारणी", "te": "స్మార్ట్ షెడ్యూల్"},
    "sc_opt_desc": {
        "en": "Run heavy machines at cheaper hours",
        "hi": "भारी मशीनें सस्ते घंटों में चलाएं",
        "te": "భారీ యంత్రాలను చౌక వేళల్లో నడపండి",
    },
    "sc_reports_title": {"en": "Download Reports", "hi": "रिपोर्ट डाउनलोड", "te": "నివేదికలు డౌన్‌లోడ్"},
    "sc_reports_desc": {
        "en": "Save and print easy plant summaries",
        "hi": "आसान फ़ैक्टरी रिपोर्ट सेव व प्रिंट करें",
        "te": "సులభమైన ఫ్యాక్టరీ నివేదికలను సేవ్ చేయండి",
    },
    "open_btn": {
        "en": "Open {title}",
        "hi": "{title} खोलें",
        "te": "{title} తెరవండి",
    },
    # --- Page 1: Overview ---
    "ov_title": {
        "en": "### 📊 Today's Factory Power Summary",
        "hi": "### 📊 आज की फ़ैक्टरी बिजली रिपोर्ट",
        "te": "### 📊 నేటి ఫ్యాక్టరీ విద్యుత్ నివేదిక",
    },
    "ov_banner_title": {
        "en": "Welcome! Here is your factory's electricity report in simple words.",
        "hi": "स्वागत है! यहाँ आपकी फ़ैक्टरी की बिजली रिपोर्ट सरल शब्दों में है।",
        "te": "స్వాగతం! మీ ఫ్యాక్టరీ విద్యుత్ నివేదిక సరళమైన మాటల్లో ఇక్కడ ఉంది.",
    },
    "ov_banner_body": {
        "en": "See how much money you can save every month, how many times electricity was wasted, and how much cleaner your factory can run—without reducing daily steel production.",
        "hi": "देखें कि आप हर महीने कितने पैसे बचा सकते हैं, बिजली कितनी बार बर्बाद हुई, और बिना उत्पादन घटाए फ़ैक्टरी को कितना स्वच्छ चला सकते हैं।",
        "te": "ప్రతి నెల మీరు ఎంత డబ్బు ఆదా చేయవచ్చో, విద్యుత్ ఎన్నిసార్లు వృథా అయిందో మరియు రోజువారీ ఉత్పత్తి తగ్గకుండా ఫ్యాక్టరీని ఎలా శుభ్రంగా నడపవచ్చో చూడండి.",
    },
    "ov_kpi_savings_lbl": {
        "en": "💰 Money You Can Save Every Month",
        "hi": "💰 हर महीने बचने वाले पैसे",
        "te": "💰 ప్రతి నెల ఆదా అయ్యే డబ్బు",
    },
    "ov_kpi_savings_sub": {
        "en": "Just by running heavy machines at night instead of evening.",
        "hi": "बस भारी मशीनों को शाम की बजाय रात में चलाकर।",
        "te": "భారీ యంత్రాలను సాయంత్రం బదులు రాత్రి నడపడం ద్వారా.",
    },
    "ov_kpi_waste_lbl": {
        "en": "🚨 Power Waste Found",
        "hi": "🚨 बिजली की बर्बादी मिली",
        "te": "🚨 గుర్తించిన విద్యుత్ వృథా",
    },
    "ov_kpi_waste_val": {
        "en": "{count:,} times",
        "hi": "{count:,} बार",
        "te": "{count:,} సార్లు",
    },
    "ov_kpi_waste_sub": {
        "en": "Times a machine used extra power or was left ON unnecessarily.",
        "hi": "इतनी बार मशीन ने अतिरिक्त बिजली ली या बेवजह चालू रही।",
        "te": "యంత్రం అదనపు విద్యుత్ వాడిన లేదా అనవసరంగా ఆన్‌లో ఉన్న సందర్భాలు.",
    },
    "ov_kpi_co2_lbl": {
        "en": "🌱 Pollution Saved",
        "hi": "🌱 प्रदूषण में कमी",
        "te": "🌱 తగ్గిన కాలుష్యం",
    },
    "ov_kpi_co2_sub": {
        "en": "Smoke & pollution reduced each month by avoiding expensive evening hours.",
        "hi": "महंगे शाम के घंटों से बचकर हर महीने कम हुआ धुआँ और प्रदूषण।",
        "te": "ఖరీదైన సాయంత్రం వేళలను తప్పించడం ద్వారా ప్రతి నెల తగ్గిన పొగ & కాలుష్యం.",
    },
    "ov_action_hdr": {
        "en": "✅ What Should You Do Today?",
        "hi": "✅ आज आपको क्या करना चाहिए?",
        "te": "✅ ఈరోజు మీరు ఏమి చేయాలి?",
    },
    "ov_action_1": {
        "en": "<b>Avoid expensive evening hours ({peak_win}):</b> Electricity costs <b>₹{peak_rate:.2f} per unit</b> in the evening—more than double the cheap night rate of <b>₹{night_rate:.2f} per unit</b> ({night_win}).",
        "hi": "<b>महंगे शाम के घंटों ({peak_win}) से बचें:</b> शाम को बिजली <b>₹{peak_rate:.2f} प्रति यूनिट</b> है—जो रात की सस्ती दर <b>₹{night_rate:.2f} प्रति यूनिट</b> ({night_win}) से दोगुनी से भी ज़्यादा है।",
        "te": "<b>ఖరీదైన సాయంత్రం వేళలు ({peak_win}) తప్పించండి:</b> సాయంత్రం విద్యుత్ ధర <b>యూనిట్‌కు ₹{peak_rate:.2f}</b> — ఇది రాత్రి చౌక ధర <b>₹{night_rate:.2f}</b> ({night_win}) కంటే రెట్టింపు కన్నా ఎక్కువ.",
    },
    "ov_action_2": {
        "en": "<b>Move the {machine} to night hours first:</b> Shifting the <b>{machine}</b> gives the biggest savings right away—about <b>₹{daily:,.0f} every day</b> (<b>₹{monthly:,.0f} per month</b>) while still hitting 100% of your daily steel goal.",
        "hi": "<b>सबसे पहले {machine} को रात में चलाएं:</b> <b>{machine}</b> को शिफ़्ट करने से तुरंत सबसे बड़ी बचत होती है—लगभग <b>₹{daily:,.0f} रोज़</b> (<b>₹{monthly:,.0f} प्रति माह</b>) और आपका दैनिक लक्ष्य 100% पूरा रहता है।",
        "te": "<b>ముందుగా {machine}ను రాత్రి వేళలకు మార్చండి:</b> <b>{machine}</b>ను మార్చడం వల్ల వెంటనే గరిష్టంగా <b>రోజుకు ₹{daily:,.0f}</b> (<b>నెలకు ₹{monthly:,.0f}</b>) ఆదా అవుతుంది మరియు రోజువారీ లక్ష్యం 100% పూర్తవుతుంది.",
    },
    "ov_action_3_alerts": {
        "en": "<b>Check idle &amp; spiky machines:</b> We found <b>{spikes} sudden power jumps</b> and <b>{idle} times</b> equipment stayed ON during off-shift hours. Open <b>🚨 Waste &amp; Alerts</b> in the top bar to see exact dates and what to inspect.",
        "hi": "<b>मशीनों की जांच करें:</b> हमें <b>{spikes} अचानक बिजली उछाल</b> और <b>{idle} बार</b> बिना काम के चालू मशीनें मिली हैं। तारीख और जांच के तरीके देखने के लिए ऊपर <b>🚨 बर्बादी और अलर्ट</b> खोलें।",
        "te": "<b>యంత్రాలను తనిఖీ చేయండి:</b> <b>{spikes} అకస్మాత్తుగా విద్యుత్ పెరుగుదలలు</b> మరియు <b>{idle} సార్లు</b> పని లేని సమయంలో ఆన్‌లో ఉన్న యంత్రాలు కనిపించాయి. పూర్తి వివరాలకు పై బార్‌లో <b>🚨 వృథా మరియు హెచ్చరికలు</b> తెరవండి.",
    },
    "ov_action_3_ok": {
        "en": "<b>Machine health looks steady:</b> No unusual power spikes or idle waste were flagged.",
        "hi": "<b>मशीनों की स्थिति ठीक है:</b> कोई असामान्य उछाल या खाली बर्बादी नहीं मिली।",
        "te": "<b>యంత్రాల స్థితి బాగుంది:</b> అసాధారణ విద్యుత్ పెరుగుదలలు లేదా వృథా కనిపించలేదు.",
    },
    "ov_expander": {
        "en": "📈 View Hour-by-Hour Electricity Graph",
        "hi": "📈 घंटे-दर-घंटा बिजली ग्राफ़ देखें",
        "te": "📈 గంటల వారీ విద్యుత్ గ్రాఫ్ చూడండి",
    },
    "ov_chart_desc": {
        "en": "This graph compares your old daytime/evening machine timing (red dashed line) against the new night-friendly schedule (green line) that saves ₹{daily:,.0f} every day.",
        "hi": "यह ग्राफ़ आपकी पुरानी समय-सारणी (लाल डॉटेड लाइन) की तुलना नई रात-अनुकूल समय-सारणी (हरी लाइन) से करता है जो रोज़ ₹{daily:,.0f} बचाती है।",
        "te": "ఈ గ్రాఫ్ పాత సమయ పట్టిక (ఎరుపు చుక్కల గీత) మరియు రోజుకు ₹{daily:,.0f} ఆదా చేసే కొత్త స్మార్ట్ షెడ్యూల్ (ఆకుపచ్చ గీత) మధ్య తేడాను చూపుతుంది.",
    },
    "ov_chart_title": {
        "en": "Hour-by-Hour Electricity Use: Old Timing vs. New Money-Saving Timing",
        "hi": "घंटे-दर-घंटा बिजली उपयोग: पुराना समय बनाम नया बचत वाला समय",
        "te": "గంటల వారీ విద్యుత్ వినియోగం: పాత సమయం vs కొత్త ఆదా సమయం",
    },
    "ov_x_axis": {
        "en": "Hours of the Day",
        "hi": "दिन के घंटे",
        "te": "రోజులోని గంటలు",
    },
    "ov_y_axis": {
        "en": "Units of Electricity Used per Hour",
        "hi": "प्रति घंटे उपयोग की गई बिजली यूनिट",
        "te": "గంటకు ఉపయోగించిన విద్యుత్ యూనిట్లు",
    },
    "ov_leg_old": {
        "en": "Old Schedule (Expensive Hours)",
        "hi": "पुरानी समय-सारणी (महंगे घंटे)",
        "te": "పాత షెడ్యూల్ (ఖరీదైన వేళలు)",
    },
    "ov_leg_new": {
        "en": "New Smart Schedule (Saves Money)",
        "hi": "नई स्मार्ट समय-सारणी (पैसे बचाती है)",
        "te": "కొత్త స్మార్ట్ షెడ్యూల్ (డబ్బు ఆదా)",
    },
    # --- Page 2: Forecast ---
    "fc_title": {
        "en": "### 🔮 How Much Electricity We Will Need",
        "hi": "### 🔮 हमें कितनी बिजली की आवश्यकता होगी",
        "te": "### 🔮 మనకు ఎంత విద్యుత్ అవసరమవుతుంది",
    },
    "fc_banner_title": {
        "en": "We checked past factory usage to predict how much electricity you will need next.",
        "hi": "हमने पिछली खपत देखकर यह अनुमान लगाया है कि आगे आपकी फ़ैक्टरी को कितनी बिजली चाहिए होगी।",
        "te": "మీ ఫ్యాక్టరీకి తదుపరి ఎంత విద్యుత్ అవసరమవుతుందో అంచనా వేయడానికి గత వినియోగాన్ని పరిశీలించాము.",
    },
    "fc_banner_body": {
        "en": "Use this simple forecast to plan shifts before the day starts and keep heavy machines away from expensive evening electricity hours.",
        "hi": "दिन शुरू होने से पहले शिफ़्ट की योजना बनाने और भारी मशीनों को महंगे शाम के घंटों से दूर रखने के लिए इस अनुमान का उपयोग करें।",
        "te": "రోజు ప్రారంభమయ్యే ముందే షిఫ్ట్‌లను ప్లాన్ చేయడానికి మరియు ఖరీదైన సాయంత్రం వేళల్లో భారీ యంత్రాలను నివారించడానికి ఈ అంచనా ఉపయోగపడుతుంది.",
    },
    "fc_horizon_24h": {"en": "Next 24 Hours", "hi": "अगले 24 घंटे", "te": "తదుపరి 24 గంటలు"},
    "fc_horizon_7d": {"en": "Next 7 Days", "hi": "अगले 7 दिन", "te": "తదుపరి 7 రోజులు"},
    "fc_kpi_need_lbl": {
        "en": "⚡ Expected Electricity Needed ({horizon})",
        "hi": "⚡ अनुमानित बिजली आवश्यकता ({horizon})",
        "te": "⚡ అంచనా విద్యుత్ అవసరం ({horizon})",
    },
    "fc_units_val": {"en": "{val:,.0f} units", "hi": "{val:,.0f} यूनिट", "te": "{val:,.0f} యూనిట్లు"},
    "fc_higher": {
        "en": "Higher than usual (normally ~{usual:,.0f} units)",
        "hi": "सामान्य से अधिक (आमतौर पर ~{usual:,.0f} यूनिट)",
        "te": "సాధారణం కంటే ఎక్కువ (సాధారణంగా ~{usual:,.0f} యూనిట్లు)",
    },
    "fc_lower": {
        "en": "Lower than usual (normally ~{usual:,.0f} units)",
        "hi": "सामान्य से कम (आमतौर पर ~{usual:,.0f} यूनिट)",
        "te": "సాధారణం కంటే తక్కువ (సాధారణంగా ~{usual:,.0f} యూనిట్లు)",
    },
    "fc_same": {
        "en": "About the same as usual (~{usual:,.0f} units)",
        "hi": "लगभग सामान्य के बराबर (~{usual:,.0f} यूनिट)",
        "te": "దాదాపు సాధారణంగానే ఉంది (~{usual:,.0f} యూనిట్లు)",
    },
    "fc_kpi_busy_lbl": {
        "en": "⏰ Busiest & Most Expensive Time",
        "hi": "⏰ सबसे व्यस्त और महंगा समय",
        "te": "⏰ అత్యంత రద్దీ & ఖరీదైన సమయం",
    },
    "fc_kpi_busy_sub": {
        "en": "Power rate jumps to ₹{rate:.2f}/unit — bill climbs fastest here.",
        "hi": "बिजली दर ₹{rate:.2f}/यूनिट हो जाती है — यहाँ बिल सबसे तेज़ी से बढ़ता है।",
        "te": "విద్యుత్ ధర యూనిట్‌కు ₹{rate:.2f}కి పెరుగుతుంది — ఇక్కడ బిల్లు వేగంగా పెరుగుతుంది.",
    },
    "fc_kpi_acc_lbl": {
        "en": "✅ How Reliable Is This Estimate?",
        "hi": "✅ यह अनुमान कितना भरोसेमंद है?",
        "te": "✅ ఈ అంచనా ఎంత నమ్మదగినది?",
    },
    "fc_kpi_acc_val": {
        "en": "{acc:.1f}% Accurate",
        "hi": "{acc:.1f}% सटीक",
        "te": "{acc:.1f}% ఖచ్చితమైనది",
    },
    "fc_kpi_acc_sub": {
        "en": "Tested against real past meter readings from your factory.",
        "hi": "आपकी फ़ैक्टरी की पिछली असली मीटर रीडिंग पर परखा गया।",
        "te": "మీ ఫ్యాక్టరీ గత అసలు మీటర్ రీడింగులపై పరీక్షించబడింది.",
    },
    "fc_tbl_hdr": {
        "en": "#### Simple Daily Breakdown",
        "hi": "#### दिन का आसान विवरण",
        "te": "#### రోజువారీ సులభ వివరణ",
    },
    "fc_tbl_cap": {
        "en": "Use this quick guide to decide which hours of the day are best for heavy factory work.",
        "hi": "यह तय करने के लिए कि भारी काम किस समय करना सबसे सही है, इस तालिका को देखें।",
        "te": "భారీ ఫ్యాక్టరీ పనులకు ఏ సమయం ఉత్తమమో తెలుసుకోవడానికి ఈ పట్టికను చూడండి.",
    },
    "fc_col_time": {"en": "Time of Day", "hi": "दिन का समय", "te": "రోజు సమయం"},
    "fc_col_rate": {"en": "Electricity Rate", "hi": "बिजली दर", "te": "విద్యుత్ ధర"},
    "fc_col_use": {"en": "Expected Power Use", "hi": "अनुमानित बिजली उपयोग", "te": "అంచనా విద్యుత్ వినియోగం"},
    "fc_col_advice": {"en": "Simple Advice", "hi": "आसान सलाह", "te": "సులభమైన సలహా"},
    "fc_blk_night": {"en": "🌙 Night Hours (10:00 PM – 6:00 AM)", "hi": "🌙 रात के घंटे (10:00 PM – 6:00 AM)", "te": "🌙 రాత్రి వేళలు (10:00 PM – 6:00 AM)"},
    "fc_blk_morning": {"en": "🌅 Morning Shift (6:00 AM – 12:00 PM)", "hi": "🌅 सुबह की शिफ़्ट (6:00 AM – 12:00 PM)", "te": "🌅 ఉదయం షిఫ్ట్ (6:00 AM – 12:00 PM)"},
    "fc_blk_afternoon": {"en": "☀️ Afternoon Shift (12:00 PM – 5:00 PM)", "hi": "☀️ दोपहर की शिफ़्ट (12:00 PM – 5:00 PM)", "te": "☀️ మధ్యాహ్నం షిఫ్ట్ (12:00 PM – 5:00 PM)"},
    "fc_blk_evening": {"en": "🌆 Evening Hours (5:00 PM – 10:00 PM)", "hi": "🌆 शाम के घंटे (5:00 PM – 10:00 PM)", "te": "🌆 సాయంత్రం వేళలు (5:00 PM – 10:00 PM)"},
    "fc_rate_peak": {"en": "Expensive Evening (₹{rate:.2f}/unit)", "hi": "महंगी शाम (₹{rate:.2f}/यूनिट)", "te": "ఖరీదైన సాయంత్రం (₹{rate:.2f}/యూనిట్)"},
    "fc_rate_night": {"en": "Cheap Night Rate (₹{rate:.2f}/unit)", "hi": "सस्ती रात दर (₹{rate:.2f}/यूनिट)", "te": "చౌక రాత్రి ధర (₹{rate:.2f}/యూనిట్)"},
    "fc_rate_day": {"en": "Normal Day Rate (₹{rate:.2f}/unit)", "hi": "सामान्य दिन दर (₹{rate:.2f}/यूनिट)", "te": "సాధారణ పగటి ధర (₹{rate:.2f}/యూనిట్)"},
    "fc_adv_peak": {"en": "⚠️ Avoid heavy machines — costly hours", "hi": "⚠️ भारी मशीनें न चलाएं — महंगे घंटे", "te": "⚠️ భారీ యంత్రాలను నివారించండి — ఖరీదైన వేళలు"},
    "fc_adv_night": {"en": "✅ Good time to run heavy machines", "hi": "✅ भारी मशीनें चलाने का सबसे अच्छा समय", "te": "✅ భారీ యంత్రాలు నడపడానికి ఉత్తమ సమయం"},
    "fc_adv_day": {"en": "👍 Safe for normal daytime work", "hi": "👍 दिन के सामान्य काम के लिए ठीक समय", "te": "👍 సాధారణ పగటి పనులకు సురక్షితం"},
    "fc_exp_val": {
        "en": "~{total:,.0f} units (~{avg:,.0f}/hr)",
        "hi": "~{total:,.0f} यूनिट (~{avg:,.0f}/घंटा)",
        "te": "~{total:,.0f} యూనిట్లు (~{avg:,.0f}/గంట)",
    },
    "fc_expander": {
        "en": "📊 Show Technical Forecast Graphs",
        "hi": "📊 विस्तृत अनुमान ग्राफ़ देखें",
        "te": "📊 వివరణాత్మక అంచనా గ్రాఫ్‌లు చూడండి",
    },
    "fc_chart1_title": {
        "en": "Past Meter Readings vs. Upcoming Electricity Prediction",
        "hi": "पिछली मीटर रीडिंग बनाम आगे का बिजली अनुमान",
        "te": "గత మీటర్ రీడింగులు vs రాబోయే విద్యుత్ అంచనా",
    },
    "fc_chart2_title": {
        "en": "What Influences Your Electricity Use Most?",
        "hi": "आपकी बिजली खपत पर सबसे ज़्यादा असर किसका होता है?",
        "te": "మీ విద్యుత్ వినియోగంపై ఎక్కువ ప్రభావం చూపేవి ఏవి?",
    },
    "fc_leg_actual": {"en": "Real Meter Reading", "hi": "असली मीटर रीडिंग", "te": "అసలు మీటర్ రీడింగ్"},
    "fc_leg_est": {"en": "Our Past Estimate", "hi": "हमारा पिछला अनुमान", "te": "మా గత అంచనా"},
    "fc_leg_exp": {"en": "Expected ({horizon})", "hi": "अनुमानित ({horizon})", "te": "అంచనా ({horizon})"},
    "fc_x_time": {"en": "Date & Time", "hi": "तारीख और समय", "te": "తేదీ మరియు సమయం"},
    "fc_y_units": {"en": "Units of Electricity Used", "hi": "उपयोग की गई बिजली यूनिट", "te": "ఉపయోగించిన విద్యుత్ యూనిట్లు"},
    "fc_x_share": {"en": "Influence Share (%)", "hi": "प्रभाव हिस्सा (%)", "te": "ప్రభావ శాతం (%)"},
    # --- Page 3: Waste & Alerts ---
    "anm_title": {
        "en": "### 🚨 Where Electricity Is Being Wasted",
        "hi": "### 🚨 बिजली कहाँ बर्बाद हो रही है",
        "te": "### 🚨 విద్యుత్ ఎక్కడ వృథా అవుతోంది",
    },
    "anm_banner_title": {
        "en": "We scanned every hour of machine activity and found the exact moments electricity was wasted.",
        "hi": "हमने हर घंटे की मशीन गतिविधि जांची और बिजली बर्बाद होने के सटीक समय पकड़े हैं।",
        "te": "యంత్రాల ప్రతి గంట పనితీరును పరిశీలించి విద్యుత్ వృథా అయిన ఖచ్చితమైన సమయాలను గుర్తించాము.",
    },
    "anm_banner_body": {
        "en": "Below are the moments when a machine suddenly pulled extra power or stayed running when no work was happening, written in simple words so your team knows what to check.",
        "hi": "नीचे वे समय दिए गए हैं जब किसी मशीन ने अचानक ज़्यादा बिजली ली या बिना काम के चालू रही, ताकि आपकी टीम तुरंत जांच कर सके।",
        "te": "పని లేని సమయంలో యంత్రం ఆన్‌లో ఉన్న లేదా అకస్మాత్తుగా ఎక్కువ విద్యుత్ వాడిన సందర్భాలు క్రింద సరళంగా ఇవ్వబడ్డాయి.",
    },
    "anm_kpi_spikes_lbl": {"en": "🔴 Sudden Power Jumps", "hi": "🔴 अचानक बिजली उछाल", "te": "🔴 అకస్మాత్తుగా విద్యుత్ పెరుగుదల"},
    "anm_kpi_spikes_sub": {
        "en": "Machine suddenly pulled way more power than normal.",
        "hi": "मशीन ने अचानक सामान्य से बहुत ज़्यादा बिजली खींची।",
        "te": "యంత్రం అకస్మాత్తుగా సాధారణం కంటే చాలా ఎక్కువ విద్యుత్ తీసుకుంది.",
    },
    "anm_kpi_idle_lbl": {"en": "🟡 Machines Left Running Idle", "hi": "🟡 खाली समय में चालू मशीनें", "te": "🟡 ఖాళీ సమయంలో నడిచిన యంత్రాలు"},
    "anm_kpi_idle_sub": {
        "en": "Power was being used during break / off-shift hours.",
        "hi": "ब्रेक या बिना शिफ़्ट के घंटों में बिजली खर्च हो रही थी।",
        "te": "విరామం లేదా షిఫ్ట్ లేని వేళల్లో విద్యుత్ ఖర్చయింది.",
    },
    "anm_kpi_rel_lbl": {"en": "🛡️ Alert Reliability", "hi": "🛡️ अलर्ट भरोसेमंदी", "te": "🛡️ హెచ్చరిక నమ్మదగినతనం"},
    "anm_kpi_rel_sub": {
        "en": "Verified real problems — reliable warnings you can act on.",
        "hi": "जांचे गए असली मामले — भरोसेमंद चेतावनी जिन पर आप कार्रवाई कर सकते हैं।",
        "te": "ధృవీకరించబడిన అసలు సమస్యలు — మీరు చర్య తీసుకోగల నమ్మకమైన హెచ్చరికలు.",
    },
    "anm_recent_hdr": {
        "en": "#### Top 5 Recent Power-Waste Problems",
        "hi": "#### हाल की 5 बड़ी बिजली बर्बादी समस्याएं",
        "te": "#### ఇటీవలి 5 ప్రధాన విద్యుత్ వృథా సమస్యలు",
    },
    "anm_no_alerts": {
        "en": "Great news! No electricity waste alerts were found in your data.",
        "hi": "अच्छी खबर! आपके डेटा में बिजली बर्बादी की कोई चेतावनी नहीं मिली।",
        "te": "శుభవార్త! మీ డేటాలో విద్యుత్ వృథా హెచ్చరికలు ఏవీ కనిపించలేదు.",
    },
    "anm_filter_lbl": {"en": "Show:", "hi": "क्या दिखाएं:", "te": "ఏవి చూపించాలి:"},
    "anm_f_all": {"en": "All Recent Problems", "hi": "सभी हालिया समस्याएं", "te": "అన్ని ఇటీవలి సమస్యలు"},
    "anm_f_spikes": {"en": "Sudden Power Jumps Only", "hi": "केवल अचानक बिजली उछाल", "te": "అకస్మాత్తుగా పెరుగుదల మాత్రమే"},
    "anm_f_idle": {"en": "Machines Left Running Idle Only", "hi": "केवल खाली समय की बर्बादी", "te": "ఖాళీ సమయంలో వృథా మాత్రమే"},
    "anm_no_match": {
        "en": "No alerts match that filter.",
        "hi": "इस फ़िल्टर से कोई चेतावनी मेल नहीं खाती।",
        "te": "ఈ ఫిల్టర్‌కు సరిపోయే హెచ్చరికలు లేవు.",
    },
    "anm_shift_off": {"en": "Night / Off-Shift Hours", "hi": "रात / बिना शिफ़्ट के घंटे", "te": "రాత్రి / షిఫ్ట్ లేని వేళలు"},
    "anm_shift_on": {"en": "Work Shift Hours", "hi": "काम की शिफ़्ट के घंटे", "te": "పని షిఫ్ట్ వేళలు"},
    "anm_badge_idle": {"en": "🟡 Machine Left Running Idle", "hi": "🟡 मशीन खाली चालू रही", "te": "🟡 యంత్రం ఖాళీగా నడిచింది"},
    "anm_badge_spike": {"en": "🔴 Sudden Power Jump", "hi": "🔴 अचानक बिजली उछाल", "te": "🔴 అకస్మాత్తుగా విద్యుత్ పెరుగుదల"},
    "anm_when": {"en": "📅 When it happened:", "hi": "📅 यह कब हुआ:", "te": "📅 ఇది ఎప్పుడు జరిగింది:"},
    "anm_what": {"en": "What went wrong:", "hi": "क्या गड़बड़ हुई:", "te": "ఏమి తప్పు జరిగింది:"},
    "anm_reason": {"en": "Likely reason:", "hi": "संभावित कारण:", "te": "బహుశా కారణం:"},
    "anm_check": {"en": "🔧 What to check:", "hi": "🔧 क्या जांचें:", "te": "🔧 ఏమి తనిఖీ చేయాలి:"},
    "anm_what_idle": {
        "en": "Electricity jumped to <b>{actual:.0f} units</b> (about <b>{mult:.1f}× higher</b> than the normal ~{base:.0f} units) when no active production was scheduled.",
        "hi": "बिना किसी उत्पादन शेड्यूल के बिजली <b>{actual:.0f} यूनिट</b> तक पहुंच गई (सामान्य ~{base:.0f} यूनिट से लगभग <b>{mult:.1f}× ज़्यादा</b>)।",
        "te": "ఉత్పత్తి లేని సమయంలో విద్యుత్ <b>{actual:.0f} యూనిట్లకు</b> చేరుకుంది (సాధారణ ~{base:.0f} యూనిట్ల కంటే <b>{mult:.1f}× ఎక్కువ</b>).",
    },
    "anm_what_spike": {
        "en": "Electricity jumped to <b>{actual:.0f} units</b> (about <b>{mult:.1f}× higher</b> than the normal ~{base:.0f} units) during active factory hours.",
        "hi": "काम के घंटों के दौरान बिजली अचानक <b>{actual:.0f} यूनिट</b> तक पहुंच गई (सामान्य ~{base:.0f} यूनिट से लगभग <b>{mult:.1f}× ज़्यादा</b>)।",
        "te": "పని వేళల్లో విద్యుత్ <b>{actual:.0f} యూనిట్లకు</b> పెరిగింది (సాధారణ ~{base:.0f} యూనిట్ల కంటే <b>{mult:.1f}× ఎక్కువ</b>).",
    },
    "anm_reason_idle": {
        "en": "A heavy motor, heater, or ventilation fan was left switched ON after the work shift ended.",
        "hi": "शिफ़्ट खत्म होने के बाद कोई भारी मोटर, हीटर या वेंटिलेशन पंखा चालू रह गया था।",
        "te": "షిఫ్ట్ ముగిసిన తర్వాత భారీ మోటార్, హీటర్ లేదా వెంటిలేషన్ ఫ్యాన్ ఆన్‌లో ఉండిపోయింది.",
    },
    "anm_check_idle": {
        "en": "Ask the night or weekend supervisor to walk the floor and verify the Furnace, Rolling Mill, and fan shut-off checklist.",
        "hi": "रात या वीकेंड सुपरवाइज़र से फ़र्नेस, रोलिंग मिल और पंखों के बंद होने की चेकलिस्ट जांचने को कहें।",
        "te": "ఫర్నేస్, రోలింగ్ మిల్ మరియు ఫ్యాన్లు ఆఫ్ చేశారో లేదో రాత్రి సూపర్‌వైజర్‌తో తనిఖీ చేయించండి.",
    },
    "anm_reason_motor": {
        "en": "Motor drawing extra wasted power — equipment was working harder than normal or running inefficiently.",
        "hi": "मोटर अतिरिक्त बर्बाद बिजली खींच रही थी — उपकरण सामान्य से ज़्यादा दबाव में या कम क्षमता से चल रहा था।",
        "te": "మోటార్ అదనపు వృథా విద్యుత్ తీసుకుంటోంది — యంత్రం సాధారణం కంటే ఎక్కువ భారంతో లేదా తక్కువ సామర్థ్యంతో నడిచింది.",
    },
    "anm_check_motor": {
        "en": "Ask maintenance to check heavy induction motors, drive belts, and power capacitor panels for strain.",
        "hi": "मेंटेनेंस टीम से भारी इंडक्शन मोटर, ड्राइव बेल्ट और पावर कैपेसिटर पैनल की जांच कराएं।",
        "te": "ఇండక్షన్ మోటార్లు, డ్రైవ్ బెల్టులు మరియు పవర్ కెపాసిటర్ ప్యానెల్లను మెయింటెనెన్స్ టీమ్‌తో తనిఖీ చేయించండి.",
    },
    "anm_reason_surge": {
        "en": "Too many heavy machines started at the same time or a unit pulled a sudden surge of power.",
        "hi": "एक साथ कई भारी मशीनें चालू हो गईं या किसी मशीन ने अचानक बहुत तेज़ बिजली खींची।",
        "te": "ఒకేసారి చాలా భారీ యంత్రాలు ప్రారంభమయ్యాయి లేదా ఒక యంత్రం అకస్మాత్తుగా ఎక్కువ విద్యుత్ తీసుకుంది.",
    },
    "anm_check_surge": {
        "en": "Check the shift log for that hour to make sure heavy furnaces and rolling mills are staggered instead of starting together.",
        "hi": "उस घंटे का शिफ़्ट लॉग देखें ताकि फ़र्नेस और रोलिंग मिल को एक साथ शुरू करने की बजाय अलग-अलग समय पर चलाया जाए।",
        "te": "ఫర్నేస్ మరియు రోలింగ్ మిల్లులను ఒకేసారి కాకుండా వేర్వేరు వేళల్లో ప్రారంభించారో లేదో ఆ గంట షిఫ్ట్ లాగ్ తనిఖీ చేయండి.",
    },
    "anm_expander": {
        "en": "📉 Show Anomaly Timeline Graph",
        "hi": "📉 समय के अनुसार बर्बादी ग्राफ़ देखें",
        "te": "📉 సమయం వారీ వృథా గ్రాఫ్ చూడండి",
    },
    "anm_chart_desc": {
        "en": "Red diamonds show sudden power jumps during work hours, and orange triangles show power being wasted when the factory should be idle.",
        "hi": "लाल हीरे काम के घंटों में अचानक उछाल दिखाते हैं, और नारंगी त्रिभुज खाली समय में बर्बाद हुई बिजली दिखाते हैं।",
        "te": "ఎరుపు వజ్రాలు పని వేళల్లో అకస్మాత్తుగా పెరుగుదలను, నారింజ త్రిభుజాలు ఖాళీ సమయంలో వృథా అయిన విద్యుత్‌ను చూపుతాయి.",
    },
    "anm_chart_title": {
        "en": "Power Waste Alerts Over the Last 45 Days",
        "hi": "पिछले 45 दिनों में बिजली बर्बादी अलर्ट",
        "te": "గత 45 రోజుల్లో విద్యుత్ వృథా హెచ్చరికలు",
    },
    "anm_leg_normal": {"en": "Normal Electricity Use", "hi": "सामान्य बिजली उपयोग", "te": "సాధారణ విద్యుత్ వినియోగం"},
    "anm_leg_spike": {"en": "Sudden Power Jump", "hi": "अचानक बिजली उछाल", "te": "అకస్మాత్తుగా విద్యుత్ పెరుగుదల"},
    "anm_leg_idle": {"en": "Machine Left Running Idle", "hi": "खाली समय में चालू मशीन", "te": "ఖాళీ సమయంలో నడిచిన యంత్రం"},
    # --- Page 4: Smart Schedule ---
    "opt_title": {
        "en": "### ⏰ Run Machines at Cheaper Hours",
        "hi": "### ⏰ मशीनों को सस्ते घंटों में चलाएं",
        "te": "### ⏰ యంత్రాలను చౌకైన వేళల్లో నడపండి",
    },
    "opt_banner_title": {
        "en": "Electricity costs almost double in the evening. Here is how moving machine timings saves money without reducing daily steel output.",
        "hi": "शाम को बिजली की कीमत लगभग दोगुनी हो जाती है। जानिए बिना दैनिक स्टील उत्पादन घटाए मशीनों का समय बदलकर पैसे कैसे बचते हैं।",
        "te": "సాయంత్రం విద్యుత్ ధర దాదాపు రెట్టింపు అవుతుంది. రోజువారీ స్टील ఉత్పత్తి తగ్గకుండా యంత్రాల వేళలు మార్చి డబ్బు ఎలా ఆదా చేయాలో ఇక్కడ చూడండి.",
    },
    "opt_banner_body": {
        "en": "Every machine still runs all the hours needed to finish today's steel production target—we simply avoid expensive evening hours whenever possible.",
        "hi": "हर मशीन आज का उत्पादन लक्ष्य पूरा करने के लिए पूरे घंटे चलती है—हम बस महंगे शाम के घंटों से बचते हैं।",
        "te": "నేటి ఉత్పత్తి లక్ష్యాన్ని పూర్తి చేయడానికి ప్రతి యంత్రం అవసరమైన అన్ని గంటలు నడుస్తుంది—కేవలం ఖరీదైన సాయంత్రం వేళలను మాత్రమే తప్పిస్తాము.",
    },
    "opt_old_bill": {"en": "Old Daily Bill", "hi": "पुराना दैनिक बिल", "te": "పాత రోజువారీ బిల్లు"},
    "opt_old_val": {"en": "₹{val:,.0f} / day", "hi": "₹{val:,.0f} / दिन", "te": "₹{val:,.0f} / రోజు"},
    "opt_old_sub": {
        "en": "Running heavy machines during expensive evening hours.",
        "hi": "महंगे शाम के घंटों में भारी मशीनें चलाना।",
        "te": "ఖరీదైన సాయంత్రం వేళల్లో భారీ యంత్రాలను నడపడం.",
    },
    "opt_new_bill": {"en": "New Smart Bill", "hi": "नया स्मार्ट बिल", "te": "కొత్త స్మార్ట్ బిల్లు"},
    "opt_new_sub": {
        "en": "Running the exact same output during cheaper hours.",
        "hi": "सस्ते घंटों में बिल्कुल उतना ही उत्पादन करना।",
        "te": "చౌకైన వేళల్లో అదే స్థాయి ఉత్పత్తిని పూర్తి చేయడం.",
    },
    "opt_save_lbl": {"en": "💰 You Save", "hi": "💰 आपकी बचत", "te": "💰 మీ ఆదా"},
    "opt_save_val": {
        "en": "₹{daily:,.0f} / day (₹{monthly:,.0f} / mo)",
        "hi": "₹{daily:,.0f} / दिन (₹{monthly:,.0f} / माह)",
        "te": "₹{daily:,.0f} / రోజు (₹{monthly:,.0f} / నెల)",
    },
    "opt_save_sub": {
        "en": "100% of your daily production target is still completed on time!",
        "hi": "आपका 100% दैनिक उत्पादन लक्ष्य समय पर पूरा होता है!",
        "te": "మీ 100% రోజువారీ ఉత్పత్తి లక్ష్యం సమయానికి పూర్తవుతుంది!",
    },
    "opt_moves_hdr": {
        "en": "#### Step-by-Step Machine Move Instructions",
        "hi": "#### मशीन समय बदलने के आसान निर्देश",
        "te": "#### యంత్రాల వేళలు మార్చే సూచనలు",
    },
    "opt_moves_cap": {
        "en": "Share this simple timing table with your shift supervisor.",
        "hi": "यह सरल समय-सारणी अपने शिफ़्ट सुपरवाइज़र के साथ साझा करें।",
        "te": "ఈ సులభమైన టైమింగ్ పట్టికను మీ షిఫ్ట్ సూపర్‌వైజర్‌తో పంచుకోండి.",
    },
    "opt_col_machine": {"en": "Machine Name", "hi": "मशीन का नाम", "te": "యంత్రం పేరు"},
    "opt_col_old": {"en": "Old Timing (Expensive)", "hi": "पुराना समय (महंगा)", "te": "పాత సమయం (ఖరీదైనది)"},
    "opt_col_new": {"en": "New Timing (Cheaper)", "hi": "नया समय (सस्ता)", "te": "కొత్త సమయం (చౌకైనది)"},
    "opt_col_saved": {"en": "Money Saved", "hi": "बचे हुए पैसे", "te": "ఆదా అయిన డబ్బు"},
    "opt_col_reason": {"en": "Simple Reason", "hi": "आसान कारण", "te": "సులభమైన కారణం"},
    "opt_reason_hvac": {
        "en": "Switches cooling to low-power Eco Mode automatically whenever heavy furnaces are turned off.",
        "hi": "जब भारी फ़र्नेस बंद होते हैं तो कूलिंग अपने-आप कम-बिजली इको मोड में चली जाती है।",
        "te": "భారీ ఫర్నేస్‌లు ఆఫ్ అయినప్పుడు కూలింగ్ స్వయంచాలకంగా తక్కువ విద్యుత్ ఇకో మోడ్‌లోకి మారుతుంది.",
    },
    "opt_reason_night": {
        "en": "Moved out of expensive {peak_win} evening rate (₹{peak_rate:.2f}/unit) into cheap {night_win} night rate (₹{night_rate:.2f}/unit).",
        "hi": "महंगे {peak_win} शाम के समय (₹{peak_rate:.2f}/यूनिट) से हटाकर सस्ते {night_win} रात के समय (₹{night_rate:.2f}/यूनिट) में किया गया।",
        "te": "ఖరీదైన {peak_win} సాయంత్రం ధర (₹{peak_rate:.2f}/యూనిట్) నుండి చౌకైన {night_win} రాత్రి ధర (₹{night_rate:.2f}/యూనిట్)కు మార్చబడింది.",
    },
    "opt_reason_day": {
        "en": "Shifted out of expensive {peak_win} evening hours (₹{peak_rate:.2f}/unit) into normal daytime hours (₹{day_rate:.2f}/unit).",
        "hi": "महंगे {peak_win} शाम के समय (₹{peak_rate:.2f}/यूनिट) से हटाकर सामान्य दिन के समय (₹{day_rate:.2f}/यूनिट) में किया गया।",
        "te": "ఖరీదైన {peak_win} సాయంత్రం వేళల (₹{peak_rate:.2f}/యూనిట్) నుండి సాధారణ పగటి వేళల (₹{day_rate:.2f}/యూనిట్)కు మార్చబడింది.",
    },
    "opt_reason_keep": {
        "en": "Scheduled during cheaper hours while keeping full daily steel output.",
        "hi": "पूरा दैनिक स्टील उत्पादन बनाए रखते हुए सस्ते घंटों में तय किया गया।",
        "te": "పూర్తి రోజువారీ స్టీల్ ఉత్పత్తిని కొనసాగిస్తూ చౌకైన వేళల్లో అమర్చబడింది.",
    },
    "opt_expander": {
        "en": "🗓️ Show Visual Machine Timetable & Rate Chart",
        "hi": "🗓️ मशीन समय-सारणी और बिजली दर ग्राफ़ देखें",
        "te": "🗓️ యంత్రాల టైమ్‌టేబుల్ & ధరల గ్రాఫ్ చూడండి",
    },
    "opt_chart_desc": {
        "en": "Top chart shows green & blue smart running hours staying out of the red expensive evening zone. Bottom chart shows how electricity prices change across 24 hours.",
        "hi": "ऊपरी चार्ट दिखाता है कि मशीनें लाल महंगे शाम क्षेत्र से बाहर रहती हैं। निचला चार्ट 24 घंटे की बिजली दर दिखाता है।",
        "te": "పై చార్ట్ యంత్రాలు ఎరుపు ఖరీదైన సాయంత్రం వేళలకు దూరంగా ఎలా నడుస్తాయో చూపుతుంది. క్రింది చార్ట్ 24 గంటల విద్యుత్ ధరలను చూపుతుంది.",
    },
    "opt_gantt_title": {"en": "Visual 24-Hour Machine Timetable", "hi": "24 घंटे की मशीन समय-सारणी", "te": "24 గంటల యంత్ర టైమ్‌టేబుల్"},
    "opt_rate_title": {"en": "Electricity Price Throughout the Day (₹ per Unit)", "hi": "पूरे दिन बिजली की कीमत (₹ प्रति यूनिट)", "te": "రోజంతా విద్యుత్ ధర (యూనిట్‌కు ₹)"},
    "opt_y_price": {"en": "Price per Unit (₹)", "hi": "प्रति यूनिट कीमत (₹)", "te": "యూనిట్ ధర (₹)"},
    "opt_peak_annot": {"en": "Expensive Evening Hours (Avoided)", "hi": "महंगे शाम के घंटे (बचाए गए)", "te": "ఖరీదైన సాయంత్రం వేళలు (తప్పించబడ్డాయి)"},
    # --- Page 5: Reports ---
    "rep_title": {
        "en": "### 📄 Save & Share Easy Summaries",
        "hi": "### 📄 आसान रिपोर्ट सेव और साझा करें",
        "te": "### 📄 సులభమైన నివేదికలను సేవ్ & షేర్ చేయండి",
    },
    "rep_banner_title": {
        "en": "Download ready-to-print summaries to share with your manager, accounts team, or floor supervisor.",
        "hi": "अपने मैनेजर, अकाउंट्स टीम या फ़्लोर सुपरवाइज़र के साथ साझा करने के लिए प्रिंट-तैयार रिपोर्ट डाउनलोड करें।",
        "te": "మీ మేనేజర్, అకౌంట్స్ టీమ్ లేదా ఫ్లోర్ సూపర్‌వైజర్‌తో పంచుకోవడానికి ప్రింట్‌కు సిద్ధంగా ఉన్న నివేదికలను డౌన్‌లోడ్ చేయండి.",
    },
    "rep_banner_body": {
        "en": "Every spreadsheet opens directly in Microsoft Excel or Google Sheets—no special software required.",
        "hi": "हर स्प्रेडशीट सीधे Microsoft Excel या Google Sheets में खुलती है—किसी खास सॉफ़्टवेयर की ज़रूरत नहीं।",
        "te": "ప్రతి స్ప్రెడ్‌షీట్ నేరుగా Microsoft Excel లేదా Google Sheetsలో తెరుచుకుంటుంది—ప్రత్యేక సాఫ్ట్‌వేర్ అవసరం లేదు.",
    },
    "rep_1_title": {
        "en": "1. Supervisor's Daily Machine Timetable",
        "hi": "1. सुपरवाइज़र की दैनिक मशीन समय-सारणी",
        "te": "1. సూపర్‌వైజర్ రోజువారీ యంత్ర టైమ్‌టేబుల్",
    },
    "rep_1_desc": {
        "en": "<b>Best for:</b> Floor &amp; shift supervisors — shows the exact hours and expected bill for the money-saving machine timetable.",
        "hi": "<b>किसके लिए उपयोगी:</b> फ़्लोर और शिफ़्ट सुपरवाइज़र — पैसे बचाने वाली मशीन समय-सारणी के सटीक घंटे और बिल दिखाता है।",
        "te": "<b>ఎవరికి ఉపయోగం:</b> ఫ్లోర్ & షిఫ్ట్ సూపర్‌వైజర్లకు — డబ్బు ఆదా చేసే యంత్ర వేళలు మరియు అంచనా బిల్లును చూపుతుంది.",
    },
    "rep_1_btn": {
        "en": "⬇️ Download Machine Timetable (Excel CSV)",
        "hi": "⬇️ मशीन समय-सारणी डाउनलोड करें (CSV)",
        "te": "⬇️ యంత్ర టైమ్‌టేబుల్ డౌన్‌లోడ్ (CSV)",
    },
    "rep_2_title": {
        "en": "2. List of Electricity Waste Warnings",
        "hi": "2. बिजली बर्बादी चेतावनियों की सूची",
        "te": "2. విద్యుత్ వృథా హెచ్చరికల జాబితా",
    },
    "rep_2_desc": {
        "en": "<b>Best for:</b> Night supervisors &amp; maintenance — lists every sudden power spike and idle-running warning with dates and times.",
        "hi": "<b>किसके लिए उपयोगी:</b> रात के सुपरवाइज़र और मेंटेनेंस — हर अचानक बिजली उछाल और खाली चलने की चेतावनी की तारीख व समय।",
        "te": "<b>ఎవరికి ఉపయోగం:</b> రాత్రి సూపర్‌వైజర్లు & మెయింటెనెన్స్ — ప్రతి అకస్మాత్తు విద్యుత్ పెరుగుదల మరియు ఖాళీ వృథా తేదీ & సమయం.",
    },
    "rep_2_btn": {
        "en": "⬇️ Download Waste Warnings (Excel CSV)",
        "hi": "⬇️ बर्बादी चेतावनी सूची डाउनलोड करें (CSV)",
        "te": "⬇️ వృథా హెచ్చరికలు డౌన్‌లోడ్ (CSV)",
    },
    "rep_3_title": {
        "en": "3. Tomorrow's Power & Bill Estimate",
        "hi": "3. कल की बिजली और बिल अनुमान",
        "te": "3. రేపటి విద్యుత్ మరియు బిల్లు అంచనా",
    },
    "rep_3_desc": {
        "en": "<b>Best for:</b> Operations &amp; shift planners — lists expected electricity units needed for the upcoming hours or days.",
        "hi": "<b>किसके लिए उपयोगी:</b> संचालन और शिफ़्ट योजनाकार — आने वाले घंटों या दिनों की अनुमानित बिजली खपत।",
        "te": "<b>ఎవరికి ఉపయోగం:</b> ఆపరేషన్స్ & షిఫ్ట్ ప్లానర్లు — రాబోయే గంటలు లేదా రోజులకు అవసరమైన అంచనా విద్యుత్ యూనిట్లు.",
    },
    "rep_3_btn": {
        "en": "⬇️ Download Power Estimate (Excel CSV)",
        "hi": "⬇️ बिजली अनुमान डाउनलोड करें (CSV)",
        "te": "⬇️ విద్యుత్ అంచనా డౌన్‌లోడ్ (CSV)",
    },
    "rep_4_title": {
        "en": "4. Complete Monthly Savings Summary",
        "hi": "4. संपूर्ण मासिक बचत सारांश",
        "te": "4. పూర్తి నెలవారీ ఆదా నివేదిక",
    },
    "rep_4_desc": {
        "en": "<b>Best for:</b> Plant managers &amp; accounts — puts monthly rupee savings, pollution reduced, and reliability checks into one summary file.",
        "hi": "<b>किसके लिए उपयोगी:</b> प्लांट मैनेजर और अकाउंट्स — मासिक बचत, प्रदूषण में कमी और जांच सारांश एक फ़ाइल में।",
        "te": "<b>ఎవరికి ఉపయోగం:</b> ప్లాంట్ మేనేజర్లు & అకౌంట్స్ — నెలవారీ రూపాయల ఆదా, తగ్గిన కాలుష్యం ఒకే ఫైల్‌లో.",
    },
    "rep_4_btn": {
        "en": "⬇️ Download Monthly Savings Summary (JSON)",
        "hi": "⬇️ मासिक बचत सारांश डाउनलोड करें (JSON)",
        "te": "⬇️ నెలవారీ ఆదా నివేదిక డౌన్‌లోడ్ (JSON)",
    },
    "rep_preview_exp": {
        "en": "👀 Preview Files Before Downloading (Optional)",
        "hi": "👀 डाउनलोड से पहले फ़ाइलें देखें (वैकल्पिक)",
        "te": "👀 డౌన్‌లోడ్ ముందు ఫైల్‌లను చూడండి (ఐచ్ఛికం)",
    },
    "rep_tab_1": {"en": "Daily Machine Timetable", "hi": "दैनिक मशीन समय-सारणी", "te": "రోజువారీ యంత్ర టైమ్‌టేబుల్"},
    "rep_tab_2": {"en": "Electricity Waste Warnings", "hi": "बिजली बर्बादी चेतावनियाँ", "te": "విద్యుత్ వృథా హెచ్చరికలు"},
    "rep_tab_3": {"en": "Tomorrow's Power Estimate", "hi": "कल का बिजली अनुमान", "te": "రేపటి విద్యుత్ అంచనా"},
}


def t(key: str, lang: str | None = None, **kwargs: Any) -> str:
    """Translate key into the active language (en/hi/te), falling back safely to English."""
    active_lang = lang
    if active_lang is None:
        try:
            active_lang = st.session_state.get("lang", "en")
        except Exception:
            active_lang = "en"

    entry = TRANSLATIONS.get(key)
    if not entry:
        return key

    text = entry.get(active_lang) or entry.get("en") or key
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            return text
    return text
