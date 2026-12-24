import logging, unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path
import requests
import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).parent
st.set_page_config(page_title="Cây thư Giáng sinh", page_icon="🎄", layout="wide")
st.markdown("""<style>
header,footer,#MainMenu{display:none!important}
.stApp{background:#1b1f4b}
.block-container{padding:0!important;max-width:100%!important}
iframe{display:block;height:100vh!important;height:100dvh!important}
</style>""", unsafe_allow_html=True)


def norm(text, strip_accents=False):
    text = " ".join(unicodedata.normalize("NFC", text).casefold().split())
    if strip_accents:
        text = unicodedata.normalize("NFD", text.replace("đ", "d"))
        text = "".join(c for c in text if not unicodedata.combining(c))
    return text


# Giờ Việt Nam: trước mốc này chỉ gửi, từ mốc này chỉ đọc
OPEN_AT = datetime(2026, 12, 24, 17, 30, tzinfo=timezone(timedelta(hours=7)))
MAX_LENGTH = 2000  # khớp với ràng buộc trong supabase.sql

NAMES = [n.strip() for n in (ROOT / "names.txt").read_text(encoding="utf-8").splitlines() if n.strip()]


def find(name):
    # Khớp có dấu trước; không dấu chỉ nhận khi đúng một người khớp
    for plain in (False, True):
        hits = [n for n in NAMES if norm(n, plain) == norm(name, plain)]
        if len(hits) == 1:
            return hits[0]
    return None


def database(method, **kwargs):
    key = st.secrets["SUPABASE_KEY"]
    url = st.secrets["SUPABASE_URL"].rstrip("/") + "/rest/v1/letters"
    headers = {"apikey": key, "Prefer": "return=minimal"}
    if key.startswith("eyJ"):  # khoá service_role kiểu cũ
        headers["Authorization"] = f"Bearer {key}"
    return requests.request(method, url, headers=headers, timeout=10, **kwargs)


def is_open():
    return datetime.now(timezone.utc) >= OPEN_AT


def read_letters(name):
    if not is_open():
        return {"error": "Thư sẽ mở lúc 17h30 ngày 24/12. Bạn quay lại sau nhé."}
    to = find(name)
    if not to:
        return {"error": "Không thấy tên này. Bạn nhập đầy đủ họ và tên nhé."}
    res = database("GET", params={"select": "message", "recipient": f"eq.{to}",
                                  "order": "created_at.asc,id.asc"})
    res.raise_for_status()
    letters = [row["message"] for row in res.json()]
    if not letters:
        return {"error": "Chưa có thư nào cho bạn."}
    return {"to": to, "letters": letters}


def send_letter(to, message):
    sent = st.session_state.setdefault("sent", set())
    message = message.strip()
    if is_open():
        return {"error": "Đã hết giờ gửi thư (18h ngày 24/12)."}
    if to not in NAMES:
        return {"error": "Bạn chọn người nhận trong danh sách nhé."}
    if not 0 < len(message) <= MAX_LENGTH:
        return {"error": f"Thư cần có nội dung, tối đa {MAX_LENGTH} ký tự."}
    if to in sent:
        return {"error": f"Bạn đã gửi một lá cho {to} rồi."}
    res = database("POST", json={"recipient": to, "message": message})
    if "mailbox_full" in res.text:
        return {"error": f"Hộp thư của {to} đã đủ 10 lá."}
    res.raise_for_status()
    sent.add(to)
    return {"sent": to}


scene = components.declare_component("noel_tree", path=str(ROOT / "component"))

request = st.session_state.get("scene")  # {"action", "id", ...}
# Mỗi yêu cầu chỉ xử lý một lần, kể cả khi Streamlit chạy lại
if request and request["id"] != st.session_state.get("reply", {}).get("id"):
    try:
        if request["action"] == "send":
            result = send_letter(request["to"], request["message"])
        else:
            result = read_letters(request["name"])
    except (requests.RequestException, KeyError, FileNotFoundError):
        logging.exception("Lỗi Supabase")
        result = {"error": "Bưu điện đang trục trặc, bạn thử lại sau nhé."}
    st.session_state["reply"] = {"id": request["id"], "action": request["action"], **result}

# Chỉ gửi xuống trình duyệt đúng thư của tên được hỏi
scene(reply=st.session_state.get("reply"), names=NAMES, closed=is_open(),
      max_length=MAX_LENGTH, key="scene", default=None)
