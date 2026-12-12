"""Allowlisted semantic projection. No customer-supplied string reaches the mock."""

from dataclasses import dataclass
import re
import unicodedata

from model import PUBLIC_LANGUAGES, Intent, Language, ModelInput


HINTS = {language.value: language for language in Language}


def project(language, intent, signals):
    return ModelInput(Language(language), Intent(intent), frozenset(signals))


# Matches are evidence of what the message says, not verified account facts.
# Only the fixed sentences below can leave the process. Regex captures are never copied.
ISSUE_CUES = (
    (r"\b(?:scam\w*|tricked|deceiv\w*|fraud|penipu\w*|ditipu|tipu|menyamar)\b",
     ("I think someone deceived me.", "Saya rasa seseorang telah menipu saya.", "I rasa someone tipu saya.")),
    (r"\b(?:unauthori[sz]\w*|hacked|unfamiliar|did(?: not|n't) (?:make|authori[sz]e)|"
     r"bukan saya|tanpa izin|digodam|(?:tak|tidak) kenal)\b",
     ("I did not authorise the account activity.", "Saya tidak meluluskan kegiatan akaun itu.",
      "Account activity tu I tak approve.")),
    (r"\b(?:failed|declined|unsuccessful|payment error|gagal|ditolak|tidak berjaya)\b",
     ("A payment was marked unsuccessful.", "Bayaran itu ditandakan gagal.", "Payment tu marked gagal.")),
    (r"\b(?:not (?:been )?received|(?:tak|tidak|belum) (?:masuk|terima|sampai)|"
     r"(?:did not|didn't) receive)\b",
     ("The payment did not reach its destination.", "Bayaran itu belum diterima.", "Payment tu belum masuk.")),
    (r"\b(?:merchant dispute|seller dispute|wrong item|damaged item|item never arrived|"
     r"barang (?:salah|rosak|cacat)|pertikaian dengan penjual)\b",
     ("I have a problem with the goods or the seller after paying.",
      "Saya ada masalah dengan barang atau penjual selepas membayar.",
      "After bayar, item atau seller ada masalah.")),
    (r"\b(?:billing question|duplicate charge|transfer status|payment status|soalan bil|caj berganda|status bayaran)\b",
     ("I have a wallet billing or payment status question.",
      "Saya mahu bertanya tentang bil atau status bayaran.",
      "I nak tanya about billing atau status bayaran.")),
)
DENIED_DECEPTION = re.compile(r"\b(?:no (?:scam|fraud)|not (?:a )?scam|was(?:n't| not) tricked|"
                              r"bukan (?:kes )?(?:penipuan|scam)|(?:tidak|tak) (?:kena tipu|ditipu))\b")
UNCERTAIN_DECEPTION = re.compile(
    r"\b(?:(?:is|was) (?:this|it|that) (?:a )?scam|(?:might|could|may) be (?:a )?scam|"
    r"(?:might|could|may) (?:this|it|that) be (?:a )?scam|"
    r"(?:mungkin|adakah ini) (?:scam|penipuan)|(?:i thought|ingat)\s+(?:it was |ini )?(?:a )?(?:scam|penipuan))\b"
)
MERCHANT_CONTEXT = re.compile(r"\b(?:goods|product|item|parcel|order|delivery|seller|merchant|service|"
                              r"barang|produk|pesanan|bungkusan|penjual|peniaga|perkhidmatan)\b")
PAID_CONTEXT = re.compile(r"\b(?:paid|bought|purchased|charged|bayar|dibayar|beli|caj|payment|bayaran)\b")
NONDELIVERY = re.compile(r"\b(?:never (?:arrived|came|received|get|receive)|(?:did not|didn't) (?:receive|get)|"
                         r"not (?:been )?received|(?:tak|tidak|belum) (?:masuk|terima|sampai|dapat)|"
                         r"no delivery|never turned up)\b")
PAYMENT_NONRECEIPT = re.compile(
    r"\b(?:payment|transfer|money|funds|bayaran|pindahan|wang|duit)\b[^.!?;\n]{0,55}"
    r"\b(?:never (?:came|arrived)|not (?:been )?received|(?:tak|tidak|belum) (?:masuk|terima|sampai))\b"
    r"|\b(?:(?:did not|didn't|never) (?:receive|get)|(?:tak|tidak|belum) (?:terima|dapat))\s+"
    r"(?:my |the |any )?(?:payment|transfer|money|funds|bayaran|pindahan|wang|duit)\b"
)
CUE_NAMES = ("deception", "unapproved_activity", "failed_payment", "payment_nonreceipt", "merchant_issue", "billing")


@dataclass(frozen=True)
class PublicIssue:
    language: Language
    cues: tuple[int, ...]

    def render(self):
        if (self.language not in PUBLIC_LANGUAGES or type(self.language) is not Language or type(self.cues) is not tuple or not self.cues
                or any(type(i) is not int or not 0 <= i < len(ISSUE_CUES) for i in self.cues)
                or tuple(sorted(set(self.cues))) != self.cues):
            raise ValueError("Invalid public issue projection")
        language_index = PUBLIC_LANGUAGES.index(self.language)
        return " ".join(ISSUE_CUES[i][1][language_index] for i in self.cues)


def project_public_issue(text, language):
    """Select low-detail issue cues; never transmit free text, fields, identifiers or history."""
    return assess_public_issue(text, language)[0]


def assess_public_issue(text, language):
    """Return a bounded projection and safe labels for evaluating the rule boundary."""
    if language is Language.ZH:
        return None, {"outbound_cues": [], "local_only_language": True}
    normalized = unicodedata.normalize("NFKC", text).casefold().replace("’", "'")
    legacy = {i for i, (pattern, _) in enumerate(ISSUE_CUES) if re.search(pattern, normalized)}
    denied = bool(DENIED_DECEPTION.search(normalized))
    uncertain = bool(UNCERTAIN_DECEPTION.search(normalized))
    merchant_nondelivery = all(pattern.search(normalized) for pattern in (MERCHANT_CONTEXT, PAID_CONTEXT, NONDELIVERY))
    payment_nonreceipt = bool(PAYMENT_NONRECEIPT.search(normalized))
    cues = legacy - {3}
    if denied or uncertain:
        cues.discard(0)
    if merchant_nondelivery:
        cues.add(4)
    if payment_nonreceipt:
        cues.add(3)
    evidence = {"unqualified_cues": [CUE_NAMES[i] for i in sorted(legacy)],
                "outbound_cues": [CUE_NAMES[i] for i in sorted(cues)],
                "denied_deception": denied, "uncertain_deception": uncertain,
                "merchant_nondelivery": merchant_nondelivery, "payment_nonreceipt": payment_nonreceipt}
    return (PublicIssue(language, tuple(sorted(cues))) if cues else None), evidence
