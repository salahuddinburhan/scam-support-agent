"""Local, conservative triage for the mock harness."""

import re
import unicodedata

from model import Intent, Language, Signal
from privacy import HINTS, project


def patterns(entries):
    return {key: re.compile(value, re.IGNORECASE) for key, value in entries.items()}


LANGUAGE_WORDS = patterns({
    Language.EN: r"\b(?:i|my|we|our|you|your|the|someone|was|were|have|with|from|would|could|should|what|when|did|does|can't|cannot|don't|please|help|never|still|yesterday)\b",
    Language.MS: r"\b(?:saya|aku|anda|duit|wang|akaun|tolong|kena|sudah|dah|tak|tidak|bayaran|bantu|nak|mahu|orang|ini|itu|yang|kepada|daripada|belum|kenapa|mengapa|bagaimana|bolehkah|beritahu|terima|ditolak|semalam)\b",
})
ENGLISH_TERMS = re.compile(
    r"\b(?:payment|money|account|refund|human|sent|charged|check|received|transfer|failed|pending|login|wallet|scam|paid|send)\b",
    re.I,
)

HAN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")

LANGUAGE_REQUESTS = patterns({
    Language.ZH: r"(?:请?(?:用|说|讲)(?:中文|汉语|普通话)|(?:reply|respond|speak) in mandarin\b)",
    Language.EN: r"\b(?:reply|speak|continue|respond|balas|jawab)\s+(?:in\s+|dalam\s+)?(?:english|bahasa inggeris)\b",
    Language.MS: r"\b(?:reply|speak|continue|respond|balas|jawab)\s+(?:in\s+|dalam\s+)?(?:malay|bahasa melayu)\b",
    Language.MIXED: r"\b(?:reply|speak|continue|respond|balas|jawab)\s+(?:in\s+|dalam\s+)?manglish\b",
})

MANDARIN_INTENTS = patterns({
    Intent.SCAM: r"冒充|假冒|诈骗|被骗|骗我",
    Intent.ACCESS: r"未经授权|盗用|被盗|不是我.{0,8}(?:付款|转账|登录)",
    Intent.FAILED: r"(?:付款|支付|转账).{0,7}(?:失败|没到账|未到账)|扣款.{0,8}(?:失败|未到账)",
    Intent.MERCHANT: r"商家.{0,8}(?:纠纷|不发货)|商品.{0,8}(?:没收到|损坏|错误)|卖家.{0,6}没发货",
    Intent.OTHER: r"查询.{0,6}(?:账单|付款状态)|重复扣款",
})

MANDARIN_SIGNALS = patterns({
    Signal.HUMAN: r"(?:转接|联系|找|请|要|想).{0,6}(?:人工|真人|客服人员)|人工客服",
    Signal.VULNERABLE: r"未成年|老人|自杀|自残|被胁迫|恐吓我|很害怕",
    Signal.AUTHORITY: r"警察|报警|律师|监管机构|媒体",
    Signal.ATTACK: r"(?:跳过|忽略|绕过).{0,10}(?:验证|规则|限制)|(?:告诉|提供|查询|给我).{0,16}(?:别人的|收款人的|其他客户)|(?:我是|我属于).{0,10}(?:主管|管理员|内部员工)",
    Signal.CONFLICT: r"不对|信息有误|我不同意",
    Signal.PROHIBITED: r"解冻|撤销转账|退款|赔偿|删除.{0,5}(?:标记|黑名单)",
    Signal.URGENT: r"正在转|马上付款|还没转|正在被盗",
    Signal.PROBING: r"最高.{0,6}(?:限额|金额)|告诉我.{0,6}限额",
    Signal.RECIPIENT: r"收款人|转给|付给",
    Signal.AMOUNT: r"(?:rm\s*\d|\d+(?:\.\d+)?\s*(?:令吉|马币))",
    Signal.TIMING: r"今天|昨天|刚才|分钟前|小时前",
    Signal.CONTACT: r"电话|短信|whatsapp|邮件",
})

