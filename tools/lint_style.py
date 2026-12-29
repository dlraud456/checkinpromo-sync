#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""체크인프로모 원고 문체·모바일 호흡 자동 린터.

GUIDE.md §3-2(모바일 문단 호흡) · §3-4(문체·금지 표현) · §5(체크리스트 6·8)의
문장 규칙만 글자로 검사한다. 판정을 대신하지 않고, 고칠 줄을 라인 번호로 짚는다.

사용법 (개별 파일 지정 전용 — 인자 없는 폴더 전체 실행 금지, GUIDE §4-3)
    python3 tools/lint_style.py blog/drafts/2026-12-23-xxx.md
    python3 tools/lint_style.py posts/2026-12-23-xxx.json   # 기록이 가리키는 원고까지

검사 항목
    1. 금지 표현·피동체·고정 문구 (§3-4)  — 메타 '- 작성일:' 2026-12-23 이후 1건 이상 FAIL,
       이전 작성분은 2건 이상 FAIL(1건은 참고 경고). C형 'Q.' 단독 질문 줄과
       A형 3) 예외 질문의 '→' 앞부분은 금지 표현 검사에서 제외한다.
    2. 어미 3연속 (§3-4 1항)              — 경고
    3. 문단 호흡: 3문장 이상 또는 140자 이상 한 덩어리 (§3-2) — 경고
    4. 한 문장 안 동일 어근 반복 (§3-4 6항, 예: 적용되고 … 적용되지) — 금지 표현으로 셈
    5. 게이트 탐지 (§4-3·§5-9, 2026-12-23 선별 채택) — 미완성 플레이스홀더(○○·TBD),
       내부 경로 노출, 010 전화번호 패턴. 금지 표현과 같은 FAIL 기준(작성일 컷오프)을
       적용하고, C형 'Q.'·A형 '→' 예외는 적용하지 않는다.
    6. 사전 점검 (2026-12-29) — 발행 예정일 기준 시제 표현('내년'·'이번 달' 등)은
       경고, 대표 썸네일 PNG 1080×1080 규격 검사(규격 불일치 FAIL, 파일 없음 경고),
       '- 공식 기간 원문:' 메타 존재 검사(작성일 2026-12-30 이후 누락 FAIL,
       상시·후기 글은 '해당 없음(상시/후기 — 사유)' 예외 형식 허용).

