"""Shared local checks for handoffs and previews. Never return the matched value."""

import re
import unicodedata
from urllib.parse import unquote


CREDENTIALS = (
    ("auth_header", re.compile(r"(?i)(?:\bbearer\s+\S{4,}|\b(?:cookie|set-cookie)\s*:\s*\S+)")),
    ("access_key", re.compile(r"\b(?:gh[pousr]_|github_pat_|xox[baprs]-|sk-(?:proj-)?)[\w-]{12,}")),
    ("uri_login", re.compile(r"(?i)\b[a-z][a-z0-9+.-]*://[^/\s:@]+:[^/\s@]+@")),
    (
        "key_assignment",
        re.compile(
            r"""(?ix)(?:api[_-]?key|secret|password|passwd|token|cookie|authorization|"""
            r"""signature|session[_-]?id|口令|密码|密钥|令牌|验证码)['"]?\s*[:=]\s*['"]?[^\s'"]+"""
        ),
    ),
    ("key_block", re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC |DSA )?PRIVATE KEY-----")),
    ("signed_link", re.compile(r"(?i)[?&](?:sig|key|auth|credential|x-amz-credential|code)=[^&\s]+")),
    ("session", re.compile(r"\beyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]{6,}")),
)
PERSONAL = (
    ("mail", re.compile(r"(?i)[a-z0-9._%+-]{1,64}@[a-z0-9.-]{1,253}\.[a-z]{2,}")),
    ("phone", re.compile(r"(?<!\d)(?:\+?86[ -]?)?1[3-9]\d[ -]?\d{4}[ -]?\d{4}(?!\d)")),
    (
        "identity",
        re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)|(?:身份证|手机号|银行卡号|护照号)\s*[:=]?\s*\w{4,}"),
    ),
    (
        "network",
        re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])|\bssh://|[\w.-]{1,64}@[\w.-]{1,253}:"),
    ),
    (
        "private_path",
        re.compile(
            r"(?i)(?:/(?:Users|home|private/var|root)/|[a-z]:\\+Users\\+|~/|\.agent-context/private/|"
            r"file://|(?:^|[/\\])\.(?:ssh|aws|gnupg)[/\\]|(?:^|[/\\])(?:auth\.json|\.env)(?:$|[.\s]))"
        ),
    ),
    (
        "personal_record",
        re.compile(
            r"(?i)(?:姓名|住址|家庭地址|收件人|姓名拼音|身份证号|账号|工资|薪资|病历号|开户行|证件号|full[ _-]?name|home[ _-]?address|account[ _-]?number)\s*[:=]\s*\S+"
        ),
    ),
    (
        "control",
        re.compile(r"[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f\u0085\u200b-\u200f\u2028-\u202e\u2066-\u2069]"),
    ),
)


def risk(text):
    """Screen plain and URL-encoded values after normalizing common Unicode variants."""
    value = unicodedata.normalize("NFKC", text)
    for candidate in (
        (value, unicodedata.normalize("NFKC", unquote(value))) if "%" in value else (value,)
    ):
        for category, pattern in CREDENTIALS + PERSONAL:
            if pattern.search(candidate):
                return category
    return None
