"""Labelled caller transcripts for the scam-type classifier.

Written before the classifier's cue lists, so they are not tuned to it. All
invented. Mix of Hinglish (Latin script), Hindi (Devanagari) and English.

SAMPLES:  (expected_type, caller_text)
KNOWN_FAILURES: transcripts the classifier gets wrong, with what it says and why.
"""

SAMPLES = [
    # ---- KYC / bank impersonation
    ("kyc_bank", "bank wala bankar call aaya, bola KYC update nahi hua to account band ho jayega, maine OTP bata diya"),
    ("kyc_bank", "Someone called saying he is from SBI head office, my PAN card is not linked and he asked for the OTP"),
    ("kyc_bank", "मुझे बैंक से कॉल आया कि केवाईसी पेंडिंग है, एक लिंक भेजा और ओटीपी पूछा"),
    ("kyc_bank", "credit card ke reward points redeem karne ke liye call aaya, card number aur OTP le liya"),

    # ---- Digital arrest
    ("digital_arrest", "CBI wale video call pe hain, bol rahe hain mere naam pe parcel mein drugs mile"),
    ("digital_arrest", "Mumbai police ke naam se call aaya, bole money laundering case mein arrest warrant hai, do din se video call pe rakha"),
    ("digital_arrest", "A man in uniform on Skype said I am under digital arrest and must transfer money for verification"),
    ("digital_arrest", "फेडेक्स से कॉल आया कि मेरे नाम का पार्सल पकड़ा गया, फिर सीबीआई अफसर ने कहा गिरफ्तार कर लेंगे"),

    # ---- Investment / trading
    ("investment_trading", "WhatsApp group mein stock market tips dete the, unke app pe trading karwayi, profit dikha raha tha par withdraw nahi ho raha"),
    ("investment_trading", "I invested in a crypto platform promising 30 percent monthly returns, now they ask for tax to withdraw"),
    ("investment_trading", "शेयर बाज़ार में निवेश के नाम पर पैसे लिए, आईपीओ में अलॉटमेंट का वादा किया"),
    ("investment_trading", "ek aunty ne bola paise double ho jayenge 15 din mein, maine 50 hazaar laga diye"),

    # ---- Job / task
    ("job_task", "job ke registration fee ke naam pe paise liye"),
    ("job_task", "Telegram pe part time kaam mila, YouTube videos like karne ke 50 rupaye, phir prepaid task ke liye paise maange"),
    ("job_task", "I got an offer letter from an airline, they asked for security deposit before joining"),
    ("job_task", "घर बैठे काम का मैसेज आया, होटल को रेटिंग देने का टास्क, फिर बोला पहले पैसे जमा करो"),

    # ---- Sextortion
    ("sextortion", "ek ladki ne video call kiya, baad mein meri video record karke bol rahe viral kar denge"),
    ("sextortion", "Someone morphed my photos into obscene images and is blackmailing me, demanding money or they will send to my family"),
    ("sextortion", "अश्लील वीडियो बनाकर ब्लैकमेल कर रहे हैं, रिश्तेदारों को भेजने की धमकी"),
    ("sextortion", "dating app pe dosti hui, private photos bheji, ab paise maang raha hai warna leak kar dega"),

    # ---- UPI / QR
    ("upi_qr", "OLX pe QR code scan karwaya, paise receive karne ke bahane"),
    ("upi_qr", "army officer bankar sofa kharidne ka bola, collect request bheji aur maine PIN daal diya"),
    ("upi_qr", "galti se paise bhej diye bolkar phone aaya, wapas karne ko request aayi, maine approve kar di"),
    ("upi_qr", "दुकान पर किसी ने क्यूआर कोड बदल दिया, पेमेंट किसी और के खाते में गया"),

    # ---- Other
    ("other", "Amazon ka customer care number Google pe search kiya, unhone refund ke liye app download karwaya"),
    ("other", "mera SIM band ho gaya aur fir account se paise nikal gaye"),
    ("other", "bijli bill pending hai bolkar message aaya, connection kat jayega"),
    ("other", "pata nahi kaise, bas paise kat gaye account se"),
]


# Held-out set: written AFTER the classifier existed, run once, score reported as-is
# (the classifier was not tuned on these). Different wording from SAMPLES on purpose.
HELDOUT = [
    ("kyc_bank", "ek aadmi bola main HDFC se bol raha hoon, aapka debit card expire ho raha hai, naya banane ke liye number batao"),
    ("kyc_bank", "ਬੈਂਕ ਵਾਲਾ ਬਣ ਕੇ ਫ਼ੋਨ ਆਇਆ, ਕੇਵਾਈਸੀ ਅਪਡੇਟ ਕਰਨ ਲਈ ਓਟੀਪੀ ਮੰਗਿਆ"),
    ("digital_arrest", "TRAI se call aaya ki mera number band hoga, phir unhone call transfer ki ek police inspector ko jo bola Aadhaar se illegal account khula hai"),
    ("digital_arrest", "they kept me on video for six hours, said I cannot tell anyone, it is a national secret investigation"),
    ("investment_trading", "Instagram pe ek ad dekha forex ka, unke mentor ne guaranteed income bataya, 2 lakh daal diye ab app band hai"),
    ("investment_trading", "naan oru app la panam pottu, lAbam varum nu sonnanga, ippo edukka mudiyala"),
    ("job_task", "mere bete ko Canada ka visa aur kaam dilane ke naam pe agent ne paise liye"),
    ("job_task", "amazon product review karne ka kaam tha, pehle 3 baar paise mile, phir bola merchant task ke liye 10 hazaar bharo"),
    ("sextortion", "raat ko ek unknown number se video call aaya, uthaya to galat cheez chal rahi thi, ab screenshot bhej ke paise maang raha"),
    ("sextortion", "someone threatened to post my intimate pictures online unless I paid"),
    ("upi_qr", "Facebook marketplace pe bike bechi, kharidne wale ne bola advance bhejta hoon, ek link bheja, PIN dalte hi paise kat gaye"),
    ("upi_qr", "cashback ka scratch card aaya PhonePe pe, claim kiya to paise chale gaye"),
    ("other", "loan app se 5 hazaar liya tha, ab gaali de rahe hain aur contacts ko message bhej rahe hain"),
    ("other", "electricity wale bankar bola aaj raat connection kat jayega, ek app install karwaya"),
]

# Found by trying harder phrasings after the first run. The classifier gets these wrong.
KNOWN_FAILURES = [
    # (expected, text, why it fails)
    ("job_task",
     "Telegram pe task diya, pehle chhota invest karo phir bada profit milega bola, trading jaisa dikhta tha",
     "Task scams pitch the deposit as an 'investment' with 'profit'; investment cues outweigh the single 'task' cue."),
    ("other",
     "maine koi KYC nahi karwaya, na koi OTP diya, phir bhi paise kat gaye",
     "Negation is ignored: 'KYC' and 'OTP' are matched even though the caller denies them."),
    ("sextortion",
     "video call pe police wala bana aur bola tumhari video hamare paas hai, case band karne ke paise do",
     "Sextortion follow-ups often impersonate police; 'police' + 'video call' + 'case' look like digital arrest."),
]