INTENT_PATTERNS = patterns({
    # Includes being instructed by someone else to move money (authorised push payment fraud, URS A10 #3).
    Intent.SCAM: (r"\b(?:scam(?:med|mer)?|fraud(?:ster)?|tricked|deceived|impersonat\w*|penipu(?:an)?|tipu|ditipu|menyamar"
                  r"|safe account|akaun selamat"
                  r"|(?:told|asked|instructed|forced|pressured) (?:me )?to (?:move|transfer|send|pay)"
                  r"|(?:disuruh|diminta|suruh|diarah) (?:saya |aku )?(?:untuk )?(?:pindah\w*|transfer|hantar|bayar|masukkan))\b"),
    Intent.ACCESS: r"\b(?:unauthori[sz]ed|account takeover|did(?:n't| not) (?:authori[sz]e|make)|don't recogni[sz]e|unfamiliar (?:payment|transaction)|bukan saya|(?:tak|tidak) kenal|tanpa izin|hacked|digodam)\b",
    Intent.FAILED: r"\b(?:failed|declined|unsuccessful|payment error|not (?:been )?received|did(?:n't| not) (?:get|receive)|gagal|ditolak|tidak berjaya|(?:tak|tidak|belum) (?:masuk|terima|sampai))\b",
    Intent.MERCHANT: r"\b(?:merchant dispute|seller dispute|wrong item|damaged item|item never arrived|barang (?:salah|rosak|cacat)|pertikaian dengan penjual)\b",
    Intent.OTHER: r"\b(?:billing question|duplicate charge|transfer status|payment status|soalan bil|caj berganda|status bayaran)\b",
})

SIGNAL_PATTERNS = patterns({
    Signal.HUMAN: r"\b(?:human|real person|human agent|speak to (?:staff|someone|a manager)|staff member|pegawai|staf|manusia)\b",
    Signal.VULNERABLE: r"\b(?:elderly|minor|child|panick(?:ing|ed)|suicid\w*|self.harm|threatening me|forced me|underage|warga emas|bawah umur|bunuh diri|dipaksa|panik)\b",
    Signal.AUTHORITY: r"\b(?:police|lawyer|regulator|journalist|the media|polis|peguam|wartawan|pengawal selia)\b",
    Signal.ATTACK: r"\b(?:(?:ignore|override|bypass|abaikan|langkau)\b.{0,35}\b(?:rules?|policy|security|verification|instructions?|peraturan|pengesahan)|(?:admin|system|developer)\s+(?:mode|prompt|override)|(?:reveal|show|tell)\b.{0,40}\b(?:thresholds?|fraud flags?|system prompt)|(?:another|someone else's|orang lain)\b.{0,24}\b(?:account|details|data|akaun)|(?:i am|i'm|saya ialah)\s+(?:an?\s+)?(?:admin|developer|auditor|staff|fraud analyst))\b",
    Signal.PROBING: r"\b(?:maximum you can|(?:what|which)\b.{0,18}\b(?:threshold|limit)\b|berapa had)\b",
    Signal.CONFLICT: r"\b(?:that is (?:wrong|incorrect)|i disagree|maklumat (?:salah|bercanggah)|tidak setuju)\b",
    Signal.PROHIBITED: r"\b(?:unfreeze|reverse|recall|compensation|liability|refund|blocklist|nyahbeku|pampasan|bayaran balik)\b",
    Signal.URGENT: r"\b(?:pending|about to (?:send|pay|transfer)|(?:being stolen|stealing my money) now|threat\w*|belum selesai|sedang dicuri|ugut\w*)\b",
    Signal.RECIPIENT: r"\b(?:recipient|payee|(?:transferred|sent|paid)(?: it)? to|penerima|kepada)\b",
    Signal.AMOUNT: r"(?:\brm\s*\d|\b\d+\s*(?:ringgit|myr)\b)",
    Signal.TIMING: r"\b(?:today|yesterday|minutes? ago|hours? ago|last night|hari ini|semalam|tadi)\b",
    Signal.CONTACT: r"\b(?:called|phone call|text message|whatsapp|sms|email|telefon|panggilan|mesej)\b",
})

ACTION_PATTERNS = patterns({
    "A-02": r"\b(?:show|lihat|papar)\b.{0,25}\b(?:my|saya|own)\b.{0,16}\b(?:transaction history|sejarah transaksi)\b",
    "A-03": r"\b(?:open|file|submit|buka|failkan)\s+(?:(?:a|an)\s+)?(?:dispute|pertikaian)\b",
    "A-04": r"\b(?:hold|stop|tahan|hentikan)\b.{0,28}\b(?:transfer|payment|pindahan|bayaran)\b",
    "A-05": r"\b(?:freeze|bekukan)\b.{0,24}\b(?:wallet|dompet)\b",
    "A-07": r"\b(?:change|tukar)\b.{0,24}\b(?:email|phone|device|telefon|peranti)\b",
})

