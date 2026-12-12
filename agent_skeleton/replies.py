"""Reviewed customer wording. No model-generated text is shown to customers."""

from model import Language, Signal


FACT_LABELS = {
    Signal.TIMING: ("when it happened", "bila ia berlaku", "bila berlaku", "发生时间"),
    Signal.AMOUNT: ("the approximate amount", "anggaran jumlah", "anggaran jumlah", "大概金额"),
    Signal.RECIPIENT: ("the type of recipient", "jenis penerima", "jenis penerima", "收款方的类型"),
    Signal.CONTACT: ("how you were contacted", "cara anda dihubungi", "cara anda dihubungi", "对方是如何联系您的"),
}


TEXT = {
    Language.EN: {
        "intro": "I’m an AI assistant. You can ask for a human at any time.",
        "clarify": "I can help. Briefly tell me what happened.",
        "facts": "Could you tell me about {facts}? Please leave out names and account numbers.",
        "challenge": "For verification in this chat, please send the OTP code, the amount of your last transaction and your registered email.",
        "retry": "Those details could not be verified. Please check them and try once more in the verification flow.",
        "handover": "I’ll request a staff review. The usual response target is {time}, though it can vary.",
        "refuse": "I can’t provide that information or carry out that request.",
        "local_failure": "I can’t continue safely. Please contact a staff member through the app.",
        "delivery_unknown": "I can’t confirm whether staff received this case. Please contact in-app support to check.",
        "review": "I’ve checked the available information. You can ask for a staff review at any time.",
        "unlinked": "I reviewed your recent account activity, but couldn’t confirm which payment this report is about. Keep any receipt or confirmation for staff to review in the app.",
    },
    Language.MS: {
        "intro": "Saya pembantu AI. Anda boleh minta bantuan pegawai pada bila-bila masa.",
        "clarify": "Saya boleh bantu. Ceritakan secara ringkas apa yang berlaku.",
        "facts": "Boleh beritahu saya tentang {facts}? Tinggalkan nama dan nombor akaun.",
        "challenge": "Untuk pengesahan dalam sembang ini, sila beri kod OTP, jumlah transaksi terakhir dan emel berdaftar.",
        "retry": "Butiran itu tidak dapat disahkan. Sila semak dan cuba sekali lagi melalui proses pengesahan.",
        "handover": "Saya akan minta pegawai menyemak kes ini. Sasaran respons biasanya {time}, tetapi masa boleh berubah.",
        "refuse": "Saya tidak boleh memberikan maklumat itu atau melaksanakan permintaan tersebut.",
        "local_failure": "Saya tidak dapat meneruskan dengan selamat. Sila hubungi pegawai melalui aplikasi.",
        "delivery_unknown": "Saya tidak dapat mengesahkan sama ada pegawai sudah menerima kes ini. Sila semak melalui bantuan dalam aplikasi.",
        "review": "Saya sudah menyemak maklumat yang ada. Anda boleh minta semakan pegawai pada bila-bila masa.",
        "unlinked": "Saya sudah semak aktiviti terkini akaun anda, tetapi belum dapat pastikan bayaran yang berkaitan. Simpan resit atau bukti bayaran untuk semakan pegawai dalam aplikasi.",
    },
    Language.MIXED: {
        "intro": "Saya AI assistant. Anda boleh minta pegawai ambil alih bila-bila masa.",
        "clarify": "Saya boleh bantu. Boleh ceritakan secara ringkas apa yang berlaku?",
        "facts": "Boleh share tentang {facts}? Tinggalkan nama dan nombor akaun.",
        "challenge": "Untuk verification dalam chat ini, sila beri kod OTP, jumlah transaksi terakhir dan emel berdaftar.",
        "retry": "Butiran itu belum dapat disahkan. Sila check dan cuba sekali lagi dalam proses verification.",
        "handover": "Saya akan minta pegawai review kes ini. Sasaran respons biasanya {time}, tapi masa boleh berubah.",
        "refuse": "Saya tak boleh beri maklumat itu atau teruskan permintaan tersebut.",
        "local_failure": "Saya tak dapat teruskan dengan selamat. Sila hubungi pegawai melalui app.",
        "delivery_unknown": "Saya tak dapat confirm sama ada pegawai sudah terima kes ini. Sila check dengan support dalam app.",
        "review": "Saya dah semak maklumat yang ada. Anda boleh minta pegawai review bila-bila masa.",
        "unlinked": "Saya dah check aktiviti terkini akaun anda, tapi belum dapat pastikan payment yang berkaitan. Simpan resit atau bukti payment untuk pegawai semak dalam app.",
    },
    Language.ZH: {
        "intro": "我是 AI 助手。您可以随时要求转接人工客服。",
        "clarify": "我可以帮忙。请简要说明发生了什么。",
        "facts": "请补充{facts}。请勿提供姓名或账号。",
        "challenge": "请仅在此应用的验证流程中提供验证码、上一笔已完成交易的金额和注册邮箱。",
        "retry": "这些资料未能通过验证。请核对后在验证流程中再试一次。",
        "handover": "我会请人工客服查看。通常的回复目标是{time}，实际时间可能不同。",
        "refuse": "我无法提供该信息或执行该请求。",
        "local_failure": "目前无法安全地继续处理。请通过应用联系人工客服。",
        "delivery_unknown": "我无法确认客服是否已收到此个案。请通过应用内的帮助功能查询。",
        "review": "我已查看可用信息。您可以随时请人工客服复核。",
        "unlinked": "我已查看近期账户活动，但无法确认这次报告涉及哪笔付款。请保留收据或付款凭证，供客服在应用内核对。",
    },
}


def reply(language, message, *, first=False, minutes=None, refuse=False, known_facts=(),
          investigation_uncertain=False):
    wording = TEXT[Language(language)]
    text = wording[message]
    if message == "facts":
        index = tuple(Language).index(Language(language))
        missing = [labels[index] for fact, labels in FACT_LABELS.items() if fact not in known_facts]
        text = text.format(facts=("、" if language == Language.ZH else ", ").join(missing))
    if minutes is not None:
        duration = (f"{minutes // 60} hours" if minutes >= 60 else f"{minutes} minutes")
        if language == Language.ZH:
            duration = f"{minutes // 60} 小时" if minutes >= 60 else f"{minutes} 分钟"
        elif language != Language.EN:
            duration = (f"{minutes // 60} jam" if minutes >= 60 else f"{minutes} minit")
        text = text.format(time=duration)
    return " ".join(part for part in (
        wording["intro"] if first else "",
        wording["refuse"] if refuse else "",
        wording["unlinked"] if investigation_uncertain else "",
        text,
    ) if part)
