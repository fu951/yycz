"""实名认证工具：身份证号校验（GB 11643-1999）、真实姓名校验、脱敏显示。"""
import re

# 18 位身份证校验权重与前 17 位加权和对应的校验码表
_ID_WEIGHTS = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
_ID_CHECK_CHARS = "10X98765432"

_NAME_PATTERN = re.compile(r"^[\u4e00-\u9fa5A-Za-z·.]+$")


def validate_real_name(name: str) -> str:
    """校验真实姓名，返回规范化字符串；不合法抛出 ValueError（中文提示）。"""
    name = (name or "").strip()
    if not (2 <= len(name) <= 64):
        raise ValueError("真实姓名长度应为 2-64 个字符")
    if not _NAME_PATTERN.fullmatch(name):
        raise ValueError("真实姓名仅支持中文、字母与间隔符")
    return name


def validate_id_card(no: str) -> str:
    """校验身份证号（15 位旧版 / 18 位新版含校验位），返回规范化字符串；不合法抛出 ValueError（中文提示）。"""
    no = (no or "").strip().upper()
    if len(no) == 15:
        if not no.isdigit():
            raise ValueError("身份证号格式不正确")
        return no
    if len(no) != 18:
        raise ValueError("身份证号应为 15 位或 18 位")
    if not no[:17].isdigit() or no[17] not in "0123456789X":
        raise ValueError("身份证号格式不正确")
    total = sum(int(no[i]) * _ID_WEIGHTS[i] for i in range(17))
    if no[17] != _ID_CHECK_CHARS[total % 11]:
        raise ValueError("身份证号校验不通过，请核对后重试")
    return no


def mask_id_card(no: str | None) -> str | None:
    """身份证号脱敏：保留首 6 位与末 4 位，中间以 * 代替。"""
    if not no:
        return None
    no = no.strip().upper()
    if len(no) == 18:
        return no[:6] + "********" + no[-4:]
    if len(no) == 15:
        return no[:3] + "********" + no[-2:]
    return no
