import asyncio
import subprocess
import edge_tts

# किरदारों की असली हिंदी आवाज़ें
VOICE_NARRATOR = "hi-IN-MadhurNeural"
VOICE_KABIR = "hi-IN-MadhurNeural"
VOICE_MAYA = "hi-IN-SwaraNeural"
VOICE_GHOST = "hi-IN-MadhurNeural"

# आपकी अपलोड की गई 14 इमेज (क्रम अनुसार)
images = [
    "1798776329347.png", "1798776333169.png", "1798776338407.png",
    "1798776341479.png", "1798776344232.png", "1798776346910.png",
    "1798776349538.png", "1798776352607.png", "1798776355544.png",
    "1798776358614.png", "1798776362604.png", "1798776364587.png",
    "1798776366969.png", "1798776369607.png"
]

# स्क्रिप्ट के 14 हिस्से (हर इमेज के लिए एक सीन)
scenes = [
    (VOICE_NARRATOR, "-5Hz", "-5%", "इंटीरियर, पुराना प्रिंटिंग प्रेस, रात एक बजकर पंद्रह मिनट। बरसात की आवाज़। दीवारों पर पीली रोशनी टिमटिमा रही है।"),
    (VOICE_NARRATOR, "+0Hz", "+0%", "कबीर अपनी जेब से एक पीतल का कम्पास निकालता है। सुई पागलों की तरह घूम रही है।"),
    (VOICE_KABIR, "-8Hz", "-10%", "यहाँ कोई मशीन नहीं चल रही... फिर ये हवा क्यों जल रही है?"),
    (VOICE_NARRATOR, "+0Hz", "+5%", "अचानक ज़मीन पर फैली स्याही ऊपर उठती है और एक जलती हुई तलवार का रूप ले लेती है। माया छत के बीम से कूदती है, हाथ में चॉक का टुकड़ा। वह हवा में एक गोल घेरा खींचती है।"),
    (VOICE_MAYA, "+5Hz", "+10%", "झुक जाओ! ये इंक-ब्लेड नाम नहीं पूछता!"),
    (VOICE_NARRATOR, "+0Hz", "+0%", "कबीर पीछे लुढ़कता है। तलवार दीवार में धँसती है। कोई चिंगारी नहीं, बस काला धुआँ।"),
    (VOICE_KABIR, "-5Hz", "+0%", "तुम कौन हो? और ये जादू-वादू कब से बैलिस्टिक से तेज़ हो गया?"),
    (VOICE_MAYA, "+3Hz", "+5%", "जिस दिन शहर की नींव में पहला ताबीज़ गड़ा था। अब गोली छोड़ो, वरना ये प्रेस हम दोनों को किताब बना देगा।"),
    (VOICE_NARRATOR, "-5Hz", "-5%", "एक्सटीरियर, प्रेस की गली, लगातार। दरवाज़ा टूटता है। तीन नकाबपोश साया-गार्ड्स अंदर आते हैं। उनकी आँखों में नीली चमक है।"),
    (VOICE_NARRATOR, "+0Hz", "+5%", "कबीर दो पर गोलियाँ चलाता है। गोलियाँ हवा में रुक जाती हैं। माया ज़मीन पर हाथ मारती है, और स्याही की लहर गार्ड्स के पैरों को जकड़ लेती है।"),
    (VOICE_MAYA, "+5Hz", "+8%", "ये पकड़ो! इसे तोड़ना मत, वरना तुम्हारा अतीत बाहर आ जाएगा।"),
    (VOICE_NARRATOR, "+0Hz", "-5%", "कबीर एक चमड़े का लॉकेट लपकता है। अंदर एक आधी जली हुई फ़ाइल है, जिस पर कबीर के पिता का नाम लिखा है।"),
    (VOICE_KABIR, "-5Hz", "-15%", "ये... ये कैसे?"),
    (VOICE_GHOST, "-20Hz", "-15%", "तभी प्रेस के बीचों-बीच एक काला भँवर खुलता है। अंदर से एक आवाज़ गूँजती है। पहला ताला टूट चुका है, कबीर। अब बताओ... तुम शहर बचाओगे या अपने बाप का गुनाह?")
]

async def main():
    video_clips = []
    
    for i, ((voice, pitch, rate, text), img) in enumerate(zip(scenes, images)):
        audio_file = f"part_{i}.mp3"
        clip_file = f"clip_{i}.mp4"
        
        # 1. हर सीन की अलग हिंदी डबिंग बनाना
        communicate = edge_tts.Communicate(text, voice, pitch=pitch, rate=rate)
        with open(audio_file, "wb") as f:
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])
        
        # 2. इमेज को फुल HD (1280x720) में सेट करके ऑडियो के साथ वीडियो क्लिप बनाना
        subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-i", img, "-i", audio_file,
            "-vf", "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2",
            "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac", "-b:a", "192k",
            "-pix_fmt", "yuv420p", "-shortest", clip_file
        ], check=True)
        video_clips.append(clip_file)

    # 3. सभी 14 वीडियो क्लिप्स को जोड़कर एक फाइनल MP4 वीडियो बनाना
    with open("concat_list.txt", "w") as f:
        for clip in video_clips:
            f.write(f"file '{clip}'\n")
            
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "concat_list.txt",
        "-c", "copy", "final_video.mp4"
    ], check=True)

if __name__ == "__main__":
    asyncio.run(main())

