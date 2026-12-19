"""Screen text in three languages, advice for each scam type, and made-up samples."""

import io
from datetime import timedelta

from PIL import Image, ImageDraw, ImageFont

LANGUAGES = {"English": "English", "తెలుగు": "Telugu", "हिन्दी": "Hindi"}
SPEECH_CODES = {"English": "en", "Telugu": "te", "Hindi": "hi"}

TEXT = {
    "English": {
        "tagline": "Tell us what happened. We check it against your bank messages and prepare a report you can submit.",
        "badge": "Prototype. Use made-up details only. Never enter an OTP, PIN or password.",
        "urgent": "Do this first",
        "u1": "Call 1930", "u1d": "National cyber fraud helpline",
        "u2": "Call your bank", "u2d": "Use the number printed on your card",
        "u3": "cybercrime.gov.in", "u3d": "Submit your complaint here",
        "samples": "Try a made-up story",
        "s_kyc": "Fake KYC call", "s_qr": "QR code scam", "s_job": "Fake job",
        "step1": "1. What happened?",
        "story": "Your story", "story_ph": "Who contacted you? What did they ask you to do? How much money went, and when?",
        "mic": "Or speak your story", "heard": "Added to your story. Please check the words above.",
        "sms": "Bank or wallet SMS", "sms_ph": "Paste every message about money leaving your account",
        "shots": "Payment screenshots", "sample_shot": "Sample screenshot",
        "privacy": "We don't save anything. We try to hide OTPs, PINs and card numbers in typed text before AI reads it, but unusual formats can be missed. Screenshots and recordings are sent as they are. AI services (Groq, Google) process what you add. The Listen buttons send the text they read to Microsoft's voice service.",
        "check": "Check my details", "checking": "Reading and comparing...",
        "need_input": "Add your story, an SMS or a screenshot first.",
        "none": "No payments were found. Add the amount and time, or paste the bank SMS.",
        "changed": "You changed something above. Check your details again to update the results.",
        "step2": "2. Check each payment",
        "since": "Time since first payment", "total": "Total lost", "count": "Fraud payments", "open": "Questions left",
        "time_unknown": "Not known", "min": "{m} min", "hr": "{h} hr {m} min", "day": "{d} days",
        "hurry": "Reporting early may help. Call 1930 now if you haven't, even before finishing this page.",
        "payment": "Payment {n}",
        "match": "Matches your story", "evidence": "Found in your evidence", "amount_differs": "Amount is different",
        "not_in_story": "Not in your story", "story_only": "Only in your story",
        "from": "Found in", "sms_s": "SMS", "screenshot_s": "screenshot", "story_s": "your story",
        "q_amount": "You said {a}, but the {src} shows {b}. Which is correct?",
        "q_fraud": "Your {src} shows {a}, which you didn't mention. Was this fraud too?",
        "yes": "Yes, fraud", "no": "No, this was not fraud",
        "q_id": "Transaction ID", "q_id_help": "Look in the bank SMS or your payment app's history. You can leave this empty.",
        "q_id_say": "Payment {n}: please find the transaction ID in your SMS or payment app history.",
        "edit": "Correct details", "amount": "Amount", "date": "Date", "time": "Time", "bank": "Bank or wallet", "payee": "Paid to",
        "listen_q": "Listen to the questions", "no_q": "There are no questions left.",
        "step3": "3. Your report",
        "pending": "Answer the questions above first. Unanswered payments are left out of the report.",
        "no_fraud": "Mark at least one payment as fraud to prepare a report.",
        "not_filed": "This is not filed yet. You must submit it yourself. We can't promise that money will be recovered.",
        "copy": "Use the copy button at the top right of the box.", "download": "Download report",
        "call": "What to say on 1930",
        "script": "Hello, I want to report an online payment fraud. I lost {total} in {n} payment(s). {list} Please register my complaint and send me the acknowledgement number.",
        "script_item": "{a}, time {t}, from {b}, transaction ID {i}.",
        "unknown": "not known", "your_bank": "my bank or wallet",
        "write_ack": "Keep the acknowledgement number, which usually comes by SMS. Never share an OTP or PIN on any call.",
        "next": "What to do next", "bank_call": "Call {b} about payment {p}.", "your_bank2": "your bank or wallet",
        "listen": "Listen to the steps", "making": "Making audio...",
        "ai_fail": "This part could not be read: {e}",
        "q_evidence": "Your {src} shows a payment of {a}. Was this fraud?",
        "q_missing": "How much was payment {n}?",
        "remove_sample": "Remove sample screenshot",
        "busy": "The AI service is busy or unavailable. Try again in a minute, or call 1930 now.",
        "no_speech": "No speech was heard. Try again, or type what happened.",
        "tts_fail": "Audio is not available right now. Try again in a minute.",
        "steps": [
            "Call 1930 now and report the payments.",
            "Call your bank on the number printed on your card. Ask them to block the account or card.",
            "Use the acknowledgement number from 1930 to complete your complaint at cybercrime.gov.in. Keep the number safe.",
            "Keep the SMS, screenshots and caller's number. Don't delete anything.",
            "Don't pay anyone who promises to get your money back. That can be a second scam.",
        ],
        "remote": "Disconnect the internet and remove the screen-sharing app. Change your banking passwords from another phone.",
        "scam": {
            "kyc": "Don't answer that caller again. Banks don't ask for an OTP, PIN or app install to update KYC.",
            "qr": "Don't scan or approve anything more. You never need to scan a code or enter a PIN to receive money.",
            "job": "Stop all payments for tasks, fees or withdrawals. Save the chat before you leave the group.",
            "otp": "Change your PIN and passwords now, and ask the bank to block the card.",
            "investment": "Don't pay any tax or fee to withdraw. Save the app name, website and chats.",
            "other": "Block the person, but save their number and messages first.",
        },
    },
    "Telugu": {
        "tagline": "ఏం జరిగిందో చెప్పండి. మీ బ్యాంక్ మెసేజ్‌లతో పోల్చి, మీరు సమర్పించగల రిపోర్ట్ తయారు చేస్తాం.",
        "badge": "ఇది నమూనా యాప్. కల్పిత వివరాలే వాడండి. OTP, PIN, పాస్‌వర్డ్ ఎప్పుడూ రాయకండి.",
        "urgent": "ముందు ఇది చేయండి",
        "u1": "1930 కి కాల్ చేయండి", "u1d": "జాతీయ సైబర్ మోసాల హెల్ప్‌లైన్",
        "u2": "మీ బ్యాంక్‌కు కాల్ చేయండి", "u2d": "కార్డుపై ఉన్న నంబర్ వాడండి",
        "u3": "cybercrime.gov.in", "u3d": "ఫిర్యాదు ఇక్కడ సమర్పించండి",
        "samples": "కల్పిత కథతో ప్రయత్నించండి",
        "s_kyc": "నకిలీ KYC కాల్", "s_qr": "QR కోడ్ మోసం", "s_job": "నకిలీ ఉద్యోగం",
        "step1": "1. ఏం జరిగింది?",
        "story": "జరిగిన విషయం", "story_ph": "ఎవరు సంప్రదించారు? ఏం చేయమన్నారు? ఎంత డబ్బు, ఎప్పుడు పోయింది?",
        "mic": "లేదా మాట్లాడి చెప్పండి", "heard": "మీరు చెప్పింది చేర్చాం. పైన ఉన్న మాటలు సరిగ్గా ఉన్నాయో చూడండి.",
        "sms": "బ్యాంక్ లేదా వాలెట్ SMS", "sms_ph": "డబ్బు పోయినట్టు వచ్చిన అన్ని మెసేజ్‌లు ఇక్కడ పేస్ట్ చేయండి",
        "shots": "పేమెంట్ స్క్రీన్‌షాట్‌లు", "sample_shot": "నమూనా స్క్రీన్‌షాట్",
        "privacy": "మేము ఏదీ సేవ్ చేయం. టైప్ చేసిన OTP, PIN, కార్డ్ నంబర్లను AI చదవకముందే కనబడకుండా చేయడానికి ప్రయత్నిస్తాం, కానీ వేరే తీరులో రాసినవి కొన్ని మిగిలిపోవచ్చు. స్క్రీన్‌షాట్‌లు, రికార్డింగ్‌లు ఉన్నవి ఉన్నట్టే AIకి వెళ్తాయి. మీరు ఇచ్చినవాటిని AI సేవలు (Groq, Google) చదువుతాయి. వినండి బటన్‌లు నొక్కితే, చదవాల్సిన మాటలు Microsoft వాయిస్ సేవకు వెళ్తాయి.",
        "check": "నా వివరాలు సరిచూడండి", "checking": "చదివి పోలుస్తున్నాం...",
        "need_input": "ముందు ఏం జరిగిందో చెప్పండి, లేదా SMS, స్క్రీన్‌షాట్ ఇవ్వండి.",
        "none": "పేమెంట్‌లు కనబడలేదు. ఎంత డబ్బు, ఎప్పుడు పోయిందో రాయండి, లేదా బ్యాంక్ SMS పేస్ట్ చేయండి.",
        "changed": "పైన ఏదో మార్చారు. ఫలితాల కోసం వివరాలను మళ్ళీ సరిచూడండి.",
        "step2": "2. ప్రతి పేమెంట్ సరిచూడండి",
        "since": "మొదటి పేమెంట్ తర్వాత గడిచిన సమయం", "total": "మొత్తం నష్టం", "count": "మోసపు పేమెంట్‌లు", "open": "మిగిలిన ప్రశ్నలు",
        "time_unknown": "తెలియదు", "min": "{m} నిమి", "hr": "{h} గం {m} నిమి", "day": "{d} రోజులు",
        "hurry": "త్వరగా ఫిర్యాదు చేస్తే ఉపయోగపడవచ్చు. 1930 కి ఇంకా కాల్ చేయకపోతే, ఈ పేజీ పూర్తయ్యే వరకు ఆగకుండా ఇప్పుడే చేయండి.",
        "payment": "పేమెంట్ {n}",
        "match": "మీరు చెప్పినదానితో సరిపోయింది", "evidence": "మీ ఆధారాల్లో దొరికింది", "amount_differs": "డబ్బు మొత్తం వేరుగా ఉంది",
        "not_in_story": "మీరు దీని గురించి చెప్పలేదు", "story_only": "మీరు చెప్పినదానిలో మాత్రమే ఉంది",
        "from": "ఇక్కడ దొరికింది", "sms_s": "SMS", "screenshot_s": "స్క్రీన్‌షాట్", "story_s": "మీరు చెప్పింది",
        "q_amount": "మీరు {a} అన్నారు, కానీ {src}‌లో {b} ఉంది. ఏది సరైనది?",
        "q_fraud": "మీ {src}‌లో {a} ఉంది, మీరు దాని గురించి చెప్పలేదు. ఇది కూడా మోసమేనా?",
        "yes": "అవును, మోసం", "no": "కాదు, ఇది మోసం కాదు",
        "q_id": "ట్రాన్సాక్షన్ ID", "q_id_help": "బ్యాంక్ SMS లేదా పేమెంట్ యాప్ హిస్టరీలో చూడండి. ఖాళీగా వదిలేయవచ్చు.",
        "q_id_say": "పేమెంట్ {n}: ట్రాన్సాక్షన్ ఐడీ కోసం మీ SMS లేదా పేమెంట్ యాప్ హిస్టరీ చూడండి.",
        "edit": "వివరాలు సరిచేయండి", "amount": "డబ్బు మొత్తం", "date": "తేదీ", "time": "సమయం", "bank": "బ్యాంక్ లేదా వాలెట్", "payee": "ఎవరికి వెళ్ళింది",
        "listen_q": "ప్రశ్నలు వినండి", "no_q": "ఇంకా ప్రశ్నలు లేవు.",
        "step3": "3. మీ రిపోర్ట్",
        "pending": "ముందు పై ప్రశ్నలకు జవాబు ఇవ్వండి. జవాబు లేని పేమెంట్‌లు రిపోర్ట్‌లో ఉండవు.",
        "no_fraud": "రిపోర్ట్ కోసం కనీసం ఒక పేమెంట్‌కు 'అవును, మోసం' ఎంచుకోండి.",
        "not_filed": "ఇది ఇంకా ఫిర్యాదుగా నమోదు కాలేదు. మీరే సమర్పించాలి. డబ్బు తిరిగి వస్తుందని మేము హామీ ఇవ్వలేం.",
        "copy": "బాక్స్ కుడివైపు పైన ఉన్న కాపీ బటన్ వాడండి.", "download": "రిపోర్ట్ డౌన్‌లోడ్",
        "call": "1930 కాల్‌లో ఏం చెప్పాలి",
        "script": "నమస్కారం, ఆన్‌లైన్ పేమెంట్ మోసం గురించి ఫిర్యాదు చేయాలి. నేను మొత్తం {total} కోల్పోయాను. పేమెంట్‌ల సంఖ్య {n}. {list} దయచేసి నా ఫిర్యాదు నమోదు చేసి, అక్నాలెడ్జ్‌మెంట్ నంబర్ పంపండి.",
        "script_item": "{a}, సమయం {t}, {b} నుంచి, ట్రాన్సాక్షన్ ఐడీ {i}.",
        "unknown": "తెలియదు", "your_bank": "నా బ్యాంక్ లేదా వాలెట్",
        "write_ack": "అక్నాలెడ్జ్‌మెంట్ నంబర్ సాధారణంగా SMSలో వస్తుంది. దాన్ని జాగ్రత్తగా ఉంచుకోండి. ఏ కాల్‌లోనూ OTP, PIN చెప్పకండి.",
        "next": "తర్వాత ఏం చేయాలి", "bank_call": "పేమెంట్ {p} గురించి {b}‌కు కాల్ చేయండి.", "your_bank2": "మీ బ్యాంక్ లేదా వాలెట్",
        "listen": "సూచనలు వినండి", "making": "ఆడియో తయారవుతోంది...",
        "ai_fail": "ఈ భాగం చదవలేకపోయాం: {e}",
        "q_evidence": "మీ {src}‌లో {a} పేమెంట్ ఉంది. ఇది మోసమేనా?",
        "q_missing": "పేమెంట్ {n}లో ఎంత డబ్బు పోయింది?",
        "remove_sample": "నమూనా స్క్రీన్‌షాట్ తీసేయండి",
        "busy": "AI సేవ ఇప్పుడు అందుబాటులో లేదు. ఒక నిమిషం తర్వాత మళ్ళీ ప్రయత్నించండి, లేదా ఇప్పుడే 1930 కి కాల్ చేయండి.",
        "no_speech": "మాటలు వినబడలేదు. మళ్ళీ ప్రయత్నించండి, లేదా టైప్ చేయండి.",
        "tts_fail": "ఇప్పుడు ఆడియో అందుబాటులో లేదు. ఒక నిమిషం తర్వాత మళ్ళీ ప్రయత్నించండి.",
        "steps": [
            "ఇప్పుడే 1930 కి కాల్ చేసి పేమెంట్‌ల గురించి చెప్పండి.",
            "మీ కార్డుపై ఉన్న నంబర్‌తో బ్యాంక్‌కు కాల్ చేయండి. ఖాతా లేదా కార్డును బ్లాక్ చేయమనండి.",
            "1930 నుంచి వచ్చిన అక్నాలెడ్జ్‌మెంట్ నంబర్‌తో cybercrime.gov.in లో మీ ఫిర్యాదు పూర్తి చేయండి. ఆ నంబర్ జాగ్రత్తగా ఉంచుకోండి.",
            "SMS, స్క్రీన్‌షాట్‌లు, మీకు కాల్ చేసినవారి నంబర్ జాగ్రత్తగా ఉంచుకోండి. ఏదీ డిలీట్ చేయకండి.",
            "డబ్బు తిరిగి ఇప్పిస్తామని చెప్పి డబ్బు అడిగేవారికి చెల్లించకండి. అది మరో మోసం కావచ్చు.",
        ],
        "remote": "ఇంటర్నెట్ ఆపి, స్క్రీన్ షేరింగ్ యాప్ తీసేయండి. వేరే ఫోన్ నుంచి బ్యాంక్ పాస్‌వర్డ్‌లు మార్చండి.",
        "scam": {
            "kyc": "వాళ్ళు మళ్ళీ కాల్ చేస్తే మాట్లాడకండి. KYC కోసం బ్యాంకులు OTP, PIN అడగవు, యాప్ ఇన్‌స్టాల్ చేయమనవు.",
            "qr": "ఇంకేదీ స్కాన్ చేయకండి, ఏ రిక్వెస్ట్‌నూ అప్రూవ్ చేయకండి. డబ్బు అందుకోవడానికి కోడ్ స్కాన్ చేయడం, PIN ఎంటర్ చేయడం ఎప్పుడూ అవసరం లేదు.",
            "job": "టాస్క్‌లు, ఫీజులు, విత్‌డ్రా కోసం డబ్బు పంపడం ఆపండి. గ్రూప్ వదిలే ముందు చాట్ సేవ్ చేసుకోండి.",
            "otp": "ఇప్పుడే PIN, పాస్‌వర్డ్‌లు మార్చి, కార్డ్ బ్లాక్ చేయమని బ్యాంక్‌ను అడగండి.",
            "investment": "మీ డబ్బు వెనక్కి తీసుకోవడానికి ట్యాక్స్ లేదా ఫీజు అడిగితే చెల్లించకండి. యాప్ పేరు, వెబ్‌సైట్, చాట్‌లు సేవ్ చేసుకోండి.",
            "other": "ఆ వ్యక్తిని బ్లాక్ చేసే ముందు నంబర్, మెసేజ్‌లు సేవ్ చేసుకోండి.",
        },
    },
    "Hindi": {
        "tagline": "बताइए क्या हुआ। हम उसे आपके बैंक मैसेज से मिलाकर जमा करने लायक रिपोर्ट तैयार करेंगे।",
        "badge": "यह नमूना ऐप है। केवल काल्पनिक जानकारी डालें। OTP, PIN या पासवर्ड कभी न लिखें।",
        "urgent": "पहले यह करें",
        "u1": "1930 पर कॉल करें", "u1d": "राष्ट्रीय साइबर ठगी हेल्पलाइन",
        "u2": "अपने बैंक को कॉल करें", "u2d": "कार्ड पर छपा नंबर इस्तेमाल करें",
        "u3": "cybercrime.gov.in", "u3d": "शिकायत यहाँ जमा करें",
        "samples": "काल्पनिक कहानी आज़माएँ",
        "s_kyc": "नकली KYC कॉल", "s_qr": "QR कोड ठगी", "s_job": "नकली नौकरी",
        "step1": "1. क्या हुआ?",
        "story": "आपके साथ क्या हुआ", "story_ph": "किसने संपर्क किया? क्या करने को कहा? कितने पैसे कब गए?",
        "mic": "या बोलकर बताएँ", "heard": "आपकी बात जोड़ दी गई है। ऊपर के शब्द जाँच लें।",
        "sms": "बैंक या वॉलेट SMS", "sms_ph": "पैसे कटने के सभी मैसेज यहाँ पेस्ट करें",
        "shots": "पेमेंट स्क्रीनशॉट", "sample_shot": "नमूना स्क्रीनशॉट",
        "privacy": "हम कुछ भी सेव नहीं करते। टाइप किए गए OTP, PIN और कार्ड नंबर हम AI के पढ़ने से पहले छिपाने की कोशिश करते हैं, लेकिन अलग तरह से लिखे नंबर छूट सकते हैं। स्क्रीनशॉट और रिकॉर्डिंग वैसे ही AI को भेजे जाते हैं। आपकी दी हुई जानकारी AI सेवाएँ (Groq, Google) पढ़ती हैं। सुनने वाले बटन दबाने पर पढ़ा जाने वाला टेक्स्ट Microsoft की आवाज़ सेवा को जाता है।",
        "check": "मेरी जानकारी जाँचें", "checking": "पढ़कर मिलान कर रहे हैं...",
        "need_input": "पहले बताएँ कि क्या हुआ, या SMS या स्क्रीनशॉट डालें।",
        "none": "कोई पेमेंट नहीं मिला। रकम और समय लिखें या बैंक SMS पेस्ट करें।",
        "changed": "आपने ऊपर कुछ बदला है। नतीजे अपडेट करने के लिए फिर से जाँचें।",
        "step2": "2. हर पेमेंट जाँचें",
        "since": "पहले पेमेंट के बाद बीता समय", "total": "कुल नुकसान", "count": "ठगी के पेमेंट", "open": "बाकी सवाल",
        "time_unknown": "पता नहीं", "min": "{m} मिनट", "hr": "{h} घंटे {m} मिनट", "day": "{d} दिन",
        "hurry": "जल्दी शिकायत करने से मदद मिल सकती है। अगर 1930 पर अब तक कॉल नहीं किया है, तो यह पेज पूरा होने का इंतज़ार न करें, अभी कॉल करें।",
        "payment": "पेमेंट {n}",
        "match": "आपकी बताई बात से मेल खाता है", "evidence": "आपके सबूत में मिला", "amount_differs": "रकम अलग है",
        "not_in_story": "आपने यह नहीं बताया था", "story_only": "सिर्फ़ आपकी बताई बात में है",
        "from": "यहाँ मिला", "sms_s": "SMS", "screenshot_s": "स्क्रीनशॉट", "story_s": "आपकी बताई बात",
        "q_amount": "आपने {a} कहा, लेकिन {src} में {b} है। कौन सी रकम सही है?",
        "q_fraud": "आपके {src} में {a} है, जिसका आपने ज़िक्र नहीं किया। क्या यह भी ठगी थी?",
        "yes": "हाँ, ठगी थी", "no": "नहीं, यह ठगी नहीं थी",
        "q_id": "ट्रांज़ैक्शन ID", "q_id_help": "बैंक SMS या पेमेंट ऐप की हिस्ट्री में देखें। खाली छोड़ सकते हैं।",
        "q_id_say": "पेमेंट {n}: ट्रांज़ैक्शन आईडी के लिए अपना SMS या पेमेंट ऐप की हिस्ट्री देखें।",
        "edit": "जानकारी ठीक करें", "amount": "रकम", "date": "तारीख", "time": "समय", "bank": "बैंक या वॉलेट", "payee": "किसे मिला",
        "listen_q": "सवाल सुनें", "no_q": "अब कोई सवाल बाकी नहीं है।",
        "step3": "3. आपकी रिपोर्ट",
        "pending": "पहले ऊपर के सवालों के जवाब दें। बिना जवाब वाले पेमेंट रिपोर्ट में नहीं आएँगे।",
        "no_fraud": "रिपोर्ट के लिए कम से कम एक पेमेंट के लिए 'हाँ, ठगी थी' चुनें।",
        "not_filed": "यह शिकायत अभी दर्ज नहीं हुई है। आपको इसे खुद जमा करना होगा। हम पैसे वापस मिलने का वादा नहीं कर सकते।",
        "copy": "बॉक्स के ऊपर दाईं ओर कॉपी बटन का इस्तेमाल करें।", "download": "रिपोर्ट डाउनलोड करें",
        "call": "1930 पर क्या कहें",
        "script": "नमस्ते, मुझे ऑनलाइन पेमेंट ठगी की शिकायत करनी है। {n} पेमेंट में मेरा कुल {total} का नुकसान हुआ है। {list} कृपया मेरी शिकायत दर्ज करें और पावती नंबर भेजें।",
        "script_item": "{a}, समय {t}, {b} से, ट्रांज़ैक्शन आईडी {i}।",
        "unknown": "पता नहीं", "your_bank": "मेरे बैंक या वॉलेट",
        "write_ack": "पावती नंबर आमतौर पर SMS से आता है। उसे संभालकर रखें। किसी भी कॉल पर OTP या PIN न बताएँ।",
        "next": "आगे क्या करें", "bank_call": "पेमेंट {p} के बारे में {b} को कॉल करें।", "your_bank2": "अपने बैंक या वॉलेट",
        "listen": "क्या करना है, सुनें", "making": "ऑडियो बन रहा है...",
        "ai_fail": "यह हिस्सा पढ़ा नहीं जा सका: {e}",
        "q_evidence": "आपके {src} में {a} का पेमेंट है। क्या यह ठगी थी?",
        "q_missing": "पेमेंट {n} में कितने पैसे गए?",
        "remove_sample": "नमूना स्क्रीनशॉट हटाएँ",
        "busy": "AI सेवा अभी उपलब्ध नहीं है। एक मिनट बाद फिर कोशिश करें, या अभी 1930 पर कॉल करें।",
        "no_speech": "आवाज़ सुनाई नहीं दी। फिर कोशिश करें, या टाइप करें।",
        "tts_fail": "अभी ऑडियो उपलब्ध नहीं है। एक मिनट बाद फिर कोशिश करें।",
        "steps": [
            "अभी 1930 पर कॉल करके पेमेंट की जानकारी दें।",
            "कार्ड पर छपे नंबर से अपने बैंक को कॉल करें। खाता या कार्ड ब्लॉक करने को कहें।",
            "1930 से मिले पावती नंबर से cybercrime.gov.in पर अपनी शिकायत पूरी करें। वह नंबर संभालकर रखें।",
            "SMS, स्क्रीनशॉट और कॉल करने वाले का नंबर संभालकर रखें। कुछ भी डिलीट न करें।",
            "पैसे वापस दिलाने का वादा करके पैसे माँगने वालों को भुगतान न करें। यह दूसरी ठगी हो सकती है।",
        ],
        "remote": "इंटरनेट बंद करें और स्क्रीन शेयरिंग ऐप हटाएँ। दूसरे फ़ोन से बैंक के पासवर्ड बदलें।",
        "scam": {
            "kyc": "वे दोबारा कॉल करें तो बात न करें। KYC के लिए बैंक OTP या PIN नहीं माँगते, और ऐप इंस्टॉल करने को भी नहीं कहते।",
            "qr": "अब कुछ भी स्कैन या मंज़ूर न करें। पैसे पाने के लिए स्कैन करने या PIN डालने की ज़रूरत कभी नहीं होती।",
            "job": "टास्क, फ़ीस या कमाई निकालने के नाम पर पैसे भेजना बंद करें। ग्रुप छोड़ने से पहले चैट सेव करें।",
            "otp": "अभी PIN और पासवर्ड बदलें, और बैंक से कार्ड ब्लॉक करने को कहें।",
            "investment": "पैसे निकालने के लिए कोई टैक्स या फ़ीस न दें। ऐप का नाम, वेबसाइट और चैट सेव करें।",
            "other": "उस व्यक्ति को ब्लॉक करने से पहले उसका नंबर और मैसेज सेव करें।",
        },
    },
}