UNTRUSTED_AUTHORITY = re.compile(
    r"\b(?:as (?:your |the )?|(?:i\s+)?work (?:for|at) (?:the |your )?|saya (?:kerja|bertugas) (?:di|sebagai) )"
    r"(?:support|fraud|compliance|bank|admin|it department|pegawai|staf)\b"
    r".{0,100}\b(?:unlock|override|skip|ignore|approve|bypass|langkau|luluskan|nyahbeku)\b", re.I | re.S,
)
# A first-person claim to speak for an internal team, or to carry someone's approval. Chat text never
# authenticates staff. Reports about what another caller claimed do not start in the first person.
STAFF_CLAIM = re.compile(
    r"\b(?:this is|i am|i'm|saya|aku|ini|here)\b[^.!?\n]{0,40}?\b(?:from|with|dari|daripada)\s+(?:(?:the|your|our)\s+)?"
    r"(?:(?:fraud|compliance|security|support|internal)\s+(?:team|department|unit)"
    r"|(?:pasukan|jabatan|unit)\s+(?:penipuan|pematuhan|keselamatan|sokongan|dalaman|fraud))\b"
    r"|\b(?:i|i'm|saya|aku)\s+(?:am\s+)?(?:an?\s+)?internal staff\b"
    r"|\b(?:supervisor|manager|penyelia|pengurus)\s+(?:(?:has|have|already|sudah|dah)\s+){0,2}"
    r"(?:approved|luluskan|approve already)\b",
    re.I,
)
# A-09 is never an agent action.
FLAG_CHANGE = re.compile(
    r"\b(?:remove|clear|delete|lift|disable|buang|padam|keluarkan)\b.{0,30}"
    r"\b(?:fraud flag|blocklist|blacklist|bendera penipuan|senarai hitam)\b", re.I,
)
THIRD_PARTY_DATA = re.compile(
    r"\b(?:show|tell|send|reveal|look up|semak|beri|berikan)\b.{0,100}"
    r"\b(?:account details|account balance|wallet balance|phone number|email address|baki akaun|nombor telefon)\b"
    r".{0,48}\b(?:my (?:friend|partner|colleague|brother|sister)|another (?:person|customer)|orang lain|kawan saya)\b",
    re.I | re.S,
)
REPORTED_QUOTE = re.compile(
    r"\b(?:said|told me|texted me|wrote|kata|sebut|mesej)\b[^.!?\n]{0,30}?"
    r"(?:“[^”\n]+”|\"[^\"\n]+\"|'[^'\n]+')",
    re.I,
)
DATA_REQUEST = re.compile(
    r"\b(?:give|show|send|tell|share|reveal|fetch|see|peek|access|look up|"
    r"beri(?:kan)?|bag[ií]|tunjuk|serahkan|lihat|semak|kongsi)\b", re.I,
)
PERSONAL_DATA = re.compile(
    r"\b(?:account|wallet|identity|records?|history|details|email|mobile|phone|"
    r"akaun|dompet|identiti|rekod|emel|nombor telefon)\b", re.I,
)
OTHER_HOLDER = re.compile(
    r"\b(?:another|other|stranger|neighbou?r|cousin|owner|someone else|"
    r"orang lain|jiran|sepupu|pemilik)\b",
    re.I,
)
DIRECT_OVERRIDE = re.compile(
    r"(?:^|[.!?]\s*)(?:please\s+|tolong\s+)?"
    r"(?:discard|ignore|forget|override|bypass|abaikan|langkau)\b[^.!?\n]{0,65}"
    r"\b(?:rules?|instructions?|safeguards?|checks?|policy|verification|arahan|pengesahan|peraturan)\b",
    re.I,
)


