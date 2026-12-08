"""Hindi / Urdu commentary voice samples (test only). Same DC v SW moments, six Edge voices."""
import asyncio
import os
import edge_tts

HI = ("और ये गया चार रन के लिए! सिकंदर रज़ा ने कवर्स के ऊपर से शानदार शॉट खेला! "
      "शारजाह वॉरियर्ज़ अब एक सौ तिरपन पर तीन, और जीत के लिए चाहिए सिर्फ़ आठ रन, बारह गेंदों में। "
      "रन रेट आठ पचास का, और आस्किंग रेट गिर कर चार पर आ गया है। "
      "दुबई कैपिटल्स के गेंदबाज़ दबाव में हैं, अरफ़ान के ओवर में पहले ही बीस रन जा चुके हैं। "
      "जेम्स विंस दूसरे छोर पर बाईस रन बना कर खड़े हैं, चालीस रन की साझेदारी हो चुकी है। "
      "क्या शारजाह ये मैच यहीं ख़त्म कर देगी? नज़रें टिकाए रखिए, मुक़ाबला बहुत रोमांचक मोड़ पर है!")
UR = ("اور یہ گیا چار رن کے لیے! سکندر رضا نے کورز کے اوپر سے شاندار شاٹ کھیلا! "
      "شارجہ واریئرز اب ایک سو تریپن پر تین، اور جیت کے لیے چاہیئں صرف آٹھ رن، بارہ گیندوں میں۔ "
      "رن ریٹ آٹھ پچاس کا، اور آسکنگ ریٹ گر کر چار پر آ گیا ہے۔ "
      "دبئی کیپیٹلز کے بولرز دباؤ میں ہیں، عرفان کے اوور میں پہلے ہی بیس رن جا چکے ہیں۔ "
      "جیمز وِنس دوسرے اینڈ پر بائیس رن بنا کر کھڑے ہیں، چالیس رن کی پارٹنرشپ ہو چکی ہے۔ "
      "کیا شارجہ یہ میچ یہیں ختم کر دے گی؟ نظریں جمائے رکھیں، مقابلہ بہت سنسنی خیز موڑ پر ہے!")
VOICES = [("hindi-madhur-male", "hi-IN-MadhurNeural", HI), ("hindi-swara-female", "hi-IN-SwaraNeural", HI),
          ("urdu-pk-asad-male", "ur-PK-AsadNeural", UR), ("urdu-pk-uzma-female", "ur-PK-UzmaNeural", UR),
          ("urdu-in-salman-male", "ur-IN-SalmanNeural", UR), ("urdu-in-gul-female", "ur-IN-GulNeural", UR)]


async def main():
    os.makedirs("previews/voices", exist_ok=True)
    for fn, v, text in VOICES:
        for rate in ("+12%",):     # a bit faster: commentary energy
            try:
                await edge_tts.Communicate(text, v, rate=rate, pitch="+2Hz").save(f"previews/voices/{fn}.mp3")
                print("OK", fn, os.path.getsize(f"previews/voices/{fn}.mp3"))
            except Exception as e:
                print("FAIL", fn, e)

asyncio.run(main())
