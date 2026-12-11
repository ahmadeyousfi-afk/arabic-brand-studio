import os,sys,json,base64,urllib.request
f=sys.argv[1]; lines=sys.argv[2]
a=base64.b64encode(open(f,"rb").read()).decode()
p=("أنت مدقق نطق عربي خليجي. استمع للتسجيل. السطور المقصودة بالترتيب:\n"+lines+
"\nلكل سطر: هل النطق صحيح؟ حدّد الكلمات الخاطئة (حرف/تشكيل/إعراب/تنغيم روبوتي)، ودرجة طبيعية من 10، واقتراح كتابة مشكّلة أو صياغة بديلة تعطي نطقاً أفضل. وفي النهاية رأيك في اللهجة والإيقاع عموماً. باختصار.")
b={"contents":[{"parts":[{"inlineData":{"mimeType":"audio/wav","data":a}},{"text":p}]}]}
for m in ["gemini-2.5-flash","gemini-2.5-pro"]:
    try:
        r=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",json.dumps(b).encode(),{"Content-Type":"application/json","x-goog-api-key":os.environ["GEMINI_API_KEY"]})
        j=json.load(urllib.request.urlopen(r,timeout=180))
        print(m);print(j["candidates"][0]["content"]["parts"][0]["text"]);break
    except Exception as e: print(m,"ERR",e)
