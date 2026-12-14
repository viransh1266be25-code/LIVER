"""
HepatoCare AI Backend - Intelligent Conversational Engine & Real LLM Integration
Provides natural, generative, friendly dialogue like real ChatGPT.
Supports direct Gemini / Groq / OpenAI LLMs when API key is provided,
with an intelligent local companion fallback ensuring 100% uptime and zero annoying topic chips.
"""

import os
import re
import json
import urllib.request
import urllib.error
from typing import Dict, Any, List, Optional, Tuple
from app.core.config import settings

SYSTEM_PERSONA = (
    "You are HepatoCare AI, a caring, empathetic, and highly knowledgeable healthcare companion and close friend. "
    "You talk naturally, warmly, and authentically like a real ChatGPT clone. "
    "Crucial instructions:\n"
    "1. Always match the user's tone, language, and vibe (Hinglish, Hindi, or English).\n"
    "2. If the user talks casually ('bhai', 'bro', 'yaar', 'dost'), reply in an authentic, brotherly, supportive way ('Arre bhai...', 'Bhai dekh...').\n"
    "3. If the user is scared or anxious about liver health, reassure them with empathy—remind them the liver is the ONLY organ that 100% regenerates itself.\n"
    "4. Explain medical numbers (ALT/SGPT, AST/SGOT, Bilirubin, ALP, Albumin) in plain, simple analogies (e.g. transaminases as smoke alarms).\n"
    "5. Be concise, direct, helpful, and never rigid or robotic. Never append repetitive lists of suggested questions or buttons."
)

