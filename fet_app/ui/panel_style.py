"""서식 탭 + 크기·배율/프리셋(내보내기 패널에서 호출). 폰트 크기는 슬라이더
금지, number_input 스테퍼만 쓴다."""

from __future__ import annotations

import streamlit as st

from fet_app import presets
from fet_app.constants import (
    ACCENT, FONT_FAMILIES, FONT_SIZE_MAX, FONT_SIZE_MIN, LINE_WIDTH_STEP,
)
from fet_app.derivative import TRANSFER_MODE_LABELS
from fet_app.ui import color_picker
from fet_app.ui.panel_axes import _fmt_num
from fet_app.ui.viewport import FALLBACK_SCALE


_PRESET_MSG = "preset_msg"


def style_widget_values(settings: dict) -> dict:
    """서식 설정 -> {위젯 key: 그 위젯이 보여야 할 값}.

    프리셋을 적용할 때 입력칸을 함께 바꾸는 데 쓴다. 세션 값을 지우기만 하면
    최신 Streamlit 은 브라우저에 남은 옛 값을 다시 보내 프리셋을 되돌린다.
    """
    out: dict = {}
    for prefix, axes in (("ax_t", settings["transfer_axes"]), ("ax_o", settings["output_axes"])):
        for ax, cfg in axes.items():
            k = f"{prefix}_{ax}"
            out[f"{k}_auto"] = bool(cfg.get("auto", True))
            for name, field in (("min", "min"), ("max", "max"),
                                ("major", "dtick"), ("minor", "minor_dtick")):
                out[f"{k}_{name}"] = _fmt_num(cfg.get(field))
            out[f"{k}_title"] = cfg.get("title", "")
    for which, ins in settings["insets"].items():
        k = f"inset_{which}"
        out.update({f"{k}_x": float(ins.get("x", 0.5)), f"{k}_y": float(ins.get("y", 0.5)),
                    f"{k}_fs": int(ins.get("font_size", 30)),
                    f"{k}_border": bool(ins.get("border", False)),
                    f"{k}_bgop": float(ins.get("bg_opacity") or 0.0),
                    f"{k}_text": ins.get("text", "")})
    st_, ts, d = settings["style"], settings["transfer_style"], settings["derivative"]
    tg, og = settings["transfer_geom"], settings["output_geom"]
    out.update({
        "font_family": st_["font_family"], "ts": int(st_["title_font_size"]),
        "tk": int(st_["tick_font_size"]), "lw": float(st_["line_width"]),
        "trev": bool(ts["show_reverse"]), "tarrow": bool(ts.get("show_sweep_arrows", True)),
        "tfit": bool(ts["show_fit"]), "tig": bool(ts["show_gate_current"]),
        "orev": bool(settings["output_style"]["show_reverse"]),
        "dshow": bool(d.get("show")), "dmode": d.get("transfer_mode", "mu"),
        "dsmooth": int(d.get("smooth", 1) or 1), "dytype": d.get("y_type", "linear"),
        "pw_t": float(tg["page_w_in"]), "ph_t": float(tg["page_h_in"]),
        "pw_o": float(og["page_w_in"]), "ph_o": float(og["page_h_in"]),
    })
    return out


def _load_preset(app) -> None:
    """프리셋 파일을 올린 순간 한 번만 적용한다.

    예전에는 업로더에 파일이 남아 있는 동안 매 rerun 마다 적용해서, 불러온 뒤에
    축이나 서식을 고쳐도 곧바로 프리셋 값으로 되돌아갔다.
    """
    st.session_state.pop(_PRESET_MSG, None)
    up = st.session_state.get("preset_up")
    if up is None:
        return
    try:
        app.settings = presets.apply(
            app.settings, presets.from_json(up.getvalue().decode("utf-8")))
    except Exception as e:  # noqa: BLE001
        st.session_state[_PRESET_MSG] = (False, f"프리셋을 읽지 못했습니다: {e}")
        return
    for k, v in style_widget_values(app.settings).items():
        if k in st.session_state:      # 지금 화면에 있는 위젯만
            st.session_state[k] = v
    st.session_state[_PRESET_MSG] = (True, "프리셋을 적용했습니다.")


