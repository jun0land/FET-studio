"""화면 배치: 머리글 / 소자 선택 줄 / [편집 | 그래프]. 폭은 theme.RESPONSIVE_CSS 가 정한다."""

from __future__ import annotations

import streamlit as st

from fet_app import state as state_mod
from fet_app import theme
from fet_app.manual import load_doc
from fet_app.ui import compare, device_list, panel_edit, summary
from fet_app.ui.viewport import preview_scale

# theme.RESPONSIVE_CSS 가 :has() 로 찾는 마커. [편집 | 그래프] 2열의 첫 컬럼에 심는다.
SHELL_ANCHOR = "<div class='fet-shell-anchor'></div>"

# 머리글 줄(제목 / 이용 방법 / 분석 방법 / 파일 추가)의 첫 컬럼에 심는 마커.
# :has(SELECTOR) 는 어느 깊이의 자손이든 매치하므로, 이 줄 안에 st.columns 를
# 중첩하거나 이 줄을 다른 컬럼 안에 넣으면 바깥 블록까지 규칙이 걸린다.
HEADER_ROW_ANCHOR = "<div class='fet-header-row-anchor'></div>"


@st.dialog("이용 방법", width="large")
def _manual_dialog() -> None:
    # unsafe_allow_html: 문서 프로즈의 V_th 같은 변수를 <sub>th</sub> 로 실제
    # 아래첨자 렌더링하기 위해 필요하다(표준 마크다운엔 첨자 문법이 없다).
    st.markdown(load_doc("MANUAL.md"), unsafe_allow_html=True)


@st.dialog("분석 방법", width="large")
def _methods_dialog() -> None:
    st.markdown(load_doc("METHODS.md"), unsafe_allow_html=True)


def render_app() -> None:
    theme.inject()
    theme.apply_ui_zoom()
    theme.warn_before_unload()
    app = st.session_state["app"]

    header = st.columns([0.6, 0.1, 0.1, 0.12], vertical_alignment="center")
    with header[0]:
        # 마커와 제목은 st.markdown() 한 번으로 합친다. 따로 부르면 요소가 둘로
        # 나뉘어 제목이 아래로 밀린다.
        logo = theme.logo_url()
        img_tag = f"<img src='{logo}' alt=''/>" if logo else ""
        st.markdown(
            f"{HEADER_ROW_ANCHOR}<div class='app-head'>{img_tag}<b>FETs Studio</b></div>",
            unsafe_allow_html=True,
        )
    with header[1]:
        if st.button("이용 방법", key="doc_manual_btn", type="tertiary"):
            _manual_dialog()
    with header[2]:
        if st.button("분석 방법", key="doc_methods_btn", type="tertiary"):
            _methods_dialog()
    with header[3]:
        # 올린 파일 목록은 이 안에서만 보인다. 팝오버가 닫혀 있어도 업로더는 매번
        # 렌더되므로 파일이 사라지지 않는다.
        with st.popover("파일 추가"):
            uploaded = st.file_uploader(
                "Keithley 측정 파일 (.xls / .xlsx)", type=["xls", "xlsx"],
                accept_multiple_files=True, key="uploader",
            )
    if uploaded:
        warns = state_mod.add_files(app, [(f.name, f.getvalue()) for f in uploaded])
        for w in warns:
            st.warning(w)

    if not app.devices:
        st.caption("오른쪽 위 **파일 추가**에서 Keithley 측정 파일(.xls, .xlsx)을 올리면 "
                   "transfer 와 output 을 자동으로 구분해 그립니다. 파일 이름에는 규칙이 없습니다.")
        return

    if app.show_summary:
        summary.render_summary_table(app)
        return

    if app.show_compare:
        compare.render(app)
        return

    device_list.render(app)

    k = preview_scale(app)
    left, center = st.columns([1, 3], gap="medium")

    with left:
        # 이 마커가 있어야 RESPONSIVE_CSS 가 이 2열 블록을 찾아 폭을 잡는다.
        st.markdown(SHELL_ANCHOR, unsafe_allow_html=True)
        with st.container(key="fet_edit_panel"):
            panel_edit.render(app)

    with center:
        summary.render_device_view(app, k)