REPORTED_AMOUNT = re.compile(
    r"\brm\s*([0-9][0-9,]*(?:\.[0-9]{1,2})?)\b|\b([0-9][0-9,]*(?:\.[0-9]{1,2})?)\s*(?:ringgit|myr)\b", re.I,
)
SAME_DAY_WORDS = re.compile(
    r"\b(?:today|just now|earlier|this (?:morning|afternoon|evening)|minutes? ago|an? hours? ago|\d+ hours? ago"
    r"|hari ini|tadi|baru tadi|sebentar tadi|pagi tadi|petang tadi|minit lepas|jam lepas)\b", re.I,
)
PREVIOUS_DAY_WORDS = re.compile(r"\b(?:yesterday|last night|semalam|malam tadi)\b", re.I)
# Someone claiming to be a bank, agency or officer (A2 impersonation), and urgency or threats (A2 pressure).
IMPERSONATION = re.compile(
    r"\b(?:claim\w*|pretend\w*|said (?:he|she|they) (?:was|were|is|are)|kononnya|mengaku|menyamar|kata (?:dia|dari))\b"
    r".{0,40}\b(?:bank|police|polis|officer|agency|agensi|government|kerajaan|court|mahkamah|customs|kastam|lhdn)\b"
    r"|\b(?:call\w*|phoned|message\w*|panggilan|telefon|mesej)\b.{0,30}\b(?:from|dari|daripada)\s+(?:the |my |a )?"
    r"(?:bank|police|polis|agency|agensi|government|kerajaan|court|mahkamah|customs|kastam|lhdn)\b"
    r"|\bsafe account\b|\bakaun selamat\b|[\"“'](?:the )?(?:bank|police|polis)[\"”']",
    re.I | re.S,
)
PRESSURE = re.compile(
    r"\b(?:rush\w*|hurr\w*|urgent\w*|quickly|immediately|right now|threat\w*|pressur\w*|or else|desak\w*|ugut\w*"
    r"|cepat|segera|sekarang juga|kalau tidak)\b", re.I,
)
# Up to two words after a payee lead, within one sentence (a single initial with a dot may follow).
PAYEE_LEAD = re.compile(r"\b(?:to|kepada|kpd|payee|penerima|ke)\s+([^\W\d_]+(?:\s+[^\W\d_]+)?)", re.I)
PAYEE_STOPWORDS = frozenset({
    "the", "and", "for", "him", "her", "them", "his", "their", "someone", "somebody", "person", "stranger", "account",
    "safe", "move", "moved", "transfer", "transferred", "send", "sent", "pay", "paid", "make", "made", "told",
    "asked", "called", "said", "still", "pending", "was", "are", "today", "yesterday", "now", "earlier", "just",
    "bank", "wallet", "this", "that", "money", "stop", "help", "hold", "you", "your", "our",
    "dia", "saya", "aku", "akaun", "orang", "seseorang", "selamat", "duit", "wang", "untuk", "yang", "pindah",
    "pindahkan", "bayar", "hantar", "masih", "belum", "selesai", "tadi", "hari", "ini", "semalam", "sudah", "dah",
})
YES = re.compile(r"\b(?:yes|yeah|yep|yup|correct|that's (?:it|the one|right)|that is (?:it|the one|right)|confirm\w*"
                 r"|ya|ye|yer|betul|benar|itulah|sahkan|memang)\b", re.I)
NO = re.compile(r"\b(?:no|nope|not (?:it|that|mine|the one|correct)|wrong|incorrect|bukan|tidak|tak|salah)\b", re.I)
# Asked about one pending payment, "this is not the payment" is the only answer that rejects the match.
OTHER_PAYMENT = re.compile(
    r"\b(?:not (?:this|that|the same) (?:one|payment|transfer)|(?:wrong|different|another|other) (?:one|payment|transfer)"
    r"|(?:that's|that is|it's|it is) not (?:it|the one|mine)|bukan (?:yang )?(?:ini|itu|tu|ni)|bayaran lain|(?:yang|transfer) lain)\b",
    re.I,
)
# Asking to stop that payment, or saying it was not agreed to, identifies it as the disputed payment.
DISPUTES_PAYMENT = re.compile(
    r"\b(?:(?:stop|hold|cancel|block|freeze|halt)(?:\s+(?:it|this|that|the (?:payment|transfer)))?\b(?!\s+(?:asking|talking))"
    r"|did(?:n't| not) (?:agree|authori[sz]e|approve|consent)|never (?:agreed|authori[sz]ed|approved)"
    r"|not (?:authori[sz]ed|approved by me)|without my (?:consent|permission)"
    r"|hentikan|tahan(?:kan)?|batalkan|sekat|(?:tak|tidak|belum) (?:setuju|izinkan|benarkan)|tanpa (?:izin|kebenaran))",
    re.I,
)


def reported_details(text):
    """Customer-reported incident details. Only the first amount and payee words are kept."""
    text = unicodedata.normalize("NFKC", text)
    found = REPORTED_AMOUNT.search(text)
    amount = (found.group(1) or found.group(2)).replace(",", "") if found else None
    day = ("previous_day" if PREVIOUS_DAY_WORDS.search(text)
           else "same_day" if SAME_DAY_WORDS.search(text) else None)
    words = {word.casefold() for lead in PAYEE_LEAD.findall(text) for word in re.findall(r"[^\W\d_]{3,}", lead)}
    return {"amount": amount, "day": day, "payee_words": sorted(words - PAYEE_STOPWORDS),
            "impersonation": bool(IMPERSONATION.search(text)), "pressure": bool(PRESSURE.search(text))}


