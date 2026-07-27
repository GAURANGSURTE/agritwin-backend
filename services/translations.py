"""
Multilingual SMS content.

Per the docx spec, every farmer gets SMS in THREE languages:
  1. English   (always)
  2. Hindi     (always)
  3. Native language based on their state (models/farmer.py STATE_LANGUAGE_MAP)

Strategy:
  - High-frequency, structured messages (disease advice, weather tips,
    reminders) use hand-written templates below -> instant, free, no API
    calls, and reliable even if the LLM/network is unavailable.
  - Anything outside those templates (e.g. free-form chatbot replies)
    falls back to services/llm_translate.py which uses Claude.
"""

LANGUAGE_NAMES = {
    "en": "English",
    "hi": "Hindi",
    "mr": "Marathi",
    "pa": "Punjabi",
    "ta": "Tamil",
    "te": "Telugu",
    "kn": "Kannada",
    "gu": "Gujarati",
    "bn": "Bengali",
    "ml": "Malayalam",
}

# ---- Disease advice, translated ----
DISEASE_ADVICE_I18N = {
    "healthy": {
        "hi": "aapki fasal swasth dikh rahi hai. apna niyamit sinchai aur nigrani jaari rakhein.",
        "mr": "tumchi peek nirogi disat aahe. niyamit paani ani laksha continue theva.",
        "pa": "tuhadi fasal tandurust dikh rahi hai. apni niyamit sinchai jaari rakho.",
        "ta": "ungal payir aarogyamaga உள்ளது. sagajamaana pasana matrum karutharai thodaryungal.",
        "te": "మీ పంట ఆరోగ్యంగా ఉంది. సాధారణ నీటిపారుదల మరియు పర్యవేక్షణ కొనసాగించండి.",
        "kn": "nimma bele aarogyakaravaagide. niyamita neeravari mattu nigaani mundhuvaresi.",
        "gu": "tamari pak swastha dekhay chhe. niyamit paani ane dekhrekh chaalu rakho.",
        "bn": "আপনার ফসল সুস্থ দেখাচ্ছে। নিয়মিত সেচ ও পর্যবেক্ষণ চালিয়ে যান।",
        "ml": "ningalude vilav aarogyamullathayi kaanunnu. saadhaarana jalasechavum nireekshanavum thudarnnu nadathu.",
    },
    "early_blight": {
        "hi": "early blight (patti jhulsa) mila hai. sankramit pattiyon ko hataayein, copper-based fungicide chhidkein.",
        "mr": "early blight aadhalla aahe. sankramit paane kadha, copper-based fungicide fawara.",
        "pa": "early blight labhi hai. sankraman waale patte hatao te copper fungicide chhidko.",
        "ta": "early blight kandu pidikkapattadhu. paadhikkappatta ilaigalai neekki copper fungicide thelikkavum.",
        "te": "ఎర్లీ బ్లైట్ కనుగొనబడింది. వ్యాధిగ్రస్త ఆకులను తొలగించి కాపర్ ఫంగిసైడ్ చల్లండి.",
        "kn": "early blight patteyaagide. sonku patta elegalannu tegedu copper fungicide sinchisi.",
        "gu": "early blight malyu chhe. asar padela paandda kadhi copper fungicide chhaanto.",
        "bn": "আর্লি ব্লাইট শনাক্ত হয়েছে। আক্রান্ত পাতা সরিয়ে কপার ছত্রাকনাশক স্প্রে করুন।",
        "ml": "early blight kandethiyittund. baadhicha ilakal neekkam cheythu copper fungicide thelikkuka.",
    },
    "late_blight": {
        "hi": "late blight mila - yeh geele mausam mein tezi se failta hai. 24 ghante mein fungicide dalein.",
        "mr": "late blight sapadla - olya havaman madhe tvarit pasarto. 24 taasat fungicide fawara.",
        "pa": "late blight labhi - geele mausam vich tezi naal faildi hai. 24 ghantia vich fungicide paao.",
        "ta": "late blight kandupidikkapattadhu - eeramaana vaanilaiyil veganamaaga parivum. 24 mani neram fungicide.",
        "te": "లేట్ బ్లైట్ కనుగొనబడింది - తడి వాతావరణంలో వేగంగా వ్యాపిస్తుంది. 24 గంటల్లో ఫంగిసైడ్ వేయండి.",
        "kn": "late blight patteyaagide - odda havamanadalli beganne haravutthade. 24 gantegalolage fungicide haaki.",
        "gu": "late blight malyu - bhinnaa havaman ma zadpthi felaay chhe. 24 kalak ma fungicide chhaanto.",
        "bn": "লেট ব্লাইট শনাক্ত হয়েছে - ভেজা আবহাওয়ায় দ্রুত ছড়ায়। ২৪ ঘণ্টার মধ্যে ছত্রাকনাশক দিন।",
        "ml": "late blight kandethi - naniya kaalaavasthayil vegam paടarum. 24 mani kondu fungicide iduka.",
    },
    "powdery_mildew": {
        "hi": "powdery mildew mila hai. sulphur ya neem oil fungicide chhidkein, paudon ke beech jagah badhaayein.",
        "mr": "powdery mildew sapadla. sulphur kinva neem oil fawara mara, rop antar vadhva.",
        "pa": "powdery mildew mili hai. sulphur ya neem oil paao, paudian vich vidh jagah rakho.",
        "ta": "powdery mildew kandupidikkapattadhu. sulphur allathu neem oil thelikkavum, idaivelii athikarikkavum.",
        "te": "పౌడరీ మిల్డ్యూ కనుగొనబడింది. సల్ఫర్ లేదా వేప నూనె పిచికారీ చేయండి, మొక్కల మధ్య దూరం పెంచండి.",
        "kn": "powdery mildew patteyaagide. sulphur athava beevu enne sinchisi, sasigala naduve antara heche.",
        "gu": "powdery mildew malyu chhe. sulphur athva limbdi na tel chhaanto, chhodo vachche jagya vadhaaro.",
        "bn": "পাউডারি মিলডিউ শনাক্ত হয়েছে। সালফার বা নিম তেল স্প্রে করুন, গাছের মধ্যে দূরত্ব বাড়ান।",
        "ml": "powdery mildew kandethi. sulphur allenkil veppenna thelikkuka, chedikal thammil akalam koottuka.",
    },
    "leaf_spot": {
        "hi": "leaf spot mila hai. sankramit pattiyan hataayein, fungicide ka chhidkav karein.",
        "mr": "leaf spot sapadla. sankramit paane kadha, fungicide fawara.",
        "pa": "leaf spot labhi hai. sankraman waale patte hatao, fungicide paao.",
        "ta": "leaf spot kandupidikkapattadhu. paadhikkappatta ilaigalai neekki fungicide thelikkavum.",
        "te": "లీఫ్ స్పాట్ కనుగొనబడింది. వ్యాధిగ్రస్త ఆకులను తొలగించి ఫంగిసైడ్ చల్లండి.",
        "kn": "leaf spot patteyaagide. sonku elegalannu tegedu fungicide sinchisi.",
        "gu": "leaf spot malyu chhe. asar padela paandda kadhi fungicide chhaanto.",
        "bn": "লিফ স্পট শনাক্ত হয়েছে। আক্রান্ত পাতা সরিয়ে ছত্রাকনাশক স্প্রে করুন।",
        "ml": "leaf spot kandethi. baadhicha ilakal neekkam cheythu fungicide thelikkuka.",
    },
    "bacterial_blight": {
        "hi": "bacterial blight mila hai. geele khet mein kaam karne se bachein, copper bactericide ka prayog karein.",
        "mr": "bacterial blight sapadla. olya shetat kaam karne taalaa, copper bactericide vaapra.",
        "pa": "bacterial blight labhi hai. geele khet ch kaam karan to bacho, copper bactericide vartoo.",
        "ta": "bacterial blight kandupidikkapattadhu. eeramaana vayalil velai seyvadhai thavirkkavum, copper bactericide payanpaduthavum.",
        "te": "బాక్టీరియల్ బ్లైట్ కనుగొనబడింది. తడి పొలంలో పని చేయవద్దు, కాపర్ బాక్టీరిసైడ్ వాడండి.",
        "kn": "bacterial blight patteyaagide. odda holadalli kelasa madabedi, copper bactericide balasi.",
        "gu": "bacterial blight malyu chhe. bhinnaa khetar ma kaam karvanu taado, copper bactericide vaapro.",
        "bn": "ব্যাকটেরিয়াল ব্লাইট শনাক্ত হয়েছে। ভেজা মাঠে কাজ এড়িয়ে চলুন, কপার ব্যাকটেরিসাইড ব্যবহার করুন।",
        "ml": "bacterial blight kandethi. nanaya vayalil pani cheyyunnathu ozhivakkuka, copper bactericide upayogikkuka.",
    },
    "rust": {
        "hi": "rust (jang) mila hai. triazole fungicide dalein aur aas-paas ke jangli paudhe hataayein.",
        "mr": "rust sapadla. triazole fungicide vapra ani aajubaajuchi tan kadha.",
        "pa": "rust labhi hai. triazole fungicide vartoo te aale-dwaale di jhaad-booti hatao.",
        "ta": "rust kandupidikkapattadhu. triazole fungicide payanpaduthi arugil ulla kaattu selavugalai neekkavum.",
        "te": "రస్ట్ కనుగొనబడింది. ట్రయాజోల్ ఫంగిసైడ్ వేసి చుట్టుపక్కల కలుపు మొక్కలను తొలగించండి.",
        "kn": "rust patteyaagide. triazole fungicide haaki suttamuttalina kaadu gida tegeyiri.",
        "gu": "rust malyu chhe. triazole fungicide chhaanto ane aaspaas na jangali chhodva kadho.",
        "bn": "রাস্ট শনাক্ত হয়েছে। ট্রায়াজোল ছত্রাকনাশক দিন এবং আশেপাশের আগাছা সরান।",
        "ml": "rust kandethi. triazole fungicide idukayum chuttupaadulla kaattuchedikal neekkukayum cheyyuka.",
    },
    "nutrient_deficiency": {
        "hi": "poshak tatvon ki kami dikh rahi hai. santulit NPK khaad dein aur mitti ki jaanch karayein.",
        "mr": "poshak tatvanchi kami disat aahe. santulit NPK khat dya ani maati tapasa.",
        "pa": "poshak tattva di kami dikh rahi hai. santulit NPK khaad pao te mitti di jaanch karwao.",
        "ta": "ooṭṭaccattu kuraivu theriyugiradhu. samanaana NPK uram idavum, mann pariiodhanai seyyavum.",
        "te": "పోషకాల లోపం కనిపిస్తోంది. సమతుల్య NPK ఎరువు వేయండి, మట్టి పరీక్ష చేయించండి.",
        "kn": "poshakaamshagala koraté kaanuttide. santulita NPK gobbara haaki, mannu parikshe madisi.",
        "gu": "poshak tatvo ni khaamt dekhay chhe. santulit NPK khatar aapo ane matinu parikshan karaavo.",
        "bn": "পুষ্টির অভাব দেখা যাচ্ছে। সুষম NPK সার দিন এবং মাটি পরীক্ষা করান।",
        "ml": "poshakakkurav kaanunnu. santhulitha NPK vaLam idukayum mannu pareekshikkukayum cheyyuka.",
    },
}

