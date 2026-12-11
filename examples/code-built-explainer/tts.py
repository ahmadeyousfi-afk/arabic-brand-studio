import os, sys, json, base64, urllib.request, wave
TEXT = open("script.txt", encoding="utf8").read().strip()
VOICE = sys.argv[1] if len(sys.argv) > 1 else "Algenib"
for m in ["gemini-2.5-flash-preview-tts", "gemini-3.1-flash-tts-preview", "gemini-2.5-pro-preview-tts"]:
    body = {"contents": [{"parts": [{"text": TEXT}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
              "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}}}}
    r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
        json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    try:
        j = json.load(urllib.request.urlopen(r, timeout=180))
        pcm = base64.b64decode(j["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
        with wave.open("vo/vo.wav", "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
        print("OK", m, len(pcm) / 48000, "s"); break
    except Exception as e:
        print(m, "ERR", getattr(e, "code", e))