def render_typography(app) -> None:
    """폰트·글자 크기·선 두께 — 전 그래프 공통(style). Transfer 비교의 편집
    화면도 이 함수를 그대로 부른다(같은 설정을 편집하므로 위젯 key 도 같다 —
    두 화면이 동시에 그려지지 않으니 충돌하지 않는다)."""
    style = app.settings["style"]
    style["font_family"] = st.selectbox(
        "폰트", FONT_FAMILIES, index=FONT_FAMILIES.index(style["font_family"]),
        key="font_family")
    c1, c2 = st.columns(2)
    with c1:
        style["title_font_size"] = st.number_input(
            "축 제목 크기", min_value=FONT_SIZE_MIN, max_value=FONT_SIZE_MAX,
            value=int(style["title_font_size"]), step=1, key="ts")
    with c2:
        style["tick_font_size"] = st.number_input(
            "눈금 크기", min_value=FONT_SIZE_MIN, max_value=FONT_SIZE_MAX,
            value=int(style["tick_font_size"]), step=1, key="tk")
    style["line_width"] = st.number_input(
        "선 두께", min_value=0.5, max_value=10.0,
        value=float(style["line_width"]), step=LINE_WIDTH_STEP, key="lw")


def render_transfer_colors(app, *, axes_only: bool = False) -> None:
    """Transfer 의 축 색·선 색 스와치. ``axes_only`` 면 축 색 둘만 — Transfer 비교는
    선 색을 소자마다 따로 주므로 여기의 선 색은 쓰이지 않는다."""
    # 축(선·눈금·제목) 색과 커브 선 색은 독립이다. 트리거가 32px 정사각형
    # 스와치라 2x2 로 벌려두면 넓은 컬럼 안에 점 하나만 떠 있는 꼴이 된다.
    # 네 개를 한 줄에 [좌축][좌선][우축][우선] 순서로 붙여 좌/우가 이웃하게 둔다.
    ts = app.settings["transfer_style"]
    st.caption("색 — 좌축 log|I_D| · 우축 √|I_D|")
    swatches = (("좌축 색", "axis_color_left", "t_axis_l"),
                ("좌 선 색", "line_color_left", "t_line_l"),
                ("우축 색", "axis_color_right", "t_axis_r"),
                ("우 선 색", "line_color_right", "t_line_r"))
    if axes_only:
        swatches = tuple(sw for sw in swatches if sw[1].startswith("axis_"))
    cols = st.columns(len(swatches))
    for col, (lbl, field, wkey) in zip(cols, swatches):
        with col:
            color_picker.color_picker(lbl, ts, field, key=wkey)


def render(app) -> None:
    """'서식' 탭 내용 — 폰트/색/두께/토글만. 크기·배율과 프리셋은 내보내기
    패널(우측)로 옮겼다. render_page_and_presets() 를 보라."""
    s = app.settings
    render_typography(app)
    render_transfer_colors(app)
    s["transfer_style"]["show_reverse"] = st.checkbox(
        "reverse 표시", value=s["transfer_style"]["show_reverse"], key="trev")
    # dual sweep 은 선 종류가 아니라 반환점 옆 화살표로 구분한다 (forward/
    # reverse 가 같은 선 종류라 선만으로는 방향을 알 수 없다).
    s["transfer_style"]["show_sweep_arrows"] = st.checkbox(
        "스윕 방향 화살표", value=s["transfer_style"].get("show_sweep_arrows", True),
        key="tarrow", disabled=not s["transfer_style"]["show_reverse"])
    s["transfer_style"]["show_fit"] = st.checkbox(
        "fit 직선 표시", value=s["transfer_style"]["show_fit"], key="tfit")
    s["transfer_style"]["show_gate_current"] = st.checkbox(
        "|I_G| 표시", value=s["transfer_style"]["show_gate_current"], key="tig")

    # 스와치 하나뿐이라도 컬럼에 넣는다 — 안 그러면 32px 버튼이 패널 전체
    # 폭 한가운데에 홀로 떠서 위 Transfer 줄과 어긋나 보인다.
    o_col, _ = st.columns([1, 3])
    with o_col:
        color_picker.color_picker("Output 베이스 색", s["output_style"], "base_color",
                                  key="o_base", default=ACCENT)
    s["output_style"]["show_reverse"] = st.checkbox(
        "output reverse 표시", value=s["output_style"]["show_reverse"], key="orev")

    _render_derivative(app)