WEATHER_PHRASES_I18N = {
    "severe_warning": {
        "hi": "GAMBHEER MAUSAM CHETAWANI",
        "mr": "TEEVRA HAVAMAN ISHARA",
        "pa": "GAMBHEER MAUSAM CHETAVNI",
        "ta": "kaduமான vaanilai echarikkai",
        "te": "తీవ్రమైన వాతావరణ హెచ్చరిక",
        "kn": "teevra havaamana eccharike",
        "gu": "gambhir havaman cheteni",
        "bn": "গুরুতর আবহাওয়া সতর্কতা",
        "ml": "kadutha kaalavastha munnariyippu",
    },
    "heavy_rain": {
        "hi": "bhaari baarish ki sambhavna hai - chhidkav taal dein aur nikaasi jaanch lein.",
        "mr": "jordaar paausachi shakyata aahe - fawarni pudhe dhakla, nikasi tapasa.",
        "pa": "bhaari mind di sambhavna hai - chhidkao taal do te nikaasi vekho.",
        "ta": "kanmai mazhai edhirpaarkappadugiradhu - therppai thallipodavum, veLiyeetrathai sarichey.",
        "te": "భారీ వర్షం అవకాశం ఉంది - స్ప్రేయింగ్ వాయిదా వేయండి, డ్రైనేజీ చెక్ చేయండి.",
        "kn": "bhaari maleya sambhava ide - sinchane munde haakiri, nirgamana pariksisi.",
        "gu": "bhaari varsad ni sambhavna chhe - chhaantvanu taalo ane nikaal chhek karo.",
        "bn": "ভারী বৃষ্টির সম্ভাবনা - স্প্রে করা পিছিয়ে দিন এবং নিষ্কাশন পরীক্ষা করুন।",
        "ml": "kanakkaaya mazha pratheekshikkunnu - thelikkal maattivekkuka, drainage pareekshikkuka.",
    },
    "high_humidity": {
        "hi": "namee zyada hai - fungal rog ka khatra, fasal ko dhyaan se dekhein.",
        "mr": "aardrata jaast aahe - bura rogaacha dhoka, peek nit tapasa.",
        "pa": "namee ziada hai - fungal rog da khatra, fasal nu dhyaan naal vekho.",
        "ta": "eerappadhamm athigam - panju noi aabathu, payirai kavanamaaga paarkkavum.",
        "te": "తేమ ఎక్కువగా ఉంది - ఫంగల్ వ్యాధి ప్రమాదం, పంటను జాగ్రత్తగా చూడండి.",
        "kn": "aardrathe hecchide - shileendra roga apaaya, beleyannu gamanisi.",
        "gu": "bhej vadhaare chhe - fungal roog no khatro, pak ne dhyaanthi joyo.",
        "bn": "আর্দ্রতা বেশি - ছত্রাকজনিত রোগের ঝুঁকি, ফসল ভালো করে দেখুন।",
        "ml": "eerpp koodiyaal - fungal rogam saadhyatha, vilav sookshichu nireekshikkuka.",
    },
    "heatwave": {
        "hi": "garmi ki lahar hai - sinchai subah ya shaam ko karein.",
        "mr": "ushnata lahar aahe - paani sakalii kinva sandhyakali dya.",
        "pa": "garmi di lehar hai - sinchai savere ya shaam nu karo.",
        "ta": "veppa aletty - kaalaiyilo maalayilo neer paasanam seyyavum.",
        "te": "వేడి గాలులు - ఉదయం లేదా సాయంత్రం నీటిపారుదల చేయండి.",
        "kn": "shakhe alegalu - beligge athava sanje neeravari madi.",
        "gu": "garmi ni laher chhe - savaare athvaa saanje paani aapo.",
        "bn": "তাপপ্রবাহ - সকালে বা সন্ধ্যায় সেচ দিন।",
        "ml": "chood teruppam - roving nerathokke sandhya nerathokke jalasecham nadathuka.",
    },
    "strong_wind": {
        "hi": "tez hawa chal sakti hai - paudhon ko sahaara dein.",
        "mr": "jordaar vaara vaahu shakto - ropana aadhaar dya.",
        "pa": "tez hawa vagg sakdi hai - paudian nu sahaara do.",
        "ta": "veega kaatru - selagalai thaangi vaikkavum.",
        "te": "బలమైన గాలులు వీచవచ్చు - మొక్కలకు మద్దతు ఇవ్వండి.",
        "kn": "prabala gaali beesabahudu - sasigalige aadhara nidi.",
        "gu": "tivra pavan foonkai shake chhe - chhodvane tekoo aapo.",
        "bn": "প্রবল বাতাস বইতে পারে - গাছে খুঁটি দিন।",
        "ml": "shakthamaya kaattu veeshaam - chedikalkku thaangal nalkuka.",
    },
    "stable": {
        "hi": "mausam sthir hai - apna niyamit karyakram jaari rakhein.",
        "mr": "havaman sthir aahe - niyamit karyakram continue theva.",
        "pa": "mausam sthir hai - apna niyamit karyakram jaari rakho.",
        "ta": "vaanilai nilaiyaanaathaaga உள்ளது - sagajamaana amsangalai thodaryungal.",
        "te": "వాతావరణం స్థిరంగా ఉంది - మీ సాధారణ షెడ్యూల్ కొనసాగించండి.",
        "kn": "havaamana sthiravaagide - niyamitha karyakramavannu mundhuvaresi.",
        "gu": "havaman sthir chhe - tamaru niyamit schedule chaalu rakho.",
        "bn": "আবহাওয়া স্থিতিশীল - আপনার নিয়মিত সময়সূচী চালিয়ে যান।",
        "ml": "kaalaavastha sthirama - saadhaarana schedule thudarnnu nadathuka.",
    },
}