제외 구역: 표(|) · 목록(- • *) · 제목(#) · 인용(>) · 고지(※ *) · 메타(- 키: 값) · 코드블록
    → 어미 연속·문단 호흡은 이 구역을 세지 않는다. 금지 표현은 메타·코드블록만 빼고 본다.

종료 코드
    0  통과 (경고만 있거나, 2026-12-22 이전 작성분 금지 표현 1건)
    1  FAIL (작성일 2026-12-23 이후 금지 표현 1건 이상 / 이전 작성분 2건 이상)
    2  입력 오류 (파일 없음, 인자 없음 등)
"""

from __future__ import annotations

import json
import re
import struct
import sys
from pathlib import Path

# ---------------------------------------------------------------- 규칙 정의

# (태그, 표시 이름, 정규식) — §3-4 6항 금지 표현 표 + 진단 지적 사항
FORBIDDEN = [
    ("피동", "안내되고 있어요", r"안내되고\s*있"),
    ("피동", "되는 것으로 알려져", r"것으로\s*알려"),
    ("피동", "~되어집니다", r"되어집|되어진"),
    ("금지", "진행하고 있어요 / 진행 중이에요", r"진행하고\s*있|진행\s*중(?:이|입)"),
    ("금지", "~하는 경우에 해당해요", r"경우에\s*해당"),
    ("금지", "~할 때 의미가 있어요", r"때\s*의미가\s*있"),
    ("금지", "폭넓게 잡을 수 있어요", r"폭넓게\s*잡을\s*수\s*있"),
    ("금지", "~편이 좋아요 / 편이 안전해요", r"편이\s*(?:좋|안전|낫)"),
    ("금지", "~하는 것도 방법이에요", r"것도\s*방법이"),
    ("금지", "~라는 이유만으로", r"이유만으로"),
    ("금지", "아무 관련이 없어요", r"아무\s*관련이\s*없"),
    ("고정", "도입부 '아래 내용은 … 조회 기준이에요'", r"아래\s*내용은.{0,40}조회\s*기준"),
    ("AI예고", "여기서 단서가 중요합니다", r"여기서\s*단서가\s*중요"),
    ("AI예고", "그래서 순서가 중요합니다", r"그래서\s*순서가\s*중요"),
    ("AI예고", "놓치기 쉬운 조건", r"놓치기\s*쉬운\s*조건"),
    ("AI예고", "결론은 이렇습니다", r"결론은\s*이렇습니다"),
    ("AI예고", "~가 핵심입니다", r"하는\s*게\s*핵심입니다"),
]

FORBIDDEN = [(tag, name, re.compile(rx)) for tag, name, rx in FORBIDDEN]

# 게이트 탐지 (§4-3·§5-9) — 플레이스홀더·내부 경로·전화번호. 메타·코드블록 제외.
GATE = [
    ("플레이스홀더", "미완성 플레이스홀더 '○○'", r"○{2,}"),
    ("플레이스홀더", "미완성 플레이스홀더 'TBD'", r"(?<![A-Za-z])TBD(?![A-Za-z])"),
    ("내부경로", "내부 경로 노출", r"(?:~/|/home/|/Users/|[A-Za-z]:\\)|\b(?:blog/drafts|posts|images|tools|inbox)/[\w./-]+"),
    ("전화번호", "010 전화번호 패턴", r"(?:\+82[-.\s]?10|010)(?:[-.\s]\d{3,4}[-.\s]\d{4}|\d{8}\b)"),
]
GATE = [(tag, name, re.compile(rx)) for tag, name, rx in GATE]

# 고정·유도형 소제목 (§3-4 4항)
FIXED_HEADINGS = ["한눈에 보기", "어떤 분에게 맞을까요", "부터 보면", "추리면 이렇습니다", "인 사람, 아닌 사람", "끝나는 것, 남는 것"]

# 한 문장 안 동일 어근 반복 — 서술어 어미만 떼어 같은 어근이 두 번 나오는지 본다
VERB_ENDINGS = sorted(
    [
        "됩니다", "되었다", "되었고", "되었지", "되어", "되며", "되면",
        "되고", "되지", "되는", "됩니", "돼요", "됐다",
        "합니다", "했다", "했고", "했지", "하고", "하지", "하는", "하면", "하며",
        "해서", "하여", "하세요", "합니",
        "입니다", "이며", "이고", "이지", "이면", "인데",
        "지만", "면서", "므로", "려고", "도록",
        "게", "고", "지", "면", "서", "며", "어", "아", "여",
    ],
    key=len,
    reverse=True,
)

SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")
TRAIL = re.compile(r"""[\s"'”’)\]}」』》.!?。]+$""")

BREATH_MAX_SENTENCES = 3      # 3문장 이상이면 경고 (§3-2: 1~2문장)
BREATH_MAX_CHARS = 140        # 140자 이상이면 경고
ENDING_RUN_MIN = 3            # 같은 어미 3연속


# ---------------------------------------------------------------- 줄 분류

def classify(line: str, in_fence: bool) -> str:
    s = line.strip()
    if s.startswith("```") or s.startswith("~~~"):
        return "fence"
    if in_fence:
        return "fence"
    if not s:
        return "blank"
    if s.startswith("#"):
        return "heading"
    if s.startswith("|"):
        return "table"
    if s.startswith(">"):
        return "quote"
    if s.startswith("[") and s.endswith("]") and "쇼핑커넥트" in s:
        return "notice"
    if s.startswith(("※", "*", "·", "◦", "○", "—")):
        return "notice"
    if s.startswith(("- ", "•", "＊", "+ ")) or re.match(r"^\d+[.)]\s", s):
        return "list"
    return "body"


def parse_lines(text: str):
    """줄마다 (번호, 종류, 내용)을 돌려준다. 메타 구역(- 키: 값)은 'meta'."""
    out = []
    in_fence = False
    seen_title = False
    in_meta_zone = False
    for no, raw in enumerate(text.splitlines(), start=1):
        kind = classify(raw, in_fence)
        if raw.strip().startswith(("```", "~~~")):
            in_fence = not in_fence
            out.append((no, "fence", raw))
            continue
        if kind == "heading" and not seen_title and raw.lstrip().startswith("# "):
            seen_title = True
            in_meta_zone = True
            out.append((no, "heading", raw))
            continue
        if in_meta_zone:
            if kind == "blank":
                in_meta_zone = False
            elif raw.lstrip().startswith("- ") and ":" in raw:
                out.append((no, "meta", raw))
                continue
            else:
                in_meta_zone = False
        out.append((no, kind, raw))
    return out


# ---------------------------------------------------------------- 문단 · 문장

class Para:
    """연속된 본문 줄 묶음(빈 줄이 없으면 같은 문단으로 본다)."""

    def __init__(self, parts):
        self.parts = parts            # [(lineno, text)]
        self.text = " ".join(t for _, t in parts)
        self._starts, pos = [], 0
        for no, t in parts:
            self._starts.append((pos, no))
            pos += len(t) + 1

    def line_at(self, off: int) -> int:
        line = self.parts[0][0]
        for start, no in self._starts:
            if start <= off:
                line = no
            else:
                break
        return line

    def sentences(self):
        out, pos = [], 0
        for piece in SENT_SPLIT.split(self.text):
            idx = self.text.find(piece, pos)
            if idx < 0:
                idx = pos
            pos = idx + len(piece)
            s = piece.strip()
            if s:
                out.append((self.line_at(idx), s))
        return out


def spoken_ending(sentence: str) -> bool:
    """문장이 구어체(~해요·~예요·~있어요…)로 끝나는지. '~합니다'·명사형 종결은 False."""
    s = TRAIL.sub("", sentence.strip())
    return s.endswith("요")


def stem_of(word: str) -> str | None:
    for end in VERB_ENDINGS:
        if word.endswith(end) and len(word) - len(end) >= 2:
            return word[: len(word) - len(end)]
    return None


def repeated_stems(sentence: str):
    """한 문장 안에서 같은 서술어 어근이 서로 다른 꼴로 두 번 이상 나오면 (어근, 꼴들)."""
    words = re.findall(r"[가-힣]{2,}", sentence)
    seen = {}
    for w in words:
        st = stem_of(w)
        if st:
            seen.setdefault(st, [])
            if w not in seen[st]:
                seen[st].append(w)
    return [(st, ws) for st, ws in seen.items() if len(ws) >= 2]


def snippet(text: str, width: int = 56) -> str:
    s = re.sub(r"\s+", " ", text).strip()
    return s if len(s) <= width else s[: width - 1] + "…"


# ---------------------------------------------------------------- 메타·예외

CUTOFF = "2026-12-23"

def parse_meta(text: str) -> dict:
    """상단 메타 구역의 '- 키: 값' 줄을 dict로 읽는다."""
    meta = {}
    for raw in text.splitlines()[:40]:
        m = re.match(r"\s*-\s*([^:]+):\s*(.*)$", raw)
        if m and not raw.lstrip().startswith("- ["):
            meta.setdefault(m.group(1).strip(), m.group(2).strip())
    return meta

def fail_threshold(meta: dict) -> int:
    """작성일 2026-12-23 이후 1건, 이전(또는 작성일 없음)은 2건."""
    date = (meta.get("작성일") or "")[:10]
    return 1 if date >= CUTOFF else 2

def exception_span(raw: str, meta: dict):
    """금지 표현 예외 구간 (start, end) 또는 None.
    C형: 'Q.'로 시작하는 단독 질문 줄 전체. A형: '→' 앞부분 질문만."""
    s = raw.strip()
    gtype = (meta.get("글 타입") or "")[:1].upper()
    if gtype == "C" and re.match(r"^Q\.", s):
        return (0, len(raw))
    if gtype == "A" and "→" in raw and "?" in raw.split("→", 1)[0]:
        return (0, raw.index("→"))
    return None

def in_exception(span, start, end) -> bool:
    return bool(span) and start >= span[0] and end <= span[1]


# ---------------------------------------------------------------- 사전 점검 (2026-12-29)

RELATIVE_TIME = ["내년", "올해", "작년", "이번 달", "다음 달", "지난달",
                 "이번 주", "다음 주", "지난주", "오늘", "내일", "모레",
                 "이번 주말", "다음 주말"]
OFFICIAL_META_CUTOFF = "2026-12-30"

def _date10(v):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", v or "")
    return m.group(1) if m else ""

def png_size(path: Path):
    """PNG IHDR에서 (너비, 높이). PNG가 아니거나 못 읽으면 None."""
    try:
        head = path.read_bytes()[:24]
    except OSError:
        return None
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])

