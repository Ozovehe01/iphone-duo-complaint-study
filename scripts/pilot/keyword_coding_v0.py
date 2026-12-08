import json, re, collections, sys

V = json.load(open('/home/claude/duo/s2/videos.json'))

BUCKET = {
    'US': 'US & Canada', 'CA': 'US & Canada',
    'GB': 'UK', 'AU': 'UK',  # AU merged into UK (n=2-3) as English-Commonwealth
    'FR': 'Europe', 'IT': 'Europe', 'DE': 'Europe',
    'KR': 'Korea',
    'JP': 'Japan/Taiwan/SG', 'TW': 'Japan/Taiwan/SG', 'SG': 'Japan/Taiwan/SG',
    'AE': 'Middle East', 'SA': 'Middle East', 'KW': 'Middle East', 'TR': 'Middle East',
    'NG': 'Africa', 'ZA': 'Africa',
    'BR': 'Latin America', 'MX': 'Latin America', 'VE': 'Latin America', 'CO': 'Latin America',
    'ID': 'S & SE Asia', 'PH': 'S & SE Asia', 'TH': 'S & SE Asia', 'MY': 'S & SE Asia',
    'PK': 'S & SE Asia', 'NP': 'S & SE Asia',
}

CODES = {
 'Price / value': r"price|pric(?:ey|ed)|expensive|\bcost|worth|money|overpriced|\$ ?\d|\d ?dollars?|2,?000|1,?999|£|pounds|naira|₦|\brand\b|dirham|riyal|가격|비싸|만원|가성비|値段|価格|高い|コスパ|円|سعر|غالي|فلوس|ريال|درهم|\bprix\b|\bcher\b|prezzo|\bcaro\b|precio|preço|\bpreis|teuer|harga|mahal|rupiah|juta",
 'Lag / glitches': r"\blag|laggy|glitch|\bbug|stutter|crash|freez|\bslow\b|렉|버벅|버그|끊기|カクカク|バグ|もっさり|تعليق|بطيء|\blent\b|saccad|lento|scatti|se traba|\btrava|ruckel|lemot|ngelag",
 'Camera': r"camera|selfie|telephoto|zoom|\blens|caméra|appareil photo|fotocamera|cámara|câmera|kamera|카메라|셀카|망원|カメラ|自撮り|望遠|ズーム|كاميرا|سيلفي",
 'Apps not optimized': r"optimi[sz]|otimiz|ottimizz|optimier|optimasi|black bars?|letterbox|aspect ratio|bandes noires|bande nere|barras negras|barras pretas|schwarze balken|최적화|레터박스|여백|最適化|黒帯|متوافق|حواف",
 'Durability / crease': r"crease|crack|broke|\bbreak|fragile|scratch|hinge|durab|\bdrop|주름|깨지|깨졌|내구|힌지|折り目|割れ|耐久|ヒンジ|كسر|انكسر|متانة|مفصل|\bpli\b|cass[ée]|charnière|piega|rott[oa]|cerniera|pliegue|\broto\b|frágil|bisagra|dobra|quebr|dobradiça|kaputt|zerbrech|scharnier|lipatan|retak|rusak|pecah|engsel",
 'No Face ID': r"face ?id|faceid|touch ?id|페이스 ?아이디|터치 ?아이디|フェイスid|タッチid|بصمة|sidik jari",
 'Weight / size / buttons': r"heavy|weigh|\bgrams?\b|thick|bulky|button|one hand|one-hand|left[- ]hand|\bgrip|무거|무게|두께|버튼|한 ?손|重さ|重量|厚み|ボタン|片手|ثقيل|وزن|ازرار|أزرار|lourd|\bpoids|bouton|pesante|\bpeso\b|tasti|pesado|botones|botões|\bschwer|gewicht|tasten|berat|tebal|tombol",
 'Battery / charging': r"battery|charg|배터리|충전|バッテリー|充電|電池|بطارية|شحن|batterie|batteria|ricaric|batería|bateria|carreg|\bakku|baterai|ngecas",
 'Screen texture / colour': r"matte|nano|texture|reflect|glare|매트|텍스처|반사|マット|反射|مطفي|\bmat\b|reflet|opaco|riflessi|\bmate\b|reflejo|fosca|reflexo|\bmatt\b|doff",
 'Social / status': r"dinner|people (?:look|stare|ask)|stares?|\bflex|status|show(?:ing)? off|attention|in public|사람들|시선|플렉스|허세|人前|目立|الناس|فخم|هيبة|frime|presumir|ostent|angeben|pamer",
 'Availability / eSIM': r"available|availability|import|e-?sim|sold out|out of stock|\bstock\b|pre-?order|waitlist|출시|직구|해외|이심|発売|在庫|متوفر|شريحة|disponib|esgotad|agotad|ausverkauft|verfügbar|tersedia|belum masuk",
}
RX = {k: re.compile(v, re.I) for k, v in CODES.items()}
REL = re.compile(r"duo|듀오|デュオ|ديو|ايفون دو|آيفون دو|杜奥", re.I)
EXCLUDE = {"suna_rp5", "dra3c_repair_center"}
NOT_SHOP = {"heillyraices", "kanockgadget", "zinggadget", "mobilefeed"}
SHOP = re.compile(r"store|shop|mobile|phone|gadget|telecom|اتصالات|متجر|電訊|폰가게", re.I)
SHOPTXT = re.compile(r"\bdm\b|order now|available now|in stock|whatsapp|call us|delivery|swap|nationwide|للطلب|متوفر الآن|توصيل|واتساب", re.I)

rows = []
for k, v in V.items():
    text = (v.get('transcript') or '') + '\n' + (v.get('desc') or '')
    rel = (bool(REL.search(text)) or bool(v.get('queries'))) and v['user'] not in EXCLUDE
    shop = bool(SHOP.search(v['user'] or '')) or bool(SHOPTXT.search(v.get('desc') or ''))
    b = BUCKET.get(v['region'], 'Other')
    codes = {c: bool(r.search(text)) for c, r in RX.items()}
    rows.append(dict(id=k, user=v['user'], region=v['region'], bucket=b, relevant=rel, retailer=shop,
                     has_tr=len(v.get('transcript') or '') > 40, plays=v.get('plays') or 0, **codes))
json.dump(rows, open('/home/claude/duo/s2/coded.json', 'w'))