MISC_I18N = {
    "reminder_upload_photo": {
        "hi": "namaste! kripya apni fasal ki taaza tasveer bhejein taaki hum swasthya jaanch kar sakein.",
        "mr": "namaskar! krupaya tumchya pikachi taaji photo pathva jenekarun aamhi tapaasu shakato.",
        "pa": "sat sri akal! kirpa kar ke apni fasal di taaza tasveer bhejo.",
        "ta": "vanakkam! ungal payirin puthiya puthagappadatthai anuppavum.",
        "te": "నమస్తే! దయచేసి మీ పంట తాజా ఫోటో పంపండి.",
        "kn": "namaskaara! dayaviTTu nimma beleya hosa photo kaLisi.",
        "gu": "namaste! krupa karine tamari pak ni taaji photo mokli aapo.",
        "bn": "নমস্কার! অনুগ্রহ করে আপনার ফসলের সাম্প্রতিক ছবি পাঠান।",
        "ml": "namaskaram! dayavayi ningalude vilavinte puthiya photo ayakkuka.",
    },
    "no_photo_precaution": {
        "hi": "photo na milne tak hum aapko sirf mausam updates bhejenge, fasal salah nahi.",
        "mr": "photo na milalyaas aamhi tumhala फक्त havaman updates pathvu, peek salla nahi.",
        "pa": "photo na milan tak asi tuhanu sirf mausam updates bhejange.",
        "ta": "puthagappadam kidaikkumvarai vaanilai thagavalgal mattume anuppappadum.",
        "te": "ఫోటో వచ్చే వరకు మేము మీకు వాతావరణ అప్‌డేట్‌లు మాత్రమే పంపుతాము.",
        "kn": "photo baruvavaregu navu nimage havaamana update galannu maatra kaLisuttheve.",
        "gu": "photo na male tyaan sudhi ame tamane fakt havaman updates moklishu.",
        "bn": "ছবি না পাওয়া পর্যন্ত আমরা শুধু আবহাওয়া আপডেট পাঠাব।",
        "ml": "photo kittunna vare njangal kaalaavastha update mathram ayakkum.",
    },
}


def get_disease_line(label, lang):
    if lang == "en" or label not in DISEASE_ADVICE_I18N:
        return None
    return DISEASE_ADVICE_I18N.get(label, {}).get(lang)


def get_weather_phrase(key, lang):
    if lang == "en":
        return None
    return WEATHER_PHRASES_I18N.get(key, {}).get(lang)


def get_misc(key, lang):
    if lang == "en":
        return None
    return MISC_I18N.get(key, {}).get(lang)