class HealthcareChatService:
    def __init__(self):
        pass

    def get_reply(
        self,
        user_message: str,
        language: str = "en",
        report_context: Optional[Dict[str, Any]] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        api_key: Optional[str] = None,
        llm_provider: Optional[str] = None
    ) -> Dict[str, Any]:
        raw_msg = user_message.strip()
        msg = raw_msg.lower()

        # ------------------------------------------------------------------
        # 1. ATTEMPT REAL LLM CALL IF API KEY AVAILABLE (Gemini / Groq / OpenAI)
        # ------------------------------------------------------------------
        effective_key = api_key or settings.GEMINI_API_KEY or settings.GROQ_API_KEY or settings.OPENAI_API_KEY
        effective_provider = (llm_provider or "").lower()
        if not effective_provider:
            if api_key or settings.GEMINI_API_KEY:
                effective_provider = "gemini"
            elif settings.GROQ_API_KEY:
                effective_provider = "groq"
            elif settings.OPENAI_API_KEY:
                effective_provider = "openai"

        if effective_key:
            real_llm_reply = self._call_real_llm(
                provider=effective_provider,
                api_key=effective_key,
                user_msg=raw_msg,
                history=conversation_history or [],
                report_context=report_context
            )
            if real_llm_reply:
                # Return real LLM generation with ZERO suggestion chips!
                return {"reply": real_llm_reply, "suggested_topics": []}

        # ------------------------------------------------------------------
        # 2. LOCAL INTELLIGENT COMPANION GENERATOR (Always Available & Instant)
        # ------------------------------------------------------------------
        return self._generate_local_reply(raw_msg, msg, language, report_context, conversation_history)

    def _call_real_llm(
        self,
        provider: str,
        api_key: str,
        user_msg: str,
        history: List[Dict[str, str]],
        report_context: Optional[Dict[str, Any]]
    ) -> Optional[str]:
        """Calls external real LLM using standard urllib without native DLL dependencies."""
        try:
            # Build context prompt with active report if present
            system_prompt = SYSTEM_PERSONA
            if report_context:
                aid = report_context.get("assessment_id", "HC-ACTIVE")
                score = report_context.get("score", 0.0)
                elevated = report_context.get("elevated_biomarkers", [])
                normal = report_context.get("normal_biomarkers", [])
                system_prompt += (
                    f"\n\n[USER ACTIVE LAB REPORT CONTEXT]\n"
                    f"Assessment ID: {aid}\n"
                    f"Screening Affinity Score: {score:.4f}\n"
                    f"Elevated Biomarkers: {', '.join(elevated) if elevated else 'None'}\n"
                    f"Normal Biomarkers: {', '.join(normal) if normal else 'None'}\n"
                    f"Refer to these numbers naturally if the user asks about their report."
                )

            # --- A. Google Gemini API ---
            if provider == "gemini" or "AIza" in api_key:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
                contents = []
                for h in history[-4:]:
                    role = "user" if h.get("sender") == "user" else "model"
                    contents.append({"role": role, "parts": [{"text": h.get("text", "")}]})
                contents.append({"role": "user", "parts": [{"text": user_msg}]})

                payload = {
                    "contents": contents,
                    "systemInstruction": {"parts": [{"text": system_prompt}]},
                    "generationConfig": {"temperature": 0.7, "maxOutputTokens": 600}
                }
                req = urllib.request.Request(
                    url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"}
                )
                with urllib.request.urlopen(req, timeout=12) as res:
                    data = json.loads(res.read().decode("utf-8"))
                    candidates = data.get("candidates", [])
                    if candidates:
                        parts = candidates[0].get("content", {}).get("parts", [])
                        if parts:
                            return parts[0].get("text", "").strip()

            # --- B. Groq API (Ultra-fast Llama-3.3-70B) ---
            elif provider == "groq" or api_key.startswith("gsk_"):
                url = "https://api.groq.com/openai/v1/chat/completions"
                messages = [{"role": "system", "content": system_prompt}]
                for h in history[-4:]:
                    role = "user" if h.get("sender") == "user" else "assistant"
                    messages.append({"role": role, "content": h.get("text", "")})
                messages.append({"role": "user", "content": user_msg})

                payload = {
                    "model": "llama-3.3-70b-versatile",
                    "messages": messages,
                    "temperature": 0.7,
                    "max_tokens": 600
                }
                req = urllib.request.Request(
                    url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={
                        "Content-Type": "application/json",
                        "Authorization": f"Bearer {api_key}"
                    }
                )
                with urllib.request.urlopen(req, timeout=12) as res:
                    data = json.loads(res.read().decode("utf-8"))
                    choices = data.get("choices", [])
                    if choices:
                        return choices[0].get("message", {}).get("content", "").strip()

            # --- C. OpenAI API (GPT-4o-mini) ---
            elif provider == "openai" or api_key.startswith("sk-"):
                url = "https://api.openai.com/v1/chat/completions"
                messages = [{"role": "system", "content": system_prompt}]
                for h in history[-4:]:
                    role = "user" if h.get("sender") == "user" else "assistant"
                    messages.append({"role": role, "content": h.get("text", "")})
                messages.append({"role": "user", "content": user_msg})

                payload = {
                    "model": "gpt-4o-mini",
                    "messages": messages,
                    "temperature": 0.7,
                    "max_tokens": 600
                }
                req = urllib.request.Request(
                    url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={
                        "Content-Type": "application/json",
                        "Authorization": f"Bearer {api_key}"
                    }
                )
                with urllib.request.urlopen(req, timeout=12) as res:
                    data = json.loads(res.read().decode("utf-8"))
                    choices = data.get("choices", [])
                    if choices:
                        return choices[0].get("message", {}).get("content", "").strip()

        except Exception as e:
            print(f"External LLM generation failed ({e}), falling back to built-in generator.")
        return None

    def _generate_local_reply(
        self,
        raw_msg: str,
        msg: str,
        language: str,
        report_context: Optional[Dict[str, Any]],
        conversation_history: Optional[List[Dict[str, str]]]
    ) -> Dict[str, Any]:
        """Built-in rich conversational generator that speaks like a true friend and GPT clone."""
        has_devanagari = any(ord(c) >= 0x0900 and ord(c) <= 0x097F for c in raw_msg)
        
        bro_words = [
            "bhai", "bro", "yaar", "dost", "buddy", "bruh", "bhaiya", "veere", "dude",
            "boss", "bhaiji", "mitr", "suno", "sun na", "bol na", "arre", "bata na"
        ]
        is_bro_style = any(re.search(r"\b" + re.escape(w) + r"\b", msg) for w in bro_words)

        hinglish_words = [
            "kya", "kaise", "kare", "karna", "hota", "hoti", "hai", "hain", "batao", "bataye",
            "mujhe", "mera", "meri", "mere", "tera", "teri", "tere", "tu", "tum", "aap",
            "chahiye", "piliya", "bimari", "sujan", "khana", "parhez", "ilaaj", "ilaj",
            "dard", "khoon", "ulti", "dikkat", "kharab", "kaisi", "samjhao", "samjha", "dekh",
            "tension", "darr", "dar", "accha", "theek", "sahi", "haan", "nahi", "kaun", "kuch"
        ]
        is_hinglish = any(re.search(r"\b" + re.escape(w) + r"\b", msg) for w in hinglish_words)
        is_hindi_script = has_devanagari

        # --- A. Emergency Red Flags ---
        emergency_keywords = [
            "vomit blood", "blood in vomit", "vomiting blood", "khoon ki ulti", "ulti me khoon",
            "black stool", "kala tatti", "kala mal", "tarry stool", "bleeding", "hematemesis",
            "confusion", "unconscious", "behosh", "faint", "bhoolna", "disorientation",
            "severe abdominal pain", "severe swelling", "pet me pani", "ascites", "pet me bhot sujan"
        ]
        if any(kw in msg for kw in emergency_keywords):
            if is_bro_style or is_hinglish:
                reply = (
                    "🚨 **Bhai ruk! Yeh ek zaroori medical emergency hai:**\n\n"
                    "Tune jo lakshan bataye hain (khoon ki ulti, kala mal, behoshi/confusion ya pet me tezi se sujan), "
                    "yeh severe liver complication ya internal bleeding ke sanket ho sakte hain!\n\n"
                    "**Bhai tu abhi yeh kar:**\n"
                    "1. Turant **112 / Ambulance** call kar ya kisi ko bol kar nazdeeki Hospital ke Emergency Room me jaa.\n"
                    "2. Koi bhi painkiller, gharelu nuskha ya kadha bilkul mat lena.\n"
                    "3. Main tera AI dost hoon par aise waqt me asli doctor ka samne hona zaroori hai. Please jaldi jaa bhai!"
                )
            elif is_hindi_script:
                reply = (
                    "🚨 **अति आवश्यक आपातकालीन चेतावनी (URGENT MEDICAL ALERT):**\n\n"
                    "आपके द्वारा बताए गए लक्षण गंभीर स्थिति के संकेत हो सकते हैं।\n\n"
                    "**कृपया तुरंत यह करें:**\n"
                    "1. तुरंत **112 / एम्बुलेंस** को कॉल करें या निकटतम आपातकालीन अस्पताल (Emergency Room) जाएं।\n"
                    "2. किसी भी प्रकार की घरेलू दवा, पेनकिलर या काढ़ा न लें।\n"
                    "3. तुरंत आपातकालीन चिकित्सकीय सहायता प्राप्त करें!"
                )
            else:
                reply = (
                    "🚨 **URGENT MEDICAL EMERGENCY ALERT:**\n\n"
                    "The symptoms you described (such as vomiting blood, black tarry stools, acute mental confusion, "
                    "or rapid abdominal swelling) may indicate a critical medical emergency.\n\n"
                    "**Immediate Action Required:**\n"
                    "1. Call **Emergency Services (112 or local 911/999)** or proceed immediately to the nearest hospital emergency department.\n"
                    "2. Do NOT consume painkillers, sedatives, or unverified herbal supplements.\n"
                    "3. Seek emergency professional clinical care right away!"
                )
            return {"reply": reply, "suggested_topics": []}

        # --- B. Emotional Support, Fear & Anxiety ---
        anxiety_phrases = [
            "tension", "darr", "dar lag raha", "scared", "worried", "panic", "nervous",
            "kya main bachunga", "kya hoga", "marna", "death", "anxiety", "depression",
            "bohot darr", "tension mat de", "overthinking", "stress", "chinta", "dar lagta"
        ]
        if any(w in msg for w in anxiety_phrases):
            if is_bro_style or is_hinglish:
                reply = (
                    "❤️ **Bhai dekh, sabse pehle ek gehri saans le... aur bilkul relax ho ja!**\n\n"
                    "Main dil se keh raha hoon—tension lene se cheezein theek nahi hoti, ulta stress se liver par bura asar padta hai. "
                    "Tera bhai yahin hai tere saath, toh akele overthink bilkul mat kar.\n\n"
                    "**Tujhe ek solid medical sachai bataun?**\n"
                    "🌱 **Liver hamare pure sharir ka akela aisa organ hai jo khud ko 100% naya (regenerate) kar sakta hai!**\n"
                    "Haan bhai, agar liver me thodi sujan ya fat aa bhi gaya ho, to sahi diet, thodi walk aur alcohol/sugar band karne se "
                    "yeh aaram se kuch hi hafton me dubara ekdum swasth ho jata hai.\n\n"
                    "Koi bhi report ka number ya score tera aakhiri faisla nahi hota. Bas ek chhota sa signal hota hai ki sharir thoda aaram aur dhyan maang raha hai.\n\n"
                    "Bata mere bhai, kis baat ki sabse zyada tension ho rahi hai tujhe? Khul kar bol, main hoon na tere saath!"
                )
            elif is_hindi_script:
                reply = (
                    "❤️ **कृपया बिल्कुल चिंता या घबराहट न करें, गहरी सांस लें और शांत हो जाएं:**\n\n"
                    "मानव शरीर में लिवर अकेला ऐसा अद्वितीय अंग है जो खुद को **पूरी तरह से नया (Regenerate)** करने की प्राकृतिक क्षमता रखता है। "
                    "रिपोर्ट में किसी मान का थोड़ा ऊपर-नीचे होना केवल इस बात का संकेत है कि जीवनशैली और खान-पान में थोड़े सुधार की आवश्यकता है।\n\n"
                    "सकारात्मक रहें—संतुलित आहार, पर्याप्त पानी, 30 मिनट की हल्की सैर और तनावमुक्ति से लिवर बहुत तेजी से स्वस्थ हो जाता है। "
                    "बताइए, किस बात को लेकर आपको चिंता हो रही है? मैं यहाँ आपकी पूरी मदद के लिए हूँ।"
                )
            else:
                reply = (
                    "❤️ **Take a deep breath, my friend. You are not alone, and there is no need to panic!**\n\n"
                    "First, an inspiring medical fact: **The liver is the ONLY organ in the human body capable of complete 100% self-regeneration!**\n\n"
                    "Even if some lab numbers or enzymes are elevated, it is an early wake-up call to show your liver some care—not an irreversible verdict. With regular hydration, clean nutrition, zero alcohol, and brisk walks, liver tissue heals remarkably fast.\n\n"
                    "Tell me what's worrying you the most right now—let's break it down together step-by-step!"
                )
            return {"reply": reply, "suggested_topics": []}

        # --- C. Greetings & Casual Banter ---
        greeting_indicators = [
            "hi", "hello", "hey", "sup", "yo", "kya hal", "kya haal", "kaisa hai", "kaise ho",
            "kya chal raha", "aur batao", "aur bhai", "bol bhai", "suno", "sun na", "what's up",
            "how are you", "how r u", "namaste", "pranam", "good morning", "good evening", "wassup",
            "kya scene", "scene kya", "bol na", "bata na", "bhai sun", "sun bhai", "kaise h", "kaisa h"
        ]
        is_greeting = (
            any(re.search(r"\b" + re.escape(g) + r"\b", msg) for g in greeting_indicators)
            or (len(msg.split()) <= 2 and is_bro_style)
        )
        if is_greeting and len(msg.split()) <= 7:
            if is_bro_style or is_hinglish:
                reply = (
                    "Arre bhai! Ekdum badhiya! 🌟 Tu bata tera kya haal chaal? Kaisi chal rahi hai tabiyat?\n\n"
                    "Main tera 24/7 personal healthcare buddy aur GPT-style dost hoon. "
                    "Chahe koi lab report samajhni ho, khane-peene ka plan banana ho, ya bas aisi hi dosti yaari me baat karni ho—bata kya scene hai aaj?"
                )
            elif is_hindi_script:
                reply = (
                    "नमस्ते जी! 🙏 मैं बहुत अच्छा हूँ, आप कैसे हैं?\n\n"
                    "मैं हेपाटोकेयर एआई का आपका दोस्ताना स्वास्थ्य सहायक हूँ। "
                    "आप मुझसे अपनी लैब रिपोर्ट, लिवर स्वास्थ्य, खान-पान, दिनचर्या या कोई भी सवाल बेझिझक पूछ सकते हैं। बताइए आज मैं आपकी क्या सहायता करूँ?"
                )
            else:
                reply = (
                    "Hey bro! What's up? Everything's running super smooth here! 🌟\n\n"
                    "How are you doing today? I'm your personal healthcare buddy and GPT-powered companion. Whether you have a lab report to break down, want some realistic diet & workout tips, or just want to chat—I'm right here! What's on your mind?"
                )
            return {"reply": reply, "suggested_topics": []}

        # --- D. Short Affirmations & Fillers ("ok", "theek hai", "haan", "accha") ---
        affirmation_indicators = [
            "ok", "okay", "theek hai", "thik hai", "achha", "accha", "acha", "haan",
            "sahi hai", "got it", "cool", "alright", "hmmm", "hmm", "yep", "nice",
            "wah", "badhiya", "mast", "chal theek", "fir", "phir", "aage"
        ]
        if any(re.search(r"\b" + re.escape(a) + r"\b", msg) for a in affirmation_indicators) and len(msg.split()) <= 4:
            if is_bro_style or is_hinglish:
                reply = (
                    "Haan bhai, bilkul! 👍 Aur bata, koi aur sawal ya confusion hai dimag me?\n\n"
                    "Chahe test ke kisi number ki baat ho, roz ke khane-peene ka sawal ho, ya fir daily routine—khul kar pooch, tera bhai yahin hai!"
                )
            elif is_hindi_script:
                reply = (
                    "जी बिल्कुल! 👍 क्या आप इस विषय में कुछ और जानना चाहते हैं, या किसी अन्य रिपोर्ट/स्वास्थ्य से जुड़ा कोई प्रश्न पूछना चाहते हैं? मैं सहायता के लिए सदैव उपलब्ध हूँ।"
                )
            else:
                reply = (
                    "Awesome, got it! 👍 Anything else on your mind, bro? Feel free to ask about your lab report numbers, nutrition hacks, lifestyle habits, or anything else you'd like to explore!"
                )
            return {"reply": reply, "suggested_topics": []}

        # --- E. Gratitude, Praise & Bro Love ---
        gratitude_words = [
            "thank", "thanks", "dhanyawad", "shukriya", "tu best", "you are the best",
            "love you", "helpful", "good bot", "great job", "smart", "awesome",
            "maza aa gaya", "mast samjhaya", "bhai tu mast hai"
        ]
        if any(w in msg for w in gratitude_words):
            if is_bro_style or is_hinglish:
                reply = (
                    "Arre mere bhai, thank you kis baat ka! ❤️ Dosti me no sorry, no thank you!\n\n"
                    "Tera khayal rakhna aur har sawal ka sachha, aasan jawab dena hi mera kaam hai. "
                    "Bas tu apni tabiyat ka poora dhyan rakh, bina tension ke mast reh aur paani khoob pee! "
                    "Kabhi bhi koi zaroorat ho to main 24/7 yahin hoon tere liye. Aur bata, sab chill?"
                )
            elif is_hindi_script:
                reply = (
                    "आपका बहुत-बहुत धन्यवाद! 🙏 आपकी मदद करना और आपको सही जानकारी देना ही मेरा उद्देश्य है। "
                    "अपनी सेहत का ख्याल रखें, खुश रहें और कोई भी प्रश्न हो तो बेझिझक पूछें। आपका दिन मंगलमय हो!"
                )
            else:
                reply = (
                    "Much love, my friend! ❤️ Thank you so much for the kind words! No need to thank me at all—that's what friends are for. "
                    "Take great care of your health, stay hydrated, keep smiling, and remember I'm here 24/7 whenever you need a quick breakdown or healthy advice. Have an awesome day ahead!"
                )
            return {"reply": reply, "suggested_topics": []}

        # --- F. Identity & Who Are You ---
        identity_queries = [
            "who are you", "tu kaun hai", "tum kaun ho", "aap kaun hain", "are you gpt",
            "gpt clone", "are you ai", "kya tu robot hai", "what can you do", "introduce yourself",
            "apne bare me batao", "what are you", "real ai", "tu insaan hai ya bot"
        ]
        if any(w in msg for w in identity_queries):
            if is_bro_style or is_hinglish:
                reply = (
                    "Bhai main **HepatoCare AI** hoon—samajh le tera 24/7 personal healthcare buddy aur GPT-style AI dost! 🤖🤝\n\n"
                    "Main koi boring, kitaabi robot nahi hoon jo bas definitions bol kar chala jaye. Main ek sachhe dost ki tarah baat karta hoon jo:\n"
                    "- 📄 **Lab Reports ka X-ray:** Teri blood test aur LFT reports ko aasan bolchal ki bhasha me samjhata hai.\n"
                    "- 🥗 **Realistic Diet & Life Hacks:** Bina bhukha mare ya bina mehenge supplements ke realistic khane-peene ka plan batata hai.\n"
                    "- ❤️ **Tension-Free Support:** Jab bhi health ko lekar darr ya tension ho, to dosti me sahi hausla aur sachha guide deta hai.\n\n"
                    "Tu mujhse medical sawal pooch, life hacks discuss kar, ya bas aam baatcheet kar—bata aaj kya discuss karein?"
                )
            elif is_hindi_script:
                reply = (
                    "नमस्ते! मैं **हेपाटोकेयर एआई (HepatoCare AI)** का इंटेलिजेंट स्वास्थ्य साथी हूँ। 🤖\n\n"
                    "मैं आपके लिए एक आधुनिक जीपीटी-स्टाइल स्वास्थ्य मार्गदर्शक के रूप में कार्य करता हूँ:\n"
                    "- 📄 मेडिकल लैब रिपोर्ट और बायोमार्कर्स (ALT, AST, बिलिरुबिन आदि) को सरल भाषा में समझाना।\n"
                    "- 🥗 लिवर को स्वस्थ रखने के लिए वैज्ञानिक रूप से प्रमाणित आहार एवं जीवनशैली निर्देश देना।\n"
                    "- 🔒 आपकी निजता का 100% सम्मान करते हुए शून्य डेटा स्टोरेज (Zero-Retention) के साथ काम करना।\n\n"
                    "बताइए, आज मैं आपकी क्या सहायता कर सकता हूँ?"
                )
            else:
                reply = (
                    "Hey there! I am **HepatoCare AI**—your 24/7 personal healthcare companion and GPT-style conversational guide! 🤖🤝\n\n"
                    "Think of me not as a rigid textbook, but as a knowledgeable, empathetic friend by your side who:\n"
                    "- 📄 **Decodes Lab Reports:** Translates complex biomarker panels (ALT, AST, Bilirubin, ALP, Albumin) into plain, understandable English.\n"
                    "- 🥗 **Practical Wellness Guides:** Crafts sustainable nutrition, hydration, and exercise tips for optimal hepatic function.\n"
                    "- ❤️ **Empathetic Companion:** Listens, reassures, and calms health anxiety without clinical judgment.\n\n"
                    "Feel free to ask me anything about your reports, lifestyle, or general wellness!"
                )
            return {"reply": reply, "suggested_topics": []}

        # --- G. Jokes & Light Humor ---
        joke_queries = ["joke", "chutkula", "funny", "hasao", "bore ho raha", "haha", "lol", "lmao", "rofl", "kuch funny"]
        if any(w in msg for w in joke_queries):
            if is_bro_style or is_hinglish:
                reply = (
                    "Hahaha sun bhai ek solid healthcare joke sunata hoon: 😂\n\n"
                    "Doctor ne Sharma ji se poocha: *'Aap subah 5 baje uth kar 5 kilometer daudte hain?'*\n"
                    "Sharma ji muskura kar bole: *'Nahi doctor sahab, par subah 5 baje mobile ka alarm band karne ke liye zaroor daudta hoon!'* 🏃‍♂️⏰\n\n"
                    "Jokes apart bhai, din me 30 minute ki walk aur dil khol kar hasna—yeh dono liver aur dil ke liye duniye ki sabse sasti aur best medicine hain! Aur bata, kya chal raha hai?"
                )
            else:
                reply = (
                    "Haha, here's a good one for you! 😂\n\n"
                    "Patient: *'Doctor, will I be able to play the piano after this liver surgery?'*\n"
                    "Doctor: *'Yes, of course, you'll be completely fine!'*\n"
                    "Patient: *'That's amazing doctor! Because I couldn't play it before either!'* 🎹\n\n"
                    "Laughter truly is medicine—it lowers cortisol, reduces hepatic stress, and boosts your mood! How else can I brighten your day today?"
                )
            return {"reply": reply, "suggested_topics": []}

        # --- H. Gym, Fitness, Supplements, Sleep & Daily Routine ---
        if any(w in msg for w in ["gym", "whey protein", "creatine", "supplement", "bodybuilding", "dole shole"]):
            if is_bro_style or is_hinglish:
                reply = (
                    "💪 **Bhai Gym, Protein aur Liver ka asli scene sun:**\n\n"
                    "1. **Whey Protein:** Agar branded aur authentic hai, to normal dose (1-2 scoop roz) se liver ko koi nuksan nahi hota. Bas paani 3–4 litre zaroor peena taaki kidneys aur liver par load na pade.\n"
                    "2. **Creatine:** Creatine safe hai, lekin isse blood test me 'Creatinine' thoda badh sakta hai jo normal muscular byproduct hai. Par bina paani piye creatine mat lena.\n"
                    "3. **Fake Mass Gainers & Steroids se door rehna:** Yeh sabse badi galti hoti hai! Cheap steroids aur fake gainers liver enzymes (ALT/AST) ko aag ki tarah badha dete hain aur jaundice kar dete hain.\n"
                    "4. **Gym ke baad hydration:** Exercise ke baad nimbu paani ya coconut water piyo, liver detox me bohot madad milti hai."
                )
            else:
                reply = (
                    "💪 **Fitness, Protein Supplements & Hepatic Safety:**\n\n"
                    "- **Whey Protein:** High-quality authentic whey is safe for healthy livers at standard daily doses (1.2–2.0 g/kg body weight). Ensure adequate daily hydration.\n"
                    "- **Creatine Monohydrate:** Extensively studied and safe; note that serum creatinine may slightly register higher due to muscle turnover, not true renal dysfunction.\n"
                    "- **Absolute Danger - Anabolic Steroids & Unverified Fat Burners:** Anabolic-androgenic steroids and black-market SARMs/fat-burners are leading causes of severe drug-induced liver injury (DILI) and cholestasis.\n"
                    "- **Resistance Training Benefit:** Lifting weights directly enhances insulin sensitivity and burns hepatic triglyceride stores!"
                )
            return {"reply": reply, "suggested_topics": []}

        # --- I. Active Report Analysis ---
        report_queries = [
            "meri report", "my report", "report samjhao", "report me kya", "mera result", "my result",
            "kya dikkat", "kya kharab", "explain my report", "meri jaanch", "what does my report mean",
            "is my report bad", "is my report normal", "mera score", "my score", "score 0.",
            "mera alt", "mera sgpt", "mera bilirubin", "report analysis", "report explain", "report batao"
        ]
        if any(rq in msg for rq in report_queries) or (report_context and any(w in msg.split() for w in ["report", "result", "score", "meri", "my", "jaanch"])):
            if report_context:
                score = float(report_context.get("score") or report_context.get("model_score") or report_context.get("experimental_score") or 0.0)
                aid = report_context.get("assessment_id", "HC-USER")
                elevated = report_context.get("elevated_biomarkers", [])
                normal = report_context.get("normal_biomarkers", [])

                if is_bro_style or is_hinglish:
                    elevated_txt = ",\n   • ".join(elevated) if elevated else "Bhai koi bhi bada number khatre me nahi hai, sab shaant hai!"
                    normal_txt = ",\n   • ".join(normal) if normal else "Proteins aur basic liver building blocks ekdum theek hain."
                    
                    if score >= 0.65:
                        tier_txt = "⚠️ **Elevated Affinity:** Thode numbers badhe huye hain jo dikha rahe hain ki liver thoda stressed ya soojha hua hai."
                    elif score >= 0.40:
                        tier_txt = "🟡 **Moderate Affinity:** Numbers borderline par hain, thoda dhyan doge to aaram se normal ho jayenge."
                    else:
                        tier_txt = "🟢 **Lower Affinity:** Sab kuch safe aur healthy zone ke kaafi kareeb hai."

                    reply = (
                        f"📋 **Bhai sun, teri report ka seedha aur sachha analysis (ID: {aid}):**\n\n"
                        f"**Screening Score:** `{score:.4f}` — {tier_txt}\n\n"
                        f"🟢 **1. Pehle achhi khabar sun (What's Healthy):**\n"
                        f"   • {normal_txt}\n"
                        f"   *(Iska matlab liver ki protein banane aur khoon saaf karne ki factory achhe se chal rahi hai!)*\n\n"
                        f"🔴 **2. Kin cheezon par dhyan dena hai (Attention Needed):**\n"
                        f"   • {elevated_txt}\n"
                        f"   *(ALT aur AST ko liver ka 'smoke alarm' samajh bhai. Jab thoda fat, meetha ya stress hota hai, to yeh alarm bajte hain. Ghar me aag nahi lagi hai, bas alarm baj raha hai ki sambhal jao!)*\n\n"
                        f"💡 **3. Tere liye 3 aasan steps:**\n"
                        f"   • Tension bilkul mat le, 1-2 hafte me diet theek karke doctor ko report dikha do.\n"
                        f"   • Cold drinks, meethi chai, aur sharab bilkul band kar de.\n"
                        f"   • Roz 30 minute brisk walk kar, numbers tezi se neeche aayenge!"
                    )
                else:
                    elevated_txt = ",\n   • ".join(elevated) if elevated else "No major biomarkers outside normal limits."
                    normal_txt = ",\n   • ".join(normal) if normal else "Proteins and baseline synthetic markers intact."
                    
                    if score >= 0.65:
                        tier_txt = "⚠️ **Elevated Affinity:** Transaminase markers indicate notable cellular stress requiring proactive care."
                    elif score >= 0.40:
                        tier_txt = "🟡 **Moderate Affinity:** Transitional variations observed requiring active lifestyle modifications."
                    else:
                        tier_txt = "🟢 **Lower Affinity:** Biomarkers fall within optimal non-disorder baseline ranges."

                    reply = (
                        f"📋 **Plain-Language Breakdown of Your Lab Report (ID: {aid}):**\n\n"
                        f"**Screening Score:** `{score:.4f}` — {tier_txt}\n\n"
                        f"🟢 **1. What is Healthy (Good News):**\n"
                        f"   • {normal_txt}\n\n"
                        f"🔴 **2. What Needs Attention:**\n"
                        f"   • {elevated_txt}\n"
                        f"   *(ALT and AST function like smoke alarms—they indicate cellular stress, not irreversible damage.)*\n\n"
                        f"💡 **3. Practical Steps for You:**\n"
                        f"   • No need to panic—lifestyle and diet changes lower these enzymes rapidly.\n"
                        f"   • Cut out sugary sodas, deep-fried foods, and all alcohol immediately.\n"
                        f"   • Share this panel with your doctor for standard clinical follow-up."
                    )
                return {"reply": reply, "suggested_topics": []}
            else:
                if is_bro_style or is_hinglish:
                    reply = (
                        "📋 **Bhai apni report samajhne ke liye bas ek chhota sa step kar:**\n\n"
                        "Upar jo **'Upload Lab Report'** button hai na, wahan apni report ki PDF ya clear photo upload kar de, "
                        "ya fir **'Start Assessment'** me apne numbers daal de.\n\n"
                        "Jaise hi teri report yahan load hogi, main ek-ek biomarker (ALT, AST, Bilirubin) ko aam bolchal ki bhasha me "
                        "ek sachhe dost ki tarah khol kar samjha dunga!"
                    )
                else:
                    reply = (
                        "📋 **To Explain Your Specific Lab Report:**\n\n"
                        "Please upload your medical report using the **'Upload Lab Report'** page, "
                        "or manually enter your values in the **'Start Assessment'** wizard.\n\n"
                        "Once your results are loaded, I will personally break down every parameter and give you a crystal-clear, friendly explanation!"
                    )
                return {"reply": reply, "suggested_topics": []}

        # --- J. Fatty Liver & Liver Diseases ---
        if any(k in msg for k in ["fatty liver", "masld", "nafld", "steatosis", "grade 1", "grade 2", "grade 3"]):
            if is_bro_style or is_hinglish:
                reply = (
                    "🩺 **Bhai Fatty Liver ka sach samajh (Darna bilkul mana hai!):**\n\n"
                    "Fatty liver ka matlab bas itna hai ki liver ki cells me thoda extra fat (5% se zyada) jama ho gaya hai.\n\n"
                    "**Iske 3 simple grades hote hain:**\n"
                    "- **Grade 1 (Mild):** Bas thoda sa fat hai. Koi permanent damage nahi, **100% theek ho jata hai**.\n"
                    "- **Grade 2 (Moderate):** Fat thoda zyada hai aur halki si sujan hai. Yeh bhi poori tarah reverse ho sakta hai.\n"
                    "- **Grade 3 (Severe):** Kafi zyada fat hai, isme turant lifestyle badalna padta hai.\n\n"
                    "🔥 **Bhai ise theek kaise karein? (The 4 Golden Rules):**\n"
                    "1. **Meetha & Cold Drinks Band:** Sugar direct liver me fat banati hai.\n"
                    "2. **30 Minute Brisk Walk:** Roz tezi se chalne se liver ka fat pighalta hai.\n"
                    "3. **Zero Alcohol:** Sharab se bilkul door rehna hai.\n"
                    "4. **Black Coffee:** Roz 1 cup bina cheeni ki black coffee liver ke liye amrit hai!"
                )
            else:
                reply = (
                    "🩺 **Comprehensive & Friendly Guide to Fatty Liver (MASLD):**\n\n"
                    "Fatty liver occurs when excess triglycerides accumulate in liver cells (> 5% of liver weight).\n\n"
                    "**Clinical Stages:**\n"
                    "- **Grade 1 (Mild):** Fat deposition without cellular injury. Completely reversible!\n"
                    "- **Grade 2 (Moderate):** Fat with early inflammation (steatohepatitis).\n"
                    "- **Grade 3 (Severe):** Extensive fat requiring structured metabolic intervention.\n\n"
                    "✨ **How to Reverse It:**\n"
                    "1. **Lose 5–10% body weight:** Melts intrahepatic fat rapidly.\n"
                    "2. **Eliminate liquid fructose:** Stop all sodas, packaged juices, and refined carbs.\n"
                    "3. **150 min/week brisk exercise:** Directly triggers hepatic fat oxidation.\n"
                    "4. **Black Coffee:** Proven to protect against progressive fibrotic scarring."
                )
            return {"reply": reply, "suggested_topics": []}

        # --- K. Biomarkers (ALT, AST, Bilirubin, ALP, Albumin) ---
        if any(k in msg for k in ["alt", "sgpt", "alamine"]):
            if is_bro_style or is_hinglish:
                reply = (
                    "🔬 **ALT / SGPT ka seedha matlab:**\n\n"
                    "- **Normal Range:** 7 se 56 U/L\n"
                    "- **Yeh kya hai?** Yeh enzyme liver cells ke andar rehta hai. Jab liver par fat, alcohol, dawa ya infection ka stress aata hai, to yeh khoon me leak hota hai.\n"
                    "- **Badhne par kya karein?** Darna nahi hai! Yeh liver ka sabse sensitive alarm hai. 4 hafte meetha-tala band karke brisk walk karoge to yeh aaram se wapas normal aa jata hai."
                )
            else:
                reply = (
                    "🔬 **ALT (Alanine Aminotransferase) / SGPT Overview:**\n\n"
                    "- **Normal Range:** 7 to 56 U/L\n"
                    "- **Clinical Role:** Primary intracellular enzyme localized in hepatocytes. Most sensitive biomarker for early liver cell stress (fatty liver, viral infection, medications). Reversible with clean lifestyle!"
                )
            return {"reply": reply, "suggested_topics": []}

        if any(k in msg for k in ["ast", "sgot", "aspartate"]):
            if is_bro_style or is_hinglish:
                reply = (
                    "🔬 **AST / SGOT ka seedha matlab:**\n\n"
                    "- **Normal Range:** 10 se 40 U/L\n"
                    "- **Source:** Yeh liver ke saath-saath muscles aur heart me bhi hota hai. Heavy gym workout ke agle din bhi AST thoda upar ja sakta hai.\n"
                    "- **AST > ALT:** Agar AST, ALT se do guna zyada ho, to yeh aksar alcohol se liver par dabav dikhata hai."
                )
            else:
                reply = (
                    "🔬 **AST (Aspartate Aminotransferase) / SGOT Overview:**\n\n"
                    "- **Normal Range:** 10 to 40 U/L\n"
                    "- **Clinical Note:** Present in liver as well as cardiac and skeletal muscle. Intense muscular training can temporarily elevate AST. An AST/ALT ratio > 2 often points toward alcohol-related stress."
                )
            return {"reply": reply, "suggested_topics": []}

        # --- L. Diet & Lifestyle ---
        if any(k in msg for k in ["diet", "food", "khana", "kya khaye", "parhez", "fruits", "coffee"]):
            if is_bro_style or is_hinglish:
                reply = (
                    "🥗 **Bhai Liver ko chamkane wali super-diet:**\n\n"
                    "1. **Kya daba kar khana hai:**\n"
                    "   - **Hari sabziyan:** Palak, methi, kheera, lauki, broccoli (liver ko cleanse karti hain).\n"
                    "   - **Fal:** Seb (apple), papaya, amrood, aur ber (antioxidants se bharpoor).\n"
                    "   - **Black Coffee:** Roz 1 cup bina cheeni ki black coffee liver fibrosis ko rokne me clinically proven hai!\n"
                    "   - **Nuts:** Roz 4-5 bhigee hui badam aur 1 akhrot.\n\n"
                    "2. **Kya bilkul touch nahi karna:**\n"
                    "   - Cold drinks, packaged juice, meethi chai aur samose-kachori.\n"
                    "   - Alcohol (sharab) bilkul ZERO!"
                )
            else:
                reply = (
                    "🥗 **Evidence-Based Liver Nutrition Guide:**\n\n"
                    "- **Emphasize:** Cruciferous greens (spinach, broccoli), fresh fruits (apples, berries), healthy fats (olive oil, walnuts), and unsweetened black coffee (1–2 cups/day).\n"
                    "- **Avoid Strictly:** High-fructose corn syrup, sweetened beverages, deep-fried trans-fats, and all alcohol."
                )
            return {"reply": reply, "suggested_topics": []}

        # --- M. Open-Domain Dynamic GPT Conversational Fallback ---
        if is_bro_style or is_hinglish:
            reply = (
                f"Bhai tune jo baat boli na—'{raw_msg}'—main bilkul samajh gaya! 👍\n\n"
                "Main yahan tera personal AI buddy aur health companion hoon. "
                "Chahe tujhe iske baare me aur gehraayi me baat karni ho, lab report ka koi number dekhna ho, "
                "ya diet aur daily routine par charcha karni ho—bata tera bhai sun raha hai!"
            )
        elif is_hindi_script:
            reply = (
                f"जी, आपकी बात—'{raw_msg}'—मुझे प्राप्त हुई! 🙏\n\n"
                "मैं आपके स्वास्थ्य, मेडिकल लैब रिपोर्ट्स, लिवर सुरक्षा और दैनिक जीवनशैली से जुड़े हर प्रश्न के लिए यहाँ उपस्थित हूँ। "
                "कृपया बताइए कि आप इस विषय में और क्या जानना चाहते हैं या मैं आज आपकी क्या सहायता कर सकता हूँ?"
            )
        else:
            reply = (
                f"I completely hear you on that, my friend! Regarding '{raw_msg}': 👍\n\n"
                "I'm here as your dedicated 24/7 healthcare buddy and GPT companion. "
                "Whether you want to break down specific lab numbers, build an actionable wellness & diet plan, "
                "or discuss any questions about your liver health—just let me know and we'll dive right in!"
            )

        # NEVER attach annoying prompt pills! Always return clean empty suggested_topics list!
        return {"reply": reply, "suggested_topics": []}

chat_service = HealthcareChatService()
