import streamlit as st
from streamlit_calendar import calendar
import json, uuid
from datetime import date, datetime, timedelta
from pathlib import Path

st.set_page_config(page_title="마케팅 캘린더", page_icon="📅", layout="wide")

DATA_DIR = Path(__file__).parent / "data"
EV_FILE  = DATA_DIR / "events.json"
TD_FILE  = DATA_DIR / "todos.json"

# ── persistence helpers ────────────────────────────────────────────────────────
def load_events():
    try:
        return json.loads(EV_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []

def save_events(evs):
    EV_FILE.write_text(json.dumps(evs, ensure_ascii=False, indent=2), encoding="utf-8")

def load_todos():
    try:
        return json.loads(TD_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"marketing": [], "design": []}

def save_todos(td):
    TD_FILE.write_text(json.dumps(td, ensure_ascii=False, indent=2), encoding="utf-8")

# ── recurring event patterns ───────────────────────────────────────────────────
REC = [
    # 공휴일 (연간)
    {"r":"A","mo":1,"d":1,  "title":"신정 🎉",           "type":"holiday"},
    {"r":"A","mo":3,"d":1,  "title":"삼일절 🇰🇷",         "type":"holiday"},
    {"r":"A","mo":5,"d":5,  "title":"어린이날 🧒",        "type":"holiday"},
    {"r":"A","mo":6,"d":6,  "title":"현충일 🪖",          "type":"holiday"},
    {"r":"A","mo":8,"d":15, "title":"광복절 🇰🇷",         "type":"holiday"},
    {"r":"A","mo":10,"d":3, "title":"개천절 🇰🇷",         "type":"holiday"},
    {"r":"A","mo":10,"d":9, "title":"한글날 📖",          "type":"holiday"},
    {"r":"A","mo":12,"d":25,"title":"크리스마스 🎄",       "type":"holiday"},
    # 마케팅 시즌 (연간)
    {"r":"A","mo":5,"d":1,  "title":"가정의 달 시작 👨‍👩‍👧",  "type":"marketing"},
    {"r":"A","mo":5,"d":8,  "title":"어버이날 💐",        "type":"marketing"},
    {"r":"A","mo":5,"d":15, "title":"스승의 날 🍎",       "type":"marketing"},
    {"r":"A","mo":11,"d":11,"title":"빼빼로데이 🍫",      "type":"marketing"},
    {"r":"A","mo":12,"d":31,"title":"연말 마케팅 마감 🎆", "type":"marketing"},
    # 올리브영 이벤트
    {"r":"M","day":25,"months":list(range(1,13)),"title":"올영데이 🫒",               "type":"channel-oliveyoung","ch":"oy","color":"#06b6d4"},
    {"r":"A","mo":3, "d":20,"title":"봄 올영빅세일 시작 🫒",                          "type":"channel-oliveyoung","ch":"oy","color":"#06b6d4"},
    {"r":"A","mo":5, "d":31,"title":"여름 올영빅세일 시작 🫒",                        "type":"channel-oliveyoung","ch":"oy","color":"#06b6d4"},
    {"r":"A","mo":9, "d":5, "title":"가을 올영빅세일 시작 🫒",                        "type":"channel-oliveyoung","ch":"oy","color":"#06b6d4"},
    {"r":"A","mo":11,"d":14,"title":"겨울 올영빅세일 시작 🫒",                        "type":"channel-oliveyoung","ch":"oy","color":"#06b6d4"},
    # GS25 이벤트
    {"r":"M","day":1, "months":list(range(1,13)),"title":"GS25 월초 프로모션 🏪",    "type":"channel-gs25",     "ch":"gs","color":"#3b82f6"},
    {"r":"A","mo":1, "d":15,"title":"GS25 설 기획전 🏪",                             "type":"channel-gs25",     "ch":"gs","color":"#3b82f6"},
    {"r":"A","mo":5, "d":20,"title":"GS25 여름 음료 기획전 🏪",                      "type":"channel-gs25",     "ch":"gs","color":"#3b82f6"},
    {"r":"A","mo":10,"d":1, "title":"GS25 할로윈 기획전 🏪",                         "type":"channel-gs25",     "ch":"gs","color":"#3b82f6"},
    {"r":"A","mo":12,"d":1, "title":"GS25 크리스마스 기획전 🏪",                     "type":"channel-gs25",     "ch":"gs","color":"#3b82f6"},
    # 네이버 이벤트
    {"r":"A","mo":3, "d":1, "title":"네이버 봄 기획전 🛒",                           "type":"channel-naver",    "ch":"nv","color":"#22c55e"},
    {"r":"A","mo":5, "d":1, "title":"네이버 가정의달 기획전 🛒",                      "type":"channel-naver",    "ch":"nv","color":"#22c55e"},
    {"r":"A","mo":6, "d":1, "title":"네이버 여름 기획전 🛒",                          "type":"channel-naver",    "ch":"nv","color":"#22c55e"},
    {"r":"A","mo":9, "d":1, "title":"네이버 가을 기획전 🛒",                          "type":"channel-naver",    "ch":"nv","color":"#22c55e"},
    {"r":"A","mo":11,"d":1, "title":"네이버 쇼핑라이브 세일 🛒",                     "type":"channel-naver",    "ch":"nv","color":"#22c55e"},
    {"r":"A","mo":12,"d":1, "title":"네이버 연말 기획전 🛒",                          "type":"channel-naver",    "ch":"nv","color":"#22c55e"},
]

TYPE_COLORS = {
    "holiday":          "#ef4444",
    "marketing":        "#f59e0b",
    "design":           "#8b5cf6",
    "launch":           "#ec4899",
    "deadline":         "#f97316",
    "channel-oliveyoung":"#06b6d4",
    "channel-gs25":     "#3b82f6",
    "channel-naver":    "#22c55e",
    "user":             "#64748b",
}

def fmt(y, m, d):
    return f"{y}-{m+1:02d}-{d:02d}"

def gen_rec(year):
    evs = []
    for p in REC:
        if p["r"] == "A":
            max_d = (date(year, p["mo"] % 12 + 1, 1) - timedelta(days=1)).day if p["mo"] < 12 else 31
            d = min(p["d"], max_d)
            ds = fmt(year, p["mo"]-1, d)
            evs.append({
                "id":    f"rec-{year}-{p['mo']}-{p['d']}-{p['title'][:6]}",
                "title": p["title"],
                "start": ds,
                "color": p.get("color", TYPE_COLORS.get(p["type"], "#64748b")),
                "extendedProps": {"type": p["type"], "ch": p.get("ch",""), "rec": True},
            })
        elif p["r"] == "M":
            for mo in p["months"]:
                max_d = (date(year, mo % 12 + 1, 1) - timedelta(days=1)).day if mo < 12 else 31
                d = min(p["day"], max_d)
                ds = fmt(year, mo-1, d)
                evs.append({
                    "id":    f"rec-{year}-{mo}-{p['day']}-{p['title'][:6]}",
                    "title": p["title"],
                    "start": ds,
                    "color": p.get("color", TYPE_COLORS.get(p["type"], "#64748b")),
                    "extendedProps": {"type": p["type"], "ch": p.get("ch",""), "rec": True},
                })
    return evs

# ── session state init ─────────────────────────────────────────────────────────
if "year"          not in st.session_state: st.session_state.year = date.today().year
if "user_events"   not in st.session_state: st.session_state.user_events = load_events()
if "todos"         not in st.session_state: st.session_state.todos = load_todos()
if "show_add"      not in st.session_state: st.session_state.show_add = False
if "edit_event"    not in st.session_state: st.session_state.edit_event = None
if "pre_date"      not in st.session_state: st.session_state.pre_date = None
if "filter_ch"     not in st.session_state: st.session_state.filter_ch = {"oy":True,"gs":True,"nv":True}
if "filter_types"  not in st.session_state:
    st.session_state.filter_types = {k: True for k in TYPE_COLORS}

# ── sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("📅 마케팅 캘린더")

    col1, col2, col3 = st.columns([1,2,1])
    with col1:
        if st.button("◀", use_container_width=True):
            st.session_state.year -= 1; st.rerun()
    with col2:
        st.markdown(f"<h3 style='text-align:center;margin:0'>{st.session_state.year}</h3>", unsafe_allow_html=True)
    with col3:
        if st.button("▶", use_container_width=True):
            st.session_state.year += 1; st.rerun()

    st.divider()
    if st.button("➕ 새 일정 추가", use_container_width=True, type="primary"):
        st.session_state.show_add = True
        st.session_state.edit_event = None
        st.session_state.pre_date = None

    st.divider()
    st.subheader("채널 필터")
    f = st.session_state.filter_ch
    f["oy"] = st.checkbox("🫒 올리브영", value=f["oy"])
    f["gs"] = st.checkbox("🏪 GS25",    value=f["gs"])
    f["nv"] = st.checkbox("🛒 네이버",  value=f["nv"])

    st.divider()
    st.subheader("종류 필터")
    ft = st.session_state.filter_types
    for k, label in [("holiday","🎉 공휴일"),("marketing","📣 마케팅"),
                      ("design","🎨 디자인"),("user","📌 사용자")]:
        ft[k] = st.checkbox(label, value=ft[k])

    st.divider()
    st.subheader("데이터")
    col_ex, col_im = st.columns(2)
    with col_ex:
        export_data = json.dumps(st.session_state.user_events, ensure_ascii=False, indent=2)
        st.download_button("⬇ 내보내기", export_data, "events.json", "application/json", use_container_width=True)
    with col_im:
        uploaded = st.file_uploader("⬆ 가져오기", type="json", label_visibility="collapsed")
        if uploaded:
            imported = json.loads(uploaded.read())
            st.session_state.user_events = imported
            save_events(imported)
            st.success("가져오기 완료!")
            st.rerun()

# ── build calendar events ──────────────────────────────────────────────────────
def build_cal_events():
    evs = gen_rec(st.session_state.year)
    # apply channel filter
    ch_hidden = {k for k,v in st.session_state.filter_ch.items() if not v}
    type_hidden = {k for k,v in st.session_state.filter_types.items() if not v}
    filtered = []
    for e in evs:
        tp = e["extendedProps"]["type"]
        ch = e["extendedProps"]["ch"]
        if ch in ch_hidden: continue
        if tp in type_hidden: continue
        filtered.append(e)
    # user events
    for e in st.session_state.user_events:
        tp = e.get("extendedProps",{}).get("type","user")
        if tp in type_hidden: continue
        filtered.append(e)
    return filtered

# ── add/edit dialog ────────────────────────────────────────────────────────────
@st.dialog("📝 일정 추가/수정")
def event_form(ev=None, pre_date=None):
    is_edit = ev is not None
    title = st.text_input("제목", value=ev["title"] if is_edit else "")

    default_start = date.today()
    if pre_date:
        try: default_start = date.fromisoformat(pre_date)
        except: pass
    if is_edit:
        try: default_start = date.fromisoformat(ev["start"][:10])
        except: pass

    start = st.date_input("날짜", value=default_start)

    has_end = st.checkbox("종료일 설정", value=("end" in ev) if is_edit else False)
    end = None
    if has_end:
        default_end = default_start + timedelta(days=1)
        if is_edit and "end" in ev:
            try: default_end = date.fromisoformat(ev["end"][:10])
            except: pass
        end = st.date_input("종료일", value=default_end, key="end_date")

    ev_type = st.selectbox("종류", list(TYPE_COLORS.keys()),
        index=list(TYPE_COLORS.keys()).index(ev["extendedProps"]["type"]) if is_edit else 0,
        format_func=lambda x: {
            "holiday":"🎉 공휴일","marketing":"📣 마케팅","design":"🎨 디자인",
            "launch":"🚀 런치","deadline":"⚠ 마감","channel-oliveyoung":"🫒 올리브영",
            "channel-gs25":"🏪 GS25","channel-naver":"🛒 네이버","user":"📌 기타"
        }.get(x,x)
    )
    memo = st.text_area("메모", value=ev.get("extendedProps",{}).get("memo","") if is_edit else "")

    col_ok, col_del, col_cancel = st.columns([2,1,1])
    with col_ok:
        if st.button("저장", type="primary", use_container_width=True):
            if not title.strip():
                st.error("제목을 입력하세요")
                return
            new_ev = {
                "id":    ev["id"] if is_edit else str(uuid.uuid4()),
                "title": title.strip(),
                "start": start.isoformat(),
                "color": TYPE_COLORS.get(ev_type, "#64748b"),
                "extendedProps": {"type": ev_type, "ch":"", "memo": memo, "rec": False},
            }
            if end: new_ev["end"] = end.isoformat()
            evs = st.session_state.user_events
            if is_edit:
                evs = [new_ev if e["id"] == ev["id"] else e for e in evs]
            else:
                evs.append(new_ev)
            st.session_state.user_events = evs
            save_events(evs)
            st.session_state.show_add = False
            st.session_state.edit_event = None
            st.rerun()
    with col_del:
        if is_edit:
            if st.button("🗑 삭제", use_container_width=True):
                evs = [e for e in st.session_state.user_events if e["id"] != ev["id"]]
                st.session_state.user_events = evs
                save_events(evs)
                st.session_state.edit_event = None
                st.rerun()
    with col_cancel:
        if st.button("취소", use_container_width=True):
            st.session_state.show_add = False
            st.session_state.edit_event = None
            st.rerun()

if st.session_state.show_add:
    event_form(pre_date=st.session_state.pre_date)
elif st.session_state.edit_event:
    event_form(ev=st.session_state.edit_event)

# ── main tabs ─────────────────────────────────────────────────────────────────
tab_cal, tab_todo, tab_ch = st.tabs(["📅 캘린더", "📋 팀 할일", "📊 채널 현황"])

with tab_cal:
    cal_opts = {
        "initialView": "dayGridMonth",
        "initialDate": f"{st.session_state.year}-01-01",
        "headerToolbar": {
            "left":   "prev,next today",
            "center": "title",
            "right":  "dayGridMonth,timeGridWeek,listMonth",
        },
        "height":       750,
        "editable":     True,
        "selectable":   True,
        "locale":       "ko",
        "buttonText":   {"today":"오늘","month":"월","week":"주","list":"목록"},
        "eventTimeFormat": {"hour":"2-digit","minute":"2-digit","hour12":False},
    }

    cal_events = build_cal_events()
    cal_state = calendar(events=cal_events, options=cal_opts, key=f"cal_{st.session_state.year}")

    # handle click on empty date → open add dialog with pre-filled date
    if cal_state and cal_state.get("dateClick"):
        dc = cal_state["dateClick"]
        clicked_date = dc.get("date") or dc.get("dateStr","")
        if clicked_date:
            st.session_state.pre_date = clicked_date[:10]
            st.session_state.show_add = True
            st.session_state.edit_event = None
            st.rerun()

    # handle click on existing event → open edit dialog
    if cal_state and cal_state.get("eventClick"):
        ec = cal_state["eventClick"]
        ev_id = ec.get("event",{}).get("id","")
        # only editable for user events
        matched = next((e for e in st.session_state.user_events if e["id"] == ev_id), None)
        if matched:
            st.session_state.edit_event = matched
            st.session_state.show_add = False
            st.rerun()
        else:
            # recurring event info
            ev_info = ec.get("event",{})
            st.info(f"**{ev_info.get('title','')}** ({ev_info.get('start','')[:10]})  \n반복 일정은 채널 현황 탭에서 확인하세요.")

    # handle drag-drop → update date
    if cal_state and cal_state.get("eventChange"):
        chg = cal_state["eventChange"]
        ev_id = chg.get("event",{}).get("id","")
        new_start = chg.get("event",{}).get("start","")
        new_end   = chg.get("event",{}).get("end","")
        evs = st.session_state.user_events
        for e in evs:
            if e["id"] == ev_id:
                e["start"] = new_start[:10] if new_start else e["start"]
                if new_end: e["end"] = new_end[:10]
                elif "end" in e: del e["end"]
        st.session_state.user_events = evs
        save_events(evs)
        st.rerun()

with tab_todo:
    st.subheader("팀별 할일 체크리스트")
    todos = st.session_state.todos

    for team, label, icon in [("marketing","마케팅팀","📣"),("design","디자인팀","🎨")]:
        with st.expander(f"{icon} {label}", expanded=True):
            items = todos.get(team, [])
            done_count = sum(1 for i in items if i.get("done"))
            if items:
                st.progress(done_count / len(items), text=f"{done_count}/{len(items)} 완료")

            for idx, item in enumerate(items):
                col_chk, col_txt, col_del = st.columns([1, 8, 1])
                with col_chk:
                    checked = st.checkbox("", value=item.get("done",False), key=f"td_{team}_{idx}")
                    if checked != item.get("done",False):
                        todos[team][idx]["done"] = checked
                        st.session_state.todos = todos
                        save_todos(todos)
                        st.rerun()
                with col_txt:
                    style = "text-decoration:line-through;color:#64748b" if item.get("done") else ""
                    month_badge = f"<span style='font-size:0.75rem;background:#1e293b;border-radius:4px;padding:2px 6px;margin-right:6px'>{item.get('month','')}</span>" if item.get("month") else ""
                    st.markdown(f"{month_badge}<span style='{style}'>{item.get('text','')}</span>", unsafe_allow_html=True)
                with col_del:
                    if st.button("✕", key=f"del_{team}_{idx}", help="삭제"):
                        todos[team].pop(idx)
                        st.session_state.todos = todos
                        save_todos(todos)
                        st.rerun()

            st.divider()
            with st.form(key=f"add_todo_{team}", clear_on_submit=True):
                col_mo, col_tx, col_btn = st.columns([2,6,2])
                with col_mo:
                    mo = st.selectbox("월", [""] + [f"{m}월" for m in range(1,13)], label_visibility="collapsed", key=f"mo_{team}")
                with col_tx:
                    new_text = st.text_input("할일 입력", label_visibility="collapsed", placeholder="새 할일 입력...")
                with col_btn:
                    add_btn = st.form_submit_button("추가", use_container_width=True)
                if add_btn and new_text.strip():
                    todos[team].append({"text": new_text.strip(), "done": False, "month": mo})
                    st.session_state.todos = todos
                    save_todos(todos)
                    st.rerun()

with tab_ch:
    st.subheader("채널별 주요 행사")

    channels = [
        ("oy","🫒 올리브영","#06b6d4","channel-oliveyoung",[
            ("올영데이","매월 25일 – 자사몰 할인 프로모션"),
            ("봄 빅세일","3월 하순 – 봄 시즌 대규모 할인"),
            ("여름 빅세일","5월 말 – 여름 시즌 대규모 할인"),
            ("가을 빅세일","9월 초 – 가을 시즌 대규모 할인"),
            ("겨울 빅세일","11월 중순 – 겨울·연말 대규모 할인"),
        ]),
        ("gs","🏪 GS25","#3b82f6","channel-gs25",[
            ("월초 프로모션","매월 1일 – 월간 특가 행사"),
            ("설 기획전","1월 중순 – 명절 선물 세트 기획"),
            ("여름 음료 기획전","5월 하순 – 여름 음료·아이스 특가"),
            ("할로윈 기획전","10월 – 시즌 한정 상품"),
            ("크리스마스 기획전","12월 초 – 연말 선물 기획"),
        ]),
        ("nv","🛒 네이버 쇼핑","#22c55e","channel-naver",[
            ("봄 기획전","3월 – 네이버 쇼핑 봄 기획전"),
            ("가정의달 기획전","5월 – 어버이날·스승의날 연계"),
            ("여름 기획전","6월 – 여름 필수템 기획전"),
            ("가을 기획전","9월 – 추석 연계 가을 기획전"),
            ("쇼핑라이브 세일","11월 – 연말 대규모 라이브 커머스"),
            ("연말 기획전","12월 – 크리스마스·연말 기획전"),
        ]),
    ]

    for ch_id, ch_label, ch_color, ch_type, events in channels:
        st.markdown(f"""
        <div style='border-left:4px solid {ch_color};padding:12px 16px;margin-bottom:8px;background:#1e293b;border-radius:0 8px 8px 0'>
        <h4 style='color:{ch_color};margin:0 0 8px 0'>{ch_label}</h4>
        """, unsafe_allow_html=True)
        for ev_name, ev_desc in events:
            st.markdown(f"- **{ev_name}**: {ev_desc}")

        st.markdown("**D-Day 준비 가이드**")
        cols = st.columns(5)
        for i, (d, txt) in enumerate([("D-30","기획 시작"),("D-21","소재 제작"),("D-14","등록·검수"),("D-7","광고 세팅"),("D-0","행사 시작")]):
            cols[i].markdown(f"<div style='text-align:center;background:#0f172a;border-radius:8px;padding:8px'><b style='color:{ch_color}'>{d}</b><br><small>{txt}</small></div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        st.write("")