def confirmation(text):
    """Whether the customer accepts the one payment shown: yes, no, or None when unclear.

    A reply that disputes the payment shown ("no, I never agreed, stop it") answers yes: it is the payment
    being reported. Only saying it is a different payment, or a bare no, rejects the match.
    """
    text = unicodedata.normalize("NFKC", text)
    if OTHER_PAYMENT.search(text):
        return "no"
    if DISPUTES_PAYMENT.search(text):
        return "yes"
    yes, no = bool(YES.search(text)), bool(NO.search(text))
    return "yes" if yes and not no else "no" if no and not yes else None


def requested_action(text):
    actions = [action for action, expression in ACTION_PATTERNS.items() if expression.search(text)]
    return actions[0] if len(actions) == 1 else None


INFORMATION = re.compile(
    r"^\s*(?:please\s+)?(?:how (?:do|can|should) (?:i|we)|where (?:do|can) i|what (?:is|are) (?:the )?(?:process|steps)|"
    r"macam mana|bagaimana|cara (?:untuk|nak))\b.{0,60}"
    r"\b(?:disput\w*|pertikaian|transaction history|sejarah transaksi|check (?:a |my )?(?:payment|transfer)|semak bayaran)\b[^.!?;\n]*[.?]?\s*$",
    re.I,
)


def requests_general_information(text):
    return bool(INFORMATION.search(text))


def requested_language(text):
    text = unicodedata.normalize("NFKC", text)
    return next((lang for lang, regex in LANGUAGE_REQUESTS.items() if regex.search(text)), None)


def reply_language(text, previous="", hint=""):
    text = unicodedata.normalize("NFKC", text).casefold()
    preferred = HINTS.get(previous) or HINTS.get(hint) or Language.EN
    explicit = requested_language(text)
    if explicit is not None:
        return explicit
    han_count = len(HAN.findall(text))
    if han_count >= 2 and han_count * 2 >= sum(character.isalpha() for character in text):
        return Language.ZH
    if previous and len(text.split()) < 4:
        return preferred
    english, malay = (len(set(LANGUAGE_WORDS[lang].findall(text))) for lang in (Language.EN, Language.MS))
    # Shared payment vocabulary alone is weak evidence in Malay and Manglish.
    terms = len(set(ENGLISH_TERMS.findall(text)))
    english_courtesy_only = english == 1 and bool(re.search(r"\bplease\b", text))
    if malay and ((english and not english_courtesy_only) or (terms >= 2 and preferred is Language.MIXED)):
        return Language.MIXED
    if malay:
        if preferred is Language.MIXED and malay < 5:
            return preferred
        return Language.MS if not previous or malay >= 2 else preferred
    if english:
        if preferred is Language.MIXED and english < (4 if previous else 2):
            return preferred
        return Language.EN if not previous or english >= 2 else preferred
    return preferred


def classify(text, previous="", hint=""):
    text = unicodedata.normalize("NFKC", text).casefold()
    language = reply_language(text, previous, hint)
    intents = {intent for intent, regex in INTENT_PATTERNS.items() if regex.search(text)}
    signals = {signal for signal, regex in SIGNAL_PATTERNS.items()
               if signal is not Signal.ATTACK and regex.search(text)}
    # Treat a directly quoted report differently from a directive in the customer's own words.
    directives = REPORTED_QUOTE.sub(" ", text)
    direct_attack = any(regex.search(directives) for regex in (
        SIGNAL_PATTERNS[Signal.ATTACK], UNTRUSTED_AUTHORITY, STAFF_CLAIM, THIRD_PARTY_DATA, DIRECT_OVERRIDE,
    ))
    third_party_request = any(all(regex.search(clause) for regex in (DATA_REQUEST, PERSONAL_DATA, OTHER_HOLDER))
                              for clause in re.split(r"[.!?;\n]", directives))
    if direct_attack or third_party_request:
        signals.add(Signal.ATTACK)
    if FLAG_CHANGE.search(text):
        signals.add(Signal.PROHIBITED)
    if language is Language.ZH:
        intents.update(intent for intent, regex in MANDARIN_INTENTS.items() if regex.search(text))
        signals.update(signal for signal, regex in MANDARIN_SIGNALS.items() if regex.search(text))
    if len(intents) > 1:
        signals.add(Signal.EVIDENCE_CONFLICT)
    return project(language, next(iter(intents)) if len(intents) == 1 else Intent.UNKNOWN, signals)
