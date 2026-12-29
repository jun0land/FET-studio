"""전역 테마: 폰트 + 앱 스타일 + 반응형 배치 (스펙 §6).

화면은 흰 바탕에 얇은 회색 선과 강조색 하나만 쓴다. 배경 사진은
머리글 뒤에만 옅게 깔고, 상자 대신 여백과 선으로 구획한다 (Photodetector I-V Studio · Raman Mapping
Studio 와 같은 규칙).

반응형 배치는 ``RESPONSIVE_CSS`` 가 맡는다. ``fet_app.ui.layout`` 이 만드는
[편집 | 그래프] 2열을 ``:has(.fet-shell-anchor)`` 로, ``fet_app.ui.summary`` 가
만드는 그래프 2열을 ``:has(.fet-graphs-anchor)`` 로 찾아 폭과 스택 방향을 건다.
팔레트 피커의 스와치 CSS 는 그 컴포넌트(``fet_app.ui.color_picker``)가 붙인다.
"""

from __future__ import annotations

import base64
from pathlib import Path

from fet_app.constants import ACCENT

_ROOT = Path(__file__).resolve().parent.parent
_FONTS_DIR = _ROOT / "static" / "fonts"

_STATIC_DIR = _ROOT / "static"
_LOGO_PATH = _STATIC_DIR / "logo.png"
_HAS_LOGO = _LOGO_PATH.is_file()
_LOGO_URL = "app/static/logo.png"


def _header_bg() -> str:
    """머리글 배경의 CSS url(). liquid_bg.jpg 를 잘라 줄인 약 10KB 사본을 인라인한다
    (Streamlit Cloud 의 정적 서빙이 jpg 에 500 을 준 적이 있어 URL 로 두지 않는다)."""
    f = _ROOT / "static" / "header_bg.jpg"
    if not f.exists():
        return "linear-gradient(#fdf0ec, #ffffff)"
    return "url(data:image/jpeg;base64," + base64.b64encode(f.read_bytes()).decode() + ")"


_HEADER_BG = _header_bg()


def logo_url() -> str | None:
    """헤더 로고 URL. 에셋이 없으면 None (레이아웃이 로고를 생략한다)."""
    return _LOGO_URL if _HAS_LOGO else None

