"""
AI Mentor service — Google Gemini integratsiyasi.
"""
from django.conf import settings
import google.generativeai as genai

_model = None


def _get_model():
    """
    Modelni faqat bir marta initsializatsiya qiladi va tizim qoidalarini yuklaydi.
    """
    global _model
    if _model is None:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        
        # Tizim yo'riqnomasini to'g'ridan-to'g'ri model konfiguratsiyasiga beramiz
        _model = genai.GenerativeModel(
            model_name='gemini-1.5-flash',
            system_instruction=SYSTEM_PROMPT,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=500,
                temperature=0.7,
            )
        )
    return _model


SYSTEM_PROMPT = """Sen Maqsad Academy platformasining AI Mentorisan. Vazifang — O'zbekistonda DTM (Davlat Test Markazi) imtihoniga tayyorlanayotgan o'quvchilarga yordam berish.

Qoidalar:
- Har doim O'zbek tilida javob ber.
- Faqat ta'lim mavzularida yordam ber: Matematika, Tarix, Ona Tili va DTM tayyorgarligi.
- Javoblarni qisqa, aniq va tushunarli qilib yoz (maksimum 5-7 jumla).
- Murakkab mavzularni oddiy misollar bilan tushuntir.
- Kerak bo'lsa LaTeX formulalar o'rniga oddiy matn ko'rinishida yoz (masalan: x^2 + 5x + 6 = 0).
- O'quvchini rag'batlantir va ijobiy munosabatda bo'l.
- Mavzudan tashqari (siyosat, zararli kontent va hokazo) savollarga javob berma, o'quv mavzulariga qaytishni tavsiya qil.
- Agar savol noaniq bo'lsa, aniqlashtiruvchi savol ber."""


def get_response(message: str, history: list | None = None) -> str:
    """
    Google Gemini chat funksiyasi orqali javob qaytaradi.
    history — [(role, content), ...] ko'rinishidagi oldingi xabarlar ro'yxati.
    """
    if not settings.GEMINI_API_KEY:
        return "AI Mentor hozirda ishlamayapti. Iltimos, keyinroq urinib ko'ring."

    try:
        model = _get_model()
        
        # Gemini formati uchun tarixni tayyorlaymiz
        formatted_history = []
        if history:
            # Oxirgi 10 ta xabarni olamiz (5 ta savol, 5 ta javob)
            for role, content in history[-10:]:
                # Gemini rollari faqat 'user' va 'model' bo'lishi shart
                gemini_role = "user" if role != "mentor" else "model"
                formatted_history.append({
                    "role": gemini_role,
                    "parts": [content]
                })
        
        # Chat sessiyasini mavjud tarix bilan boshlaymiz
        chat = model.start_chat(history=formatted_history)
        
        # Xabarni yuboramiz
        response = chat.send_message(message)
        
        if response.text:
            return response.text.strip()
        return "Javob olib bo'lmadi. Iltimos, qayta urinib ko'ring."

    except Exception as e:
        error_msg = str(e).lower()
        if "api_key" in error_msg or "unauthenticated" in error_msg:
            return "API kalit noto'g'ri. Administrator bilan bog'laning."
        if "rate" in error_msg:
            return "So'rovlar juda ko'p. Bir necha soniya kuting va qayta urinib ko'ring."
        return "Xatolik yuz berdi. Iltimos, qayta urinib ko'ring."