"""소자 선택 줄: 그래프 위쪽에 소자를 한 줄로 늘어놓고, 오른쪽에 전체 요약·비교를 둔다."""

from __future__ import annotations

import streamlit as st


def filter_devices(devices, query: str):
    q = (query or "").strip().lower()
    if not q:
        return list(devices)
    return [g for g in devices if q in g.name.lower()]


def device_flags(app, g) -> list[str]:
    flags = []
    if g.transfer is None and g.output is None:
        flags.append("no-data")
    if g.warnings:
        flags.append("warning")
    return flags


SEARCH_MIN_DEVICES = 13   # 이보다 적으면 한눈에 보이므로 검색칸을 두지 않는다
_PICK_KEY = "device_pick"


def device_label(app, g) -> str:
    """이름. 커브 구성이 다른 소자가 섞여 있을 때만 무엇이 있는지 덧붙인다."""
    label = g.name
    if len({d.badges for d in app.devices}) > 1:
        label += f" ({g.badges})"
    if "warning" in device_flags(app, g):
        label += " (경고)"
    return label


def _on_pick(app) -> None:
    # 선택된 소자를 다시 누르면 None 이 온다. 선택 해제는 의미가 없으므로 무시한다.
    name = st.session_state.get(_PICK_KEY)
    if name:
        app.selected = name


def render(app) -> None:
    with st.container(key="fet_device_bar"):
        c_list, c_sum, c_cmp = st.columns([8, 1.1, 1.3], vertical_alignment="center")
        with c_list:
            if len(app.devices) >= SEARCH_MIN_DEVICES:
                app.search = st.text_input(
                    "검색", value=app.search, key="device_search",
                    placeholder="소자 이름 검색", label_visibility="collapsed", width=240)
            else:
                app.search = ""
            shown = {g.name: g for g in filter_devices(app.devices, app.search)}
            # 진실 값은 app.selected 하나다(전체 요약에서 행을 골라 바뀌기도 한다).
            # 사용자가 방금 누른 값은 콜백이 먼저 app.selected 에 옮겨 둔다.
            st.session_state[_PICK_KEY] = app.selected if app.selected in shown else None
            if shown:
                st.segmented_control(
                    "소자", list(shown), key=_PICK_KEY, label_visibility="collapsed",
                    format_func=lambda n: device_label(app, shown[n]) if n in shown else n,
                    on_change=_on_pick, args=(app,))
            else:
                st.caption("이름이 일치하는 소자가 없습니다.")
        with c_sum:
            if st.button("전체 요약", key="go_summary", use_container_width=True):
                app.show_summary = True
                st.rerun()
        with c_cmp:
            if st.button("Transfer 비교", key="go_compare", use_container_width=True):
                app.show_compare = True
                st.rerun()