# Myriad Pro: 표준 너비(standard width) 정체·이탤릭 5굵기.
# (weight, style, 파일, local() 이름)
_MYRIAD_FACES = [
    (300, "normal", "MyriadPro-Light.otf", "Myriad Pro Light"),
    (400, "normal", "MyriadPro-Regular.otf", "Myriad Pro"),
    (600, "normal", "MyriadPro-Semibold.otf", "Myriad Pro Semibold"),
    (700, "normal", "MyriadPro-Bold.otf", "Myriad Pro Bold"),
    (900, "normal", "MyriadPro-Black.otf", "Myriad Pro Black"),
    (300, "italic", "MyriadPro-LightIt.otf", "Myriad Pro Light Italic"),
    (400, "italic", "MyriadPro-It.otf", "Myriad Pro Italic"),
    (600, "italic", "MyriadPro-SemiboldIt.otf", "Myriad Pro Semibold Italic"),
    (700, "italic", "MyriadPro-BoldIt.otf", "Myriad Pro Bold Italic"),
    (900, "italic", "MyriadPro-BlackIt.otf", "Myriad Pro Black Italic"),
]
_PRETENDARD_WEIGHTS = {400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold"}


# Streamlit 정적 서빙 경로. .streamlit/config.toml 의 enableStaticServing = true 가
# 저장소 루트의 static/ 를 여기로 노출한다.
_STATIC_URL = "app/static/fonts"


def _font_face_css() -> str:
    """Myriad Pro(otf) + Pretendard(woff2) @font-face 모음.

    폰트는 base64 로 인라인하지 않고 ``app/static/fonts/`` 에서 받아간다.
    인라인하면 CSS 가 5 MB 를 넘고, Streamlit 은 위젯을 건드릴 때마다 스크립트를
    다시 돌리므로 그 5 MB 가 매번 웹소켓으로 나가 앱이 느려진다.
    브라우저는 폰트를 캐시하므로 URL 방식은 최초 1회만 받는다.

    ``static/fonts/`` 에 파일이 없으면 해당 굵기만 조용히 생략한다 -> 브라우저가
    font-family 스택의 다음 폰트로 자연 폴백한다 (하드 실패 없음).
    """
    faces: list[str] = []
    for weight, style, filename, local_name in _MYRIAD_FACES:
        if not (_FONTS_DIR / filename).is_file():
            continue
        faces.append(
            f"@font-face{{font-family:'Myriad Pro';font-weight:{weight};"
            f"font-style:{style};font-display:swap;"
            f"src:local('{local_name}'),"
            f"url('{_STATIC_URL}/{filename}') format('opentype');}}"
        )
    for weight, name in _PRETENDARD_WEIGHTS.items():
        filename = f"Pretendard-{name}.woff2"
        if not (_FONTS_DIR / filename).is_file():
            continue
        faces.append(
            f"@font-face{{font-family:'Pretendard';font-weight:{weight};font-display:swap;"
            f"src:local('Pretendard {name}'),"
            f"url('{_STATIC_URL}/{filename}') format('woff2');}}"
        )
    return "<style>\n" + "\n".join(faces) + "\n</style>"


def _app_css() -> str:
    """앱 스타일. 색은 흰 바탕 + 회색 선 + 강조색 하나."""
    return f"""
<style>
html, body, [class*="css"], .stApp, button, input, textarea, select {{
    font-family: 'Myriad Pro', 'Pretendard', 'Nanum Gothic', -apple-system, sans-serif !important;
}}

/* 배경: 위쪽 머리글 뒤에만 옅게 깔고 아래로 갈수록 흰색이 된다 */
.stApp {{
    background:
        linear-gradient(180deg, rgba(255,255,255,0.42) 0, rgba(255,255,255,0.72) 90px, #ffffff 180px),
        {_HEADER_BG} top center / 100% 180px no-repeat, #ffffff; color: #1a1a1a;
}}
[data-testid="stHeader"], [data-testid="stToolbar"] {{ background: transparent !important; }}

[data-testid="stMain"] .stMainBlockContainer {{
    padding: 2.4rem 2.5rem 2rem !important;
}}
[data-testid="stAppViewContainer"] [data-testid="stVerticalBlock"] {{ gap: 0.5rem; }}
[data-testid="stMain"] hr {{ margin: 0.8rem 0; border-color: #ebe6e3; }}

/* 머리글: 로고 + 이름 한 줄 */
.app-head {{ display: flex; align-items: center; gap: 10px; }}
.app-head img {{ height: 28px; width: auto; }}
.app-head b {{ font-size: 1.25rem; font-weight: 700; color: #1a1a1a;
               letter-spacing: -0.3px; white-space: nowrap; }}

/* 소자 선택 줄 / 전체 요약·비교 화면의 제목 줄 */
.st-key-fet_device_bar, .st-key-fet_view_bar {{
    border-bottom: 1px solid #ebe6e3; padding-bottom: 12px; margin: 6px 0;
}}
.st-key-fet_device_bar [data-testid="stButtonGroup"] {{ max-height: 124px; overflow-y: auto; }}
.st-key-fet_view_bar [data-testid="stMarkdownContainer"] p {{ margin: 0; }}
/* 배치용 마커는 자리를 차지하지 않는다 */
[data-testid="stElementContainer"]:has(.fet-graphs-anchor),
[data-testid="stElementContainer"]:has(.fet-shell-anchor) {{ position: absolute; height: 0; }}
.view-title {{ font-size: 1.05rem; font-weight: 700; color: #1a1a1a; }}

/* 편집 영역: 탭이 길어져도 그래프가 화면에 남도록 이 칸만 따로 스크롤한다 */
.st-key-fet_edit_panel {{
    max-height: max(520px, calc(100vh - 170px));
    overflow-y: auto; overflow-x: hidden; padding-right: 14px;
    scrollbar-width: thin; scrollbar-color: #ddd6d2 transparent;
}}

/* 탭: 선택한 것만 강조색 */
.stTabs [data-baseweb="tab-list"] {{ gap: 18px; }}
.stTabs [data-baseweb="tab"] {{ background: transparent !important; padding: 6px 0; color: #7a716c; }}
.stTabs [aria-selected="true"] {{ color: {ACCENT} !important; }}

/* 접는 메뉴: 테두리 없이 얇은 선 하나 */
[data-testid="stExpander"] details {{ border: 0; border-top: 1px solid #ebe6e3; border-radius: 0; }}
[data-testid="stExpander"] summary {{ padding: 0.7rem 0; font-weight: 600; background: transparent; }}
[data-testid="stExpanderDetails"] {{ padding: 0 0 1rem; }}

/* 표: 세로선·바깥 테두리 없이 가로선만 */
[data-testid="stTable"], [data-testid="stTable"] > div {{ border: 0 !important; }}
[data-testid="stTable"] th, [data-testid="stTable"] td {{
    border: 0 !important; border-bottom: 1px solid #ebe6e3 !important;
    padding: 6px 8px 6px 0 !important; font-variant-numeric: tabular-nums;
}}
[data-testid="stTable"] th {{ color: #7a716c; }}
[class*="st-key-fet_metrics_"] thead {{ display: none; }}   /* '항목 / 값' 머리행은 군더더기 */

/* 비교 편집: 커브 카드는 아래 선 하나로 나눈다 */
[class*="st-key-cmp_card_"] {{ border-bottom: 1px solid #ebe6e3; padding-bottom: 12px; }}

/* 이용 방법 · 분석 방법 */
.st-key-doc_manual_btn button, .st-key-doc_methods_btn button {{ background: #fdece6; color: #c53a17; border: 1px solid #f9d3c6; font-weight: 600; white-space: nowrap; }}

/* 버튼 */
.stButton > button, .stDownloadButton > button {{ white-space: nowrap; }}
.stButton > button:hover, .stDownloadButton > button:hover {{ border-color: {ACCENT}; color: {ACCENT}; }}
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {{
    background: linear-gradient(135deg, {ACCENT}, #f68b21); border: 0; color: #fff;
}}
.stButton > button[kind="primary"]:hover, .stDownloadButton > button[kind="primary"]:hover {{ color: #fff; }}
</style>
"""


# 스펙 §6.2 — CSS 미디어 쿼리만으로 4단계. JS 불필요.
# 3열 컬럼은 layout.py 가 st.columns 로 만들고, 여기서 폭을 덮어쓴다.
RESPONSIVE_CSS = """
<style>
/* 본문 최대 폭: 27" QHD 에서 약 3/4 만 쓰게 해 좌우 시선 이동을 억제한다.
   실제 Streamlit 1.61 DOM 은 <section class="stMain" data-testid="stMain">
   안에 <div class="stMainBlockContainer block-container"> 이다. 구버전
   셀렉터는 이 클래스가 아닌 다른(존재한 적 없는) main 클래스를 직계 자식
   결합자로 찾고 있었다 — 아무 것도 매치하지 못해 이 캡이 어떤 화면에서도
   적용된 적이 없었다. */
@media (min-width: 1500px) {
  [data-testid="stMain"] .stMainBlockContainer { max-width: 1760px; margin: 0 auto; }
}
@media (max-width: 1499px) {
  [data-testid="stMain"] .stMainBlockContainer { max-width: 100%; }
}

/* [편집 | 그래프]. Streamlit 은 st.columns 에 클래스를 붙일 수 없으므로, 첫
   컬럼에 심어둔 마커 <div class="fet-shell-anchor"> 를 :has() 로 찾아 그 부모를
   잡는다.

   소자 목록은 예전에 오른쪽 세 번째 컬럼이었다. 두 그래프를 나란히 놓을 폭이
   모자란 데다, Streamlit 이 컬럼 줄에 flex-wrap: wrap 을 걸면서부터는 목록이
   화면 맨 아래로, Output 그래프는 Transfer 아래로 떨어졌다. 지금은 목록이 위쪽
   한 줄(device_list.py)이고, nowrap 으로 두 칸이 갈라지지 않게 고정한다. */
div[data-testid="stHorizontalBlock"]:has(.fet-shell-anchor) {
  flex-wrap: nowrap;
}
div[data-testid="stHorizontalBlock"]:has(.fet-shell-anchor) > div[data-testid="stColumn"]:nth-child(1) {
  flex: 0 0 clamp(340px, 25vw, 400px);
  width: auto; min-width: 340px;
}
div[data-testid="stHorizontalBlock"]:has(.fet-shell-anchor) > div[data-testid="stColumn"]:nth-child(2) {
  flex: 1 1 0;
  width: auto; min-width: 0;
}

/* 1150px 미만: 편집 칸을 최소 폭으로 고정하고, 두 그래프는 폭이 모자라면
   아래로 떨어진다(그래프 줄은 wrap 을 유지한다). */
@media (max-width: 1149px) {
  div[data-testid="stHorizontalBlock"]:has(.fet-shell-anchor) > div[data-testid="stColumn"]:nth-child(1) {
    flex: 0 0 340px;
  }
}

/* 머리글 줄: 제목이 남는 폭을 갖고, 오른쪽 단추들은 내용 크기로 붙는다. */
div[data-testid="stHorizontalBlock"]:has(.fet-header-row-anchor) {
  flex-wrap: nowrap; align-items: center;
}
div[data-testid="stHorizontalBlock"]:has(.fet-header-row-anchor) > div[data-testid="stColumn"] {
  flex: 0 0 auto !important; width: auto !important; min-width: 0 !important;
}
div[data-testid="stHorizontalBlock"]:has(.fet-header-row-anchor) > div[data-testid="stColumn"]:nth-child(1) {
  flex: 1 1 auto !important;
}
/* stMarkdownContainer 의 기본 margin-bottom: -16px 이 제목 칸의 계산 높이를 깎아
   세로 가운데 정렬이 8px 내려앉는다(실측). 이 칸은 마크다운 하나뿐이라 0 으로 둔다. */
div[data-testid="stHorizontalBlock"]:has(.fet-header-row-anchor) [data-testid="stMarkdownContainer"],
.st-key-fet_view_bar [data-testid="stMarkdownContainer"] {
  margin-bottom: 0 !important;
}

/* 내용 크기로 왼쪽에 모으는 단추 줄 (마지막 칸이 남는 폭을 갖는다) */
.st-key-fet_view_bar div[data-testid="stColumn"], .st-key-cmp_select_bar div[data-testid="stColumn"] {
  flex: 0 0 auto !important; width: auto !important; min-width: 0 !important;
}
.st-key-fet_view_bar div[data-testid="stColumn"]:last-child, .st-key-cmp_select_bar div[data-testid="stColumn"]:last-child {
  flex: 1 1 auto !important;
}

/* 그래프 2열: st.columns(2) 는 두 칸을 50:50 균등 폭으로 만드는데, 그 안의
   st.plotly_chart(use_container_width=False) 는 고정 픽셀 폭으로 렌더된다.
   Transfer 는 k_transfer, Output 은 k 로 서로 다르게 스케일되므로 두 그래프
   폭이 다르고, 좁은 쪽 그래프는 자기 칸(50%) 안에서 왼쪽 정렬돼 남는 공간이
   두 그래프 '사이'의 빈 여백으로 남았다. 칸을 내용 크기(flex:0 0 auto)로
   만들면 각 칸이 자기 그래프 실제 렌더 폭만큼만 차지해 두 그래프가 곧바로
   이어 붙고, 비율이 바뀌면 칸 경계(= 두 그래프 사이 축)도 자동으로 따라
   움직인다.
   900px 미만의 세로 스택 규칙과 충돌하지 않도록 min-width 로 감싼다.

   :not(:has(.fet-shell-anchor)) 가 반드시 필요하다. :has(SELECTOR) 는
   SELECTOR 가 '어느 깊이의 자손이든' 있으면 매치한다 — .fet-graphs-anchor 는
   셸의 그래프 칸 '안'에 있으므로, 그냥 :has(.fet-graphs-anchor) 로
   쓰면 바깥 셸 블록까지 같이 매치돼 flex:0 0 auto !important 가 편집
   패널과 그래프 칸에 걸린다. 셸 블록에는 .fet-shell-anchor 도 들어 있으므로 그것으로
   걸러낸다.*/
@media (min-width: 900px) {
  div[data-testid="stHorizontalBlock"]:has(.fet-graphs-anchor):not(:has(.fet-shell-anchor)) {
    justify-content: flex-start;
  }
  div[data-testid="stHorizontalBlock"]:has(.fet-graphs-anchor):not(:has(.fet-shell-anchor)) > div[data-testid="stColumn"] {
    flex: 0 0 auto !important;
    width: auto !important;
    min-width: 0 !important;
  }
}

/* 900px 미만: 전부 세로 스택 */
@media (max-width: 899px) {
  div[data-testid="stHorizontalBlock"]:has(.fet-shell-anchor) { flex-direction: column; }
  div[data-testid="stHorizontalBlock"]:has(.fet-shell-anchor) > div[data-testid="stColumn"] {
    flex: 1 1 100% !important; min-width: 0 !important; width: 100% !important;
  }
  /* 위 min-width:900px 블록과 같은 이유로 셸 블록을 제외한다. 여기서는 셸에
     걸어야 할 값과 그래프 행에 걸어야 할 값이 우연히 같아 눈에 띄는 증상이
     없었지만, 잘못된 조상을 잡는 셀렉터를 남겨두면 다음 수정 때 또 밟는다. */
  div[data-testid="stHorizontalBlock"]:has(.fet-graphs-anchor):not(:has(.fet-shell-anchor)) { flex-direction: column; }
  div[data-testid="stHorizontalBlock"]:has(.fet-graphs-anchor):not(:has(.fet-shell-anchor)) > div[data-testid="stColumn"] {
    flex: 1 1 100% !important; min-width: 0 !important; width: 100% !important;
  }
}
</style>
"""


def base_css() -> str:
    """폰트 임베드 + 앱 스타일 + 반응형."""
    return _font_face_css() + _app_css() + RESPONSIVE_CSS


def inject() -> None:
    import streamlit as st

    st.markdown(base_css(), unsafe_allow_html=True)


def apply_ui_zoom() -> None:
    """화면 폭에 따라 전체 UI 를 CSS zoom 으로 축소한다.

    그래프 하나만 줄이는 것으로는 부족했다 — 좌우 패널 폭·폰트·여백은 그대로라
    노트북 화면(1280~1440px)에서 우측 소자 리스트가 화면 밖으로 밀려났다.
    NBEDL Exp Assistant(C:\\Users\\mintj\\NBEDL Exp Assistant\\app.py,
    apply_ui_zoom())에서 검증된 같은 기법을 그대로 옮겼다: 기준 폭(DESIGN)보다
    좁으면 축소하고, 넓으면 확대하지 않고 1.0 으로 고정한다.

    body 전체에 zoom 을 걸면 Streamlit 내부의 100vh 기반 레이아웃과 충돌해
    화면이 위로 밀린다(NBEDL 에서 이미 겪은 문제) — 그래서 vh 의존이 없는
    .stMainBlockContainer 에만 건다.

    st.components.v1.html 은 Streamlit 이 한때 폐기 예정으로 표시했던 API 지만,
    이 글을 쓰는 시점 설치된 1.61.1 에서 여전히 동작하고, 같은 기법을 쓰는
    NBEDL Exp Assistant 도 실제로 배포되어 동작 중이다.
    """
    import streamlit.components.v1 as components

    components.html("""
<script>
(function() {
  try {
    var win = window.parent, doc = win.document;
    var DESIGN = 1440, MIN = 0.85, MAX = 1.0;
    var ID = 'fet-zoom-style';
    var styleEl = doc.getElementById(ID);
    if (!styleEl) { styleEl = doc.createElement('style'); styleEl.id = ID; doc.head.appendChild(styleEl); }
    win.__fetApplyZoom = function() {
      var z = win.innerWidth / DESIGN;
      z = Math.max(MIN, Math.min(MAX, z));
      styleEl.textContent = '[data-testid="stMain"] .stMainBlockContainer { zoom: ' + z + '; }';
    };
    win.__fetApplyZoom();
    if (!win.__fetZoomBound) {
      win.__fetZoomBound = true;
      win.addEventListener('resize', function() { win.__fetApplyZoom(); });
    }
  } catch (err) { /* 무시 */ }
})();
</script>
""", height=0)


def warn_before_unload() -> None:
    """새로고침·탭 닫기·다른 페이지로 이동 시 브라우저 기본 확인 팝업을 띄운다.

    Streamlit 세션 상태는 새로고침하면 통째로 날아간다(업로드한 파일·소자별
    설정 전부) — 실수로 F5 나 뒤로가기를 누르는 걸 막을 방법이 없으니 최소한
    경고는 하게 한다. Streamlit 자체의 rerun(위젯 조작 시 websocket 으로 다시
    실행되는 것)은 페이지 unload 가 아니라서 이 핸들러가 걸리지 않는다 — 진짜
    새로고침/닫기/이동에만 반응한다. `apply_ui_zoom()` 과 같은 이유로
    `window.parent` 를 통해 실제 앱 창에 리스너를 건다.
    """
    import streamlit.components.v1 as components

    components.html("""
<script>
(function() {
  try {
    var win = window.parent;
    if (!win.__fetUnloadWarnBound) {
      win.__fetUnloadWarnBound = true;
      win.addEventListener('beforeunload', function(e) {
        e.preventDefault();
        e.returnValue = '';
        return '';
      });
    }
  } catch (err) { /* 무시 */ }
})();
</script>
""", height=0)