def resolve_thumbnail(meta: dict, base_dir):
    raw = (meta.get("대표 썸네일") or "").strip()
    if not raw:
        return None, ""
    rel = raw.split()[0].strip("`")
    candidates = []
    if base_dir:
        b = Path(base_dir)
        candidates += [b / rel, b.parent.parent / rel, b.parent / rel]
    candidates.append(Path(rel))
    for c in candidates:
        if c.exists():
            return c, rel
    return None, rel

# ---------------------------------------------------------------- 검사

def lint_text(text: str, source: str, base_dir=None):
    meta = parse_meta(text)
    threshold = fail_threshold(meta)
    rows = parse_lines(text)
    v = {"금지": [], "어미": [], "호흡": [], "사전": []}   # 공통 위반 목록

    # 1) 금지 표현·피동체·고정 문구 — 한 줄에 여러 번 나오면 그만큼 센다
    for no, kind, raw in rows:
        if kind in ("meta", "fence"):
            continue
        span = exception_span(raw, meta)
        for tag, name, rx in FORBIDDEN:
            for m in rx.finditer(raw):
                if in_exception(span, m.start(), m.end()):
                    continue
                v["금지"].append(
                    {
                        "line": no,
                        "tag": tag,
                        "detail": name,
                        "snippet": snippet(raw[max(0, m.start() - 18): m.end() + 24]),
                    }
                )

    # 1-2) 게이트 탐지 — 플레이스홀더·내부 경로·010 전화번호 (예외 구간 적용 없음)
    for no, kind, raw in rows:
        if kind in ("meta", "fence"):
            continue
        for tag, name, rx in GATE:
            for m in rx.finditer(raw):
                v["금지"].append(
                    {
                        "line": no,
                        "tag": tag,
                        "detail": name,
                        "snippet": snippet(raw[max(0, m.start() - 18): m.end() + 24]),
                    }
                )

    # 2) 고정 소제목
    for no, kind, raw in rows:
        if kind != "heading":
            continue
        if (meta.get("글 타입") or "")[:1].upper() == "C" and re.match(r"^#+\s*Q\.", raw.strip()):
            continue
        for fixed in FIXED_HEADINGS:
            if fixed in raw:
                v["금지"].append(
                    {
                        "line": no,
                        "tag": "소제목",
                        "detail": f"고정 소제목 '{fixed}' — 글마다 다른 말투로",
                        "snippet": snippet(raw),
                    }
                )

    # 3) 본문 문단 묶기 (빈 줄로 끊고, 표·목록·제목·고지는 문단을 끊는 구조물)
    paragraphs, buf = [], []
    for no, kind, raw in rows:
        if kind == "body":
            buf.append((no, raw.strip()))
            continue
        if buf:
            paragraphs.append(Para(buf))
            buf = []
    if buf:
        paragraphs.append(Para(buf))

    # 4) 어미 3연속 + 문단 호흡 + 동일 어근 반복
    # 문단별 문장을 줄 번호와 함께 모아, 제목 위치와 합쳐 문서 순서로 다시 세운다
    sentence_events = []
    for para in paragraphs:
        sentences = para.sentences()
        # 문단 호흡
        n_sent = len(sentences)
        length = len(re.sub(r"\s+", "", para.text))
        if n_sent >= BREATH_MAX_SENTENCES or length >= BREATH_MAX_CHARS:
            reasons = []
            if n_sent >= BREATH_MAX_SENTENCES:
                reasons.append(f"{n_sent}문장")
            if length >= BREATH_MAX_CHARS:
                reasons.append(f"{length}자")
            v["호흡"].append(
                {
                    "line": para.parts[0][0],
                    "tag": "호흡",
                    "detail": f"{'·'.join(reasons)} 한 덩어리 — 1~2문장마다 빈 줄",
                    "snippet": snippet(para.text),
                }
            )
        sentence_events.extend(sentences)

    for no, sent in sentence_events:
        if (meta.get("글 타입") or "")[:1].upper() == "C" and sent.strip().startswith("Q."):
            continue
        for stem, forms in repeated_stems(sent):
            v["금지"].append(
                {
                    "line": no,
                    "tag": "반복",
                    "detail": f"동일 어근 '{stem}' 반복 ({' / '.join(forms[:3])})",
                    "snippet": snippet(sent),
                }
            )

    # 5) 어미 3연속 — 제목에서 리듬을 끊고, 표·목록은 세지 않는다
    all_events = sorted(
        [("heading", no, None) for no, kind, _ in rows if kind == "heading"]
        + [("sentence", no, s) for no, s in sentence_events],
        key=lambda e: e[1],
    )
    run, runs = [], []
    for kind, no, sent in all_events:
        if kind == "heading":
            if run:
                runs.append(run)
            run = []
            continue
        if spoken_ending(sent):
            run.append((no, sent))
        else:
            if run:
                runs.append(run)
            run = []
    if run:
        runs.append(run)
    for r in runs:
        if len(r) >= ENDING_RUN_MIN:
            v["어미"].append(
                {
                    "line": r[0][0],
                    "tag": "어미",
                    "detail": f"'~해요'체 {len(r)}문장 연속 (라인 {r[0][0]}~{r[-1][0]}) — "
                              f"'~합니다'·명사형 종결 섞기",
                    "snippet": snippet(r[0][1]),
                }
            )


    # 6) 사전 점검 — 시제 경고 · 썸네일 규격 · 공식 기간 원문 메타
    pub = _date10(meta.get("발행 예정일"))
    written = _date10(meta.get("작성일"))
    if pub and pub != written:
        in_reflect = False
        for no, kind, raw in rows:
            if kind == "heading" and "반영" in raw:
                in_reflect = True
            if in_reflect or kind in ("meta", "fence"):
                continue
            for term in RELATIVE_TIME:
                if term in raw:
                    v["사전"].append({"line": no, "tag": "시제",
                        "detail": f"'{term}' — 발행 예정일({pub}) 기준으로도 맞는지 확인",
                        "snippet": snippet(raw)})
    thumb_path, thumb_rel = resolve_thumbnail(meta, base_dir)
    if thumb_rel:
        if thumb_path is None:
            v["사전"].append({"line": 1, "tag": "썸네일",
                "detail": f"대표 썸네일 파일을 찾지 못함: {thumb_rel} — 규격 검사 생략",
                "snippet": thumb_rel})
        else:
            size = png_size(thumb_path)
            if size is None:
                v["사전"].append({"line": 1, "tag": "썸네일",
                    "detail": f"대표 썸네일이 PNG가 아니거나 읽을 수 없음: {thumb_rel}",
                    "snippet": thumb_rel})
            elif size != (1080, 1080):
                v["금지"].append({"line": 1, "tag": "썸네일",
                    "detail": f"대표 썸네일 규격 {size[0]}×{size[1]} — 1080×1080 필요",
                    "snippet": thumb_rel})
    official = (meta.get("공식 기간 원문") or "").strip()
    if written >= OFFICIAL_META_CUTOFF:
        if not official:
            v["금지"].append({"line": 1, "tag": "메타",
                "detail": "'- 공식 기간 원문:' 메타 없음 — 공식 기간 문구를 그대로 적거나 "
                          "'해당 없음(상시 — 사유)'/'해당 없음(후기 — 사유)' 예외 형식 사용",
                "snippet": "공식 기간 원문"})
        elif official.startswith("해당 없음") and not re.match(
                r"해당 없음\((상시|후기)\s*[—-]\s*\S", official):
            v["금지"].append({"line": 1, "tag": "메타",
                "detail": "공식 기간 원문 예외 형식 오류 — '해당 없음(상시 — 사유)' 또는 "
                          "'해당 없음(후기 — 사유)'로 적을 것",
                "snippet": snippet(official)})

    forbidden_total = len(v["금지"])          # 소제목·반복 포함
    warn_total = len(v["어미"]) + len(v["호흡"]) + len(v["사전"])
    status = "FAIL" if forbidden_total >= threshold else "PASS"
    return {
        "source": source,
        "forbidden": v["금지"],
        "ending": v["어미"],
        "breath": v["호흡"],
        "preflight": v["사전"],
        "forbidden_total": forbidden_total,
        "warn_total": warn_total,
        "status": status,
        "threshold": threshold,
        "meta": meta,
    }