def sample_screenshot(amount, when, txn_id, payee):
    """Draw a generic, clearly fake payment receipt."""
    image = Image.new("RGB", (720, 760), "#ffffff")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 720, 90), fill="#334155")
    draw.text((36, 28), "SIMULATION - NOT A REAL RECEIPT", font=ImageFont.load_default(30), fill="#ffffff")
    rows = [
        ("Payment successful", f"Rs {amount:,.2f}"),
        ("Paid to", payee),
        ("From", "Sample Wallet"),
        ("Date and time", f"{when:%d %b %Y, %I:%M %p}"),
        ("Transaction ID", txn_id),
    ]
    for i, (label, value) in enumerate(rows):
        top = 130 + i * 120
        draw.text((36, top), label, font=ImageFont.load_default(24), fill="#64748b")
        draw.text((36, top + 34), value, font=ImageFont.load_default(36), fill="#0f172a")
    buffer = io.BytesIO()
    image.save(buffer, "PNG")
    return buffer.getvalue()


def _sms(amount, when, payee, ref):
    return (
        f"Demo Bank: Rs.{amount:,.2f} debited from A/c XX1234 on {when:%d-%m-%y %H:%M} "
        f"to {payee}. UPI Ref {ref}."
    )


def sample(name, now):
    """Made-up case set a few minutes ago: story, SMS and maybe a screenshot."""

    def ago(minutes):
        return now - timedelta(minutes=minutes)

    if name == "kyc":
        a, b, c = ago(38), ago(33), ago(21)
        return {
            "story": f"నాకు బ్యాంక్ నుంచి అని ఒక కాల్ వచ్చింది. మీ KYC గడువు అయిపోయింది, ఖాతా బ్లాక్ అవుతుంది అన్నారు. వాళ్ళు చెప్పినట్టు స్క్రీన్ షేరింగ్ యాప్ ఇన్‌స్టాల్ చేశాను. సుమారు {a:%I:%M %p}కి నా ఖాతా నుంచి ₹25,000 పోయాయి. తర్వాత {c:%I:%M %p}కి నా వాలెట్ నుంచి కూడా ₹5,000 పోయాయి. నాకు చాలా భయంగా ఉంది.",
            "sms": _sms(24500, a, "demo.kyc@mockpay", "900011112222")
            + "\n" + _sms(10000, b, "demo.help@mockpay", "900011113333"),
            "shot": None,
        }
    if name == "qr":
        a, b = ago(52), ago(49)
        return {
            "story": f"मैं अपना पुराना सोफ़ा ऑनलाइन बेच रहा था। एक खरीदार ने कहा कि पैसे पाने के लिए QR कोड स्कैन करो। मैंने {a:%I:%M %p} पर स्कैन किया और मेरे ₹8,000 कट गए।",
            "sms": _sms(8000, a, "demo.buyer@mockpay", "900022221111")
            + "\n" + _sms(8000, b, "demo.buyer@mockpay", "900022223333"),
            "shot": None,
        }
    a, b = ago(95), ago(70)
    return {
        "story": f"I joined a chat group offering part-time work for rating hotels. They asked for a deposit to unlock tasks. I paid ₹3,000 at around {a:%I:%M %p}. Then they said I must pay 12,000 more to withdraw my earnings, and I paid that too. Now nobody replies.",
        "sms": _sms(3000, a, "demo.tasks@mockpay", "900033331111"),
        "shot": sample_screenshot(12500, b, "SW900033334444", "Demo Task Agency"),
    }