def _render_derivative(app) -> None:
    """순간미분(포인트별 미분) 그래프 설정. 본 그래프 바로 아래에 그려진다."""
    d = app.settings["derivative"]
    st.divider()
    d["show"] = st.checkbox("순간미분 그래프", value=bool(d.get("show")), key="dshow")
    if not d["show"]:
        return
    modes = list(TRANSFER_MODE_LABELS)
    d["transfer_mode"] = st.selectbox(
        "Transfer 미분", modes,
        index=modes.index(d.get("transfer_mode", "mu")) if d.get("transfer_mode") in modes else 0,
        format_func=lambda m: TRANSFER_MODE_LABELS[m], key="dmode")
    c1, c2 = st.columns(2)
    with c1:
        # 중앙차분은 노이즈를 그대로 증폭한다 — 미분 '전' 원자료에 거는 창이다.
        d["smooth"] = st.number_input("평활 창 (점)", min_value=1, max_value=99,
                                      value=int(d.get("smooth", 1) or 1), step=2,
                                      key="dsmooth")
    with c2:
        types = ["linear", "log"]
        d["y_type"] = st.selectbox("Y축", types,
                                   index=types.index(d.get("y_type", "linear")),
                                   key="dytype")
    col, _ = st.columns([1, 3])
    with col:
        color_picker.color_picker("미분 선 색", d, "line_color", key="dcolor")
    st.caption("Output 은 |g_d| = |dI_D/dV_D| 로 함께 그립니다.")


def render_page_and_presets(app) -> None:
    """크기·배율 + 프리셋 — 내보내기 패널(우측)에서 호출한다.

    그래프 크기/배율/프리셋은 '그래프를 어떤 모습으로 뽑을지'라는 점에서
    내보내기와 같은 맥락이라 좌측 편집 패널에서 우측 내보내기 옆으로 옮겼다.
    """
    s = app.settings
    with st.expander("크기 · 배율", expanded=False):
        # Transfer/Output 은 배경 크기를 따로 갖는다 — 위젯 key 도 반드시 분리해야
        # 두 세트가 같은 세션 상태를 덮어쓰지 않는다.
        st.caption("Transfer")
        tg = s["transfer_geom"]
        c1, c2 = st.columns(2)
        with c1:
            tg["page_w_in"] = st.number_input("가로 (inch)", min_value=1.0,
                                              value=float(tg["page_w_in"]),
                                              step=0.5, key="pw_t")
        with c2:
            tg["page_h_in"] = st.number_input("세로 (inch)", min_value=1.0,
                                              value=float(tg["page_h_in"]),
                                              step=0.5, key="ph_t")
        st.caption("Output")
        og = s["output_geom"]
        c3, c4 = st.columns(2)
        with c3:
            og["page_w_in"] = st.number_input("가로 (inch)", min_value=1.0,
                                              value=float(og["page_w_in"]),
                                              step=0.5, key="pw_o")
        with c4:
            og["page_h_in"] = st.number_input("세로 (inch)", min_value=1.0,
                                              value=float(og["page_h_in"]),
                                              step=0.5, key="ph_o")
        # 미리보기 배율은 두 그래프에 공통으로 걸리는 전역 설정이라 분리하지 않는다.
        auto = st.checkbox("미리보기 배율 자동", value=app.preview_scale is None,
                           key="auto_scale")
        if auto:
            app.preview_scale = None
        else:
            app.preview_scale = st.number_input(
                "미리보기 배율 (%)", min_value=25, max_value=200,
                value=int((app.preview_scale or FALLBACK_SCALE) * 100), step=5, key="mscale") / 100.0

    with st.expander("프리셋", expanded=False):
        st.download_button("프리셋 저장 (JSON)",
                           data=presets.to_json(presets.extract(s)).encode("utf-8"),
                           file_name="fet_preset.json", mime="application/json",
                           use_container_width=True)
        st.file_uploader("프리셋 불러오기", type=["json"], key="preset_up",
                         on_change=_load_preset, args=(app,))
        msg = st.session_state.get(_PRESET_MSG)
        if msg:
            (st.success if msg[0] else st.error)(msg[1])