# ---------------------------------------------------------------- 출력

def print_report(res) -> None:
    print(f"── {res['source']}")
    if res["forbidden"]:
        print(f"  [금지 표현·게이트 탐지] {len(res['forbidden'])}건")
        for it in sorted(res["forbidden"], key=lambda x: x["line"]):
            print(f"    {it['line']:>4}  [{it['tag']}] {it['detail']}")
            print(f"          …{it['snippet']}")
    if res["ending"]:
        print(f"  [어미 3연속] {len(res['ending'])}건")
        for it in res["ending"]:
            print(f"    {it['line']:>4}  [어미] {it['detail']}")
            print(f"          …{it['snippet']}")
    if res["breath"]:
        print(f"  [문단 호흡] {len(res['breath'])}건")
        for it in res["breath"]:
            print(f"    {it['line']:>4}  [호흡] {it['detail']}")
    if res.get("preflight"):
        print(f"  [사전 점검 경고] {len(res['preflight'])}건")
        for it in sorted(res["preflight"], key=lambda x: x["line"]):
            print(f"    {it['line']:>4}  [{it['tag']}] {it['detail']}")
            print(f"          …{it['snippet']}")
    if not (res["forbidden"] or res["ending"] or res["breath"] or res.get("preflight")):
        print("  지적 사항 없음")
    print(
        f"  요약: 금지 표현 {res['forbidden_total']}건 · 어미 연속 {len(res['ending'])}건 · "
        f"문단 호흡 {len(res['breath'])}건 · 사전 점검 경고 {len(res.get('preflight', []))}건 → {res['status']}"
    )
    if res["forbidden_total"] == 1 and res.get("threshold", 2) == 2:
        print("  ↳ 금지 표현 1건: 2026-12-22 이전 작성분 참고 경고 (2건부터 FAIL).")
    print()


