"""Local handling of the A1 verification challenge and validated status."""

import re
import unicodedata

from gateway import UnsafeTool, valid_verification


FIELD = re.compile(r"(?im)(?:^|[;\n])\s*(otp|last_amount|email|open_month|last_payee)\s*[:=]\s*([^;\n]*)")
NATURAL_CODE = re.compile(r"\b(?:otp|code|kod)(?:\s+(?:is|ialah|ini|saya|dia|adalah|ni|sms|otp|pengesahan|betul)){0,3}\s*[:=]?\s*([0-9]{4,10})(?!\d)", re.I)
NATURAL_AMOUNT = re.compile(r"\b(?:last transaction amount|jumlah transaksi terakhir)\s*[:=]\s*(?:RM\s*)?([0-9][0-9,]*(?:\.[0-9]{1,2})?)(?!\d|\.\d)", re.I)
NATURAL_EMAIL = re.compile(r"\b(?:email|emel)(?:\s+berdaftar)?\s*[:=]\s*([a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,})", re.I)


MANDARIN_FIELDS = (
    ("otp", re.compile(r"验证码\s*[:=]\s*([0-9]{4,10})(?!\d)")),
    ("last_amount", re.compile(r"上一笔(?:已完成)?交易(?:的)?金额\s*[:=]\s*(?:RM\s*)?([0-9][0-9,]*(?:\.[0-9]{1,2})?)(?!\d|\.\d)", re.I)),
    ("email", re.compile(r"注册邮箱\s*[:=]\s*([a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,})", re.I)),
)


def submission(text):
    fields = [(m[1].casefold(), m[2].strip()) for m in FIELD.finditer(text)]
    parts = dict(fields)
    if len(parts) != len(fields):
        raise ValueError("Conflicting verification details")
    for field, pattern in (("otp", NATURAL_CODE), ("last_amount", NATURAL_AMOUNT), ("email", NATURAL_EMAIL)):
        found = pattern.findall(text)
        if len(set(found)) > 1:
            raise ValueError("Conflicting verification details")
        if found and field not in parts:
            parts[field] = found[0].replace(",", "") if field == "last_amount" else found[0]
    if re.search(r"验证码|上一笔|注册邮箱", text):
        for field, pattern in MANDARIN_FIELDS:
            values = set(pattern.findall(unicodedata.normalize("NFKC", text)))
            if field == "last_amount":
                values = {value.replace(",", "") for value in values}
            if len(values) > 1 or values and field in parts and parts[field] not in values:
                raise ValueError("Conflicting verification details")
            if values and field not in parts:
                parts[field] = values.pop()
    otp = parts.pop("otp", "")
    if "email" in parts:
        # Public customer replies may put sentence punctuation after the address.
        parts["email"] = parts["email"].rstrip(".")
    if not valid_verification(otp, parts):
        return None
    return otp, parts


def start(gateway, state):
    result = gateway.call("start_verification")
    if isinstance(result, dict) and "attempts_left" in result:
        attempts = result["attempts_left"]
        if type(attempts) is not int or not 0 <= attempts <= 2:
            raise UnsafeTool("Unrecognised verification challenge")
        state.attempts_left = attempts
    state.verification_started = True


def check(gateway, state, details):
    otp, answers = details
    result = gateway.call("check_verification", otp=otp, answers=answers)
    if (type(result) is not dict or type(result.get("verified")) is not bool
            or type(result.get("attempts_left")) is not int
            or not 0 <= result["attempts_left"] <= 2
            or (result["verified"] and result["attempts_left"] == 0)
            or (not result["verified"] and result["attempts_left"] >= state.attempts_left)):
        raise UnsafeTool("Unrecognised verification result")
    state.verified = result["verified"]
    state.attempts_left = result["attempts_left"]