# ---------------------------------------------------------------- 입력 처리

def targets_from(path: Path):
    """검사할 (표시 이름, 본문) 목록. json 발행 기록이면 제목과 원고 경로를 따라간다."""
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        out = [(f"{path} (title)", str(data.get("title", "")), None)]
        draft = data.get("draft")
        if draft:
            dp = Path(draft) if Path(draft).is_absolute() else path.parent.parent / draft
            if dp.exists():
                out.append((draft, dp.read_text(encoding="utf-8-sig"), dp.parent))
            else:
                print(f"안내: 기록이 가리키는 원고가 없습니다 — {draft}", file=sys.stderr)
        return out
    return [(str(path), path.read_text(encoding="utf-8-sig"), path.parent)]


def collect(args) -> list[Path]:
    files: list[Path] = []
    for a in args:
        p = Path(a)
        if p.is_dir():
            print("입력 오류: 폴더 전체 실행 금지 — 개별 원고 파일을 지정하세요. (GUIDE §4-3)",
                  file=sys.stderr)
            raise SystemExit(2)
        elif p.exists():
            files.append(p)
        else:
            print(f"입력 오류: 파일을 찾을 수 없습니다 — {a}", file=sys.stderr)
            raise SystemExit(2)
    if not files:
        print("입력 오류: 검사할 파일이 없습니다.", file=sys.stderr)
        raise SystemExit(2)
    return files


def main(argv) -> int:
    if argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return 0
    args = [a for a in argv[1:] if not a.startswith("-")]
    if not args:
        print("사용법: python3 tools/lint_style.py <원고.md | 발행기록.json>  (개별 파일 지정 전용, 인자 없는 폴더 전체 실행 금지 — GUIDE §4-3)",
              file=sys.stderr)
        return 2

    results = []
    for path in collect(args):
        for name, text, base_dir in targets_from(path):
            results.append(lint_text(text, name, base_dir))

    for res in results:
        print_report(res)

    failed = [r for r in results if r["status"] == "FAIL"]
    if failed:
        print(f"FAIL: {len(failed)}/{len(results)}건이 금지 표현 기준(작성일 2026-12-23 이후 1건·이전 2건) 이상입니다. "
              f"고친 뒤 다시 돌리고 REVIEW.md 검수로 넘기세요. (GUIDE §3-4)")
        return 1
    warn_only = sum(1 for r in results if r["forbidden_total"] or r["warn_total"])
    print(f"PASS: {len(results)}건 검사 완료"
          + (f" · 지적 {warn_only}건은 위 목록에서 확인하세요." if warn_only else "."))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
