# REVIEW — 2026-12-29 대한항공 모닝캄 클럽 최종 검수 — **`hold`** (HOLD 조건 미해제 · 마스킹 회원정보 사진 미반영)

- 대상 초안: `blog/drafts/2026-12-29-koreanair-morning-calm-club.md` (커밋 `6360198`, 2026-12-26 15:27 KST)
- 판정: **hold** (보류 — `scheduled-actions/🔍-체크인프로모-초안-자동-검수/action.md` 5번 HOLD 조건 **미해제**. 초안 검수는 완료했지만 **`pass`·예약 발행 전환 금지**. 마스킹 회원정보 사진 반영을 확인한 뒤 재검수)
- 누적 revise 횟수: **0/3** (원고 메타 `- revise 횟수: 0/3` · 1차 `REVIEW_PRE` `PASS` 무가산 · 이번 `hold` 무가산. 아래 수정 지시는 사진 대기 중 선반영용이며, 반영본 재푸시 시 `REVIEW_PRE` → `REVIEW.md` 재검수로 확인)

- 검수자: 찐빵이 (정진주 님 비서)
- 검수 시각: 2026-12-26T15:45:00+09:00
- 기준 문서: `GUIDE.md` 커밋 `97ed02a` (2026-12-24 14:32) — 직전 검수(`3e5c6cb`) 이후 `GUIDE.md` 변경 **0건**. `tools/lint_style.py` `dc9943d` (2026-12-23). §3-0·§3-A(C형)·§2-3(4타입)·§3-1·§3-2·§3-3·§3-4·§3-6·§4-3·§5 체크리스트 기준으로 대조.
- 받은 커밋: `d68eff7` `review(pre): Gemini API 체크인프로모 1차 사전 검수 REVIEW_PRE.md (1편)` (12-26 15:25) ← `6360198` `초안: 대한항공 모닝캄 클럽 자격·혜택 (12-29 정기-오전 C형, hold — 사진 반영 전 예약 금지)` (12-26 15:27). `git status` clean · origin main = `d68eff7`.
- **REVIEW_PRE 게이트**: `d68eff7`의 `2026-12-29-koreanair-morning-calm-club.md` (`6360198`) **`PASS`** (12-26 15:25 KST, Gemini API `gemini-3.5-flash`) ✓ → 2차 최종 검수 진행(초안 검수 가능, 판정은 HOLD 확인 결과에 따름).
- **공식 원문 재대조**: 2026-12-26 15:35~15:50 KST 대한항공 공식 등급 안내(영문) `koreanair.com/contents/skypass/benefits/tier/morning-calm` · `morning-calm-select`, 마일리지 통합 안내 `oneskypass.koreanair.com/contents/merger` · `asiana-miles` · `asiana-tier/matching` · `conversion`, 대한항공 뉴스룸(2025-09-30·2026-09-15)·연합뉴스(2026-12-13)를 열어 본문 수치를 1:1 대조했습니다(§3-3).
- **이 커밋은 루트 `REVIEW.md`만 변경합니다.** 초안·`REVIEW_PRE.md`·`RESEARCH.md`·`GUIDE.md`·`posts/`·`images/`·`tools/`·`scheduled-actions/`는 읽기만 했습니다.

- 메타: 발행 예정일 `2026-12-29` · 슬롯 `정기-오전` · 상태 **`hold`** · 글 타입 `C` · 타입 변경 사유 없음(원래 C 배정대로 작성) · 쇼핑커넥트 `여권지갑 (C형 말미 1건)` · revise 횟수 `0/3` · 조회 기준일 `2026-12-21`
- 제목: `대한항공 모닝캄 클럽 자격·혜택, 아시아나 통합 후` (28자, 공백 제외 22자)

---

## HOLD 조건 확인 (최우선 · `action.md` 5번)

> **규칙 원문**: “**대한항공 모닝캄 클럽** 편은 `2026-12-22` 송지민 님 마스킹 회원정보 사진 반영 전까지 **`hold`**(초안 검수는 가능하나 `pass`/예약 발행 전환 금지)로 유지합니다. 사진 전달·반영 확인 후 해제합니다.”

| 확인 항목 | 실제 상태 | 판정 |
| --- | --- | --- |
| 초안 메타 `- 상태:` | **`- 상태: hold`** (초안 12행, `6360198`) · 커밋 메시지에도 `hold — 사진 반영 전 예약 금지` 표기 ✓ | 반영됨 — 유지 |
| 본문 사진 자리표시자 | **없음.** 본문 이미지는 36행 `[본문 이미지: blog-koreanair-morning-calm-club-body.png]` 한 곳뿐이고, 메타 5행도 `제작 인포그래픽, 예약 발행 직전 실삽입`으로 적혀 있음. 마스킹 회원정보 사진을 위한 자리표시자·캡션·안내 문구 없음 | **미반영** |
| `images/` 실제 파일 | 12-26 15:27 추가분은 `blog-koreanair-morning-calm-club-thumbnail.png`(1080×1080) · `blog-koreanair-morning-calm-club-body.png`(1080×1350, **제작 인포그래픽 ‘모닝캄 자격 조건’** — 회원정보 화면 아님) **2장뿐**. `images/` 전체·`git log --all`(모닝캄·마스킹·회원정보 검색 → `6360198`·`b02c539` 2건뿐) 어디에도 **모닝캄 등급 회원정보 마스킹 사진 파일 없음** | **미반영** |
| `posts/` 기록 | `posts/2026-12-29-koreanair-morning-calm-club.json` 없음(예약 발행 기록 없음) ✓ | 정상(예약 전) |
| `RESEARCH.md` 편성 상태 | 12-21 우선 편성 3번 `[초안 작성 가능 · 사진 반영 전 최종 발행/예약 HOLD]` · “**사진 수령·반영 후** `REVIEW_PRE.md` PASS → `REVIEW.md` 최종 `pass` 확인 → 예약 발행” · “**사진이 오지 않으면 12-29 10:00 슬롯은 비워 두고 다음 빈 슬롯으로 순연**” | 유지 |

- **결론**: 마스킹 회원정보 사진이 저장소에 반영되지 않았고(전달 예정일 `2026-12-22` 경과, 검수 시점 12-26 15:45), 초안은 `hold` 상태 그대로입니다. **HOLD 조건 미해제 → 판정 `hold`. `pass`·예약 발행 전환 금지.** 본문·팩트·서식은 아래와 같이 대부분 기준을 충족하지만, 사진 반영 확인 전에는 `pass`로 바꾸지 않습니다.
- **사진이 아직 오지 않아 12-29 10:00 슬롯은 비어 있는 상태**입니다(`RESEARCH.md` 기준 — `posts/` 0건). 사진 미도착이 이어지면 12-29 10:00 슬롯은 비우고 다음 빈 슬롯으로 순연하는 절차가 이미 정해져 있습니다.

---

## 항목별 결과

| 항목 | 결과 | 내용 |
| --- | --- | --- |
| **HOLD 조건** | **hold** | 위 “HOLD 조건 확인” — `- 상태: hold` ✓ · 마스킹 회원정보 사진 미반영(본문 자리표시자·`images/` 파일·git 이력 모두 없음) → `pass`/예약 발행 금지 |
| 중복 | pass | `posts/`·`blog/drafts/`에 모닝캄 등급·혜택 글 없음(신규). 대한항공 기발행 3편(12-16 고마쓰·뉴어크 쿠폰, 12-23 보너스 핫픽, 12-25 코리아그랜드세일)은 모두 항공권 할인 프로모션으로 각도가 다름 · 12-08 라이프타임·11-29 가족 합산은 X 시절 레거시 기록(posts 레거시 JSON, 블로그 발행 글 아님) |
| 외부 링크 | pass | 본문 `http/https`·도메인·`@checkinpromo`·타 사이트·쿠팡파트너스·`내돈내산`·CTA 박스 **0건** (grep 확인) |
| 쇼핑커넥트 | pass | 카드·포인트·일반 정보 글이므로 **쇼핑커넥트** 대상(§3-6) · 메타 8행 `- 쇼핑커넥트: 여권지갑 (C형 말미 1건)` ↔ 142행 `[쇼핑커넥트 카드: 여권지갑]` 1건 · 140행 `(✈️ 공항에서 여권과 탑승권을 한 번에 꺼내려면 여권지갑 하나가 편하더라고요.)` 괄호+이모지 브릿지(판매 유도·가격 단정 없음) → 144~146행 참고 경로 2줄 순서 ✓ · **여행 커넥트 0건**(동시 삽입 없음) · 상품이 주제(공항·대한항공 등급)와 이어지는 여행 실용품 ✓ |
| 커넥트 중복 | pass | `posts/` 최근 7편 쇼핑커넥트 = 여행 세면 파우치(12-27 17:10)·보조배터리 파우치(12-27 10:20)·여행용 슬리퍼(12-26 16:40)·여행용 멀티 어댑터(12-26 09:50)·수면 안대(12-25 19:30)·캐리어 압축팩(12-25 17:20)·보조배터리 파우치(12-25 13:30) → **여권지갑 없음** · 직전 여권지갑은 12-24 16:50 에바항공(그 뒤 9편, 최근 7편 밖) · 미발행 초안 3편(12-28 김해·나고야, 12-29 에어부산)은 모두 여행 커넥트 → 같은 카테고리 2회·같은 상품명 중복 없음 ✓ |
| 썸네일 | 권장 보완 | `images/blog-koreanair-morning-calm-club-thumbnail.png` **1080×1080 RGB** 실물 확인 — 짙은 남색 바탕+모서리 원 2개+밑줄 위 **`모닝캄 5만 마일` 한 줄만 크게**(§3-2 글자 축소 `5a5f4be`) ✓ · 배지·마감일·요약 문구·제목 전체 반복·작은 글씨·그래프·화살표 없음 ✓ · 숫자 `5만 마일`은 본문 20·24행과 일치 ✓ · 다만 직전 5편 중 **PP카드 김해(12-28, 남색 그라데이션+모서리 원+가운데 흰 한 줄+밑줄)** 와 구도 골격이 가까워 비중복 원칙(§3-2·§3-0 ④)상 보완 권장 → 수정 지시 6 |
| 본문 이미지 | pass (HOLD 대상) | `images/blog-koreanair-morning-calm-club-body.png` **1080×1350 RGB** 제작 인포그래픽(`모닝캄 자격 조건` 5행: 취득 5만 마일(대한항공 3만+) / 또는 탑승 80포인트 / 유지 2년마다 3만 마일 / 라운지 2년간 4회 / 수하물 1개 추가(미주 일반석 제외)) — C형 허용(인포그래픽) ✓ · 표 없음(C형)이라 표·요약 인포그래픽 중복 아님 ✓ · 36행 `[본문 이미지: blog-koreanair-morning-calm-club-body.png]`(폴더 경로 없는 파일명, lint 게이트 0) ✓ · **단, 마스킹 회원정보 사진이 아니라 인포그래픽 → HOLD 근거** · `유지 2년마다 3만 마일`은 유지 3갈래 중 하나만 적어 보완 권장(수정 지시 7) |
| 제목 | pass | 28자(공백 제외 22자), 명사형 종결 `…아시아나 통합 후`, `~해요/~예요/~이에요/~합니다` 서술형 종결 0건·상투구 없음 (§3-4 0항·§5-12) · RESEARCH 권장 제목(안)과 동일 |
| 제목 수치 | 해당 없음 | 제목에 수치·마감일 없음 |
| 문단 호흡 | pass | 1~2문장마다 빈 줄 (`lint_style.py` 문단 호흡 0건) · 조건 3개 이상은 불릿 3줄(46~50행) (§3-2) |
| 문체·어미 | pass | `~합니다`·`~해요`·`~예요`·명사형 종결 섞임, 피동·번역투·과장·AI 예고 표현 없음 (§3-4 1·2·4항) |
| 금지 표현 | **revise** | `lint_style.py` **FAIL 1건** — 138행 `아시아나 등급이 넘어온 분은 남은 자격 기간부터 확인하는 편이 낫습니다.` 의 `~편이 낫다`(`편이 좋아요 / 편이 안전해요` 금지, §3-4 6항) → 수정 지시 1 |
| 게이트 3종 | pass | 미완성 플레이스홀더(`○○`·`TBD`)·내부 경로·`010` 전화번호 패턴 **0건** (lint 게이트 탐지 없음) |
| 조회 기준일 | pass | 34행 `(2026년 12월 21일 조회 기준)` 괄호 표기 **1회**, 도입부 고정 문장 없음 (§3-4 3항) · 메타 7행 `- 조회 기준일: 2026-12-21` |
| 소제목 | pass | C형 — `Q.` 단독 질문 6줄(16·38·56·78·94·118행), 고정·유도형 소제목 없음 (§3-4 4항) |
| 글 타입·구조 | pass | 메타 `- 글 타입: C` ✓ · 첫머리 **핵심 질문 1문장+즉답**(16~18행 `Q. …되나요? / 아닙니다.`) → **Q&A 6개**(4~6개 기준 ✓) → **표 없음** ✓ · Q&A 안 숫자·조건 비교(Q1 40회 vs 80회, Q2 5만 vs 3만, Q6 모닝캄 2년 4회 vs 셀렉트 동반) ✓ · 질문 문장 외 핵심 수치·조건 **볼드 10곳**(5만 마일 안에 대한항공 탑승 3만 마일 이상 / 80포인트 / 2년 / 1개 추가 / 2년간 총 4회 / 모닝캄 / 모닝캄 셀렉트 / 10년간 따로 / 전량 전환 / 10만 마일) ≥3 ✓ · 말미 커넥트(142행) → 참고 경로 2줄(144~146행) ✓ (§3-A C형) |
| 경계일 예시 | 해당 없음 | 상시 등급 안내 글(기간·체크아웃 경계 없음). C형은 “기간·체크아웃 경계 있을 때만” 적용 (§3-A) |
| 타입 반복 | 참고(위반 없음) | 아래 “글 타입 시퀀스 재계산” — `hold` 제외 판정 집합에서 이 초안은 빠짐. 후보를 창에 넣어도 직전 1편(A)과 타입이 달라 연속 아님, 후보 타입 C 2회로 최대 2회 이내. 창의 A 3회는 사전 예외 기록분(RESEARCH) |
| 볼드·서식 | pass | 본문 볼드 **10곳**(≥3) · 표 없음(C형) · 10% 초과 할인율·수치 없음 · 할인 코드 없음(해당 없음) |
| 손익 결론 | pass | 134~138행 — `모닝캄은 대한항공을 꾸준히 타는 사람에게 맞는 등급입니다` / `카드 마일만 쌓는 분에게는 문턱이 높습니다` / `아시아나 등급이 넘어온 분은 남은 자격 기간부터 확인…` (누구에게 맞는지 바로 답함, §3-0 ③) |
| 원문 팩트 대조 | pass (걸림돌 2건 보완) | 자격 5만 마일·3만 KE / 80포인트 / 유지 3갈래 / 수하물 1개 추가·미주 일반석 제외·국내 무게제 10kg / 라운지 2년 4회 / 사전 좌석 선택 무료·엑스트라 레그룸·전방 선호좌석 제외 / 아시아나 매칭 5단 / 10년 별도 운영·전환 1:1·1:0.82·전량·취소 불가 / 셀렉트 10만 마일·140포인트·일반회원 직접 승급 불가 — **전부 공식 원문과 1:1 일치**(아래 증거). 라운지 좌석 상황 제한·사전 예약(수정 지시 3)과 셀렉트 라운지 동반 조건(수정 지시 4) 누락은 보완 지시 |
| 슬롯·발행 | **hold** | `정기-오전` · `2026-12-29` — RESEARCH 편성(12-29 10:00)과 일치, `- 상태: hold` · 사진 반영 전 `pass`·예약 금지 |
| 개인정보 | pass | 실명·전화·주소·회원번호·예약번호 0건 · 마스킹 사진 자체가 아직 없음 |
| 4대 상위 원칙 | pass(② 보완 2건) | ① 실거래 1:1 — 제도 안내 글로 구매 단가 없음, 비교 조건(마일/포인트/탑승 기준, 1:1·1:0.82) 양쪽 공식 원문으로 명시 ② 혜택·걸림돌 동시 표기 — 미주 일반석 제외·엑스트라 레그룸 제외·카드 실적 제외·전량/취소 불가·일반회원 직접 승급 불가 표기 ✓, 라운지 좌석 제한·셀렉트 동반 조건 2건 누락(수정 지시 3·4) ③ 필요한 사람 기준 손익 결론 ✓ ④ 썸네일·제목·서식 정합 — 할인액 오표기 0, 제목 명사형, 썸네일 구도 보완 권장(수정 지시 6) |

---

### 원문 대조 증거 (2026-12-26 15:35~15:50 KST · 대한항공 공식 페이지 재확인)

**① 비교 조건 원문 증거 (원고 직접 인용 ↔ 공식 원문)**

- 원고 20행 `**5만 마일 안에 대한항공 탑승 3만 마일 이상**이 들어 있어야 합니다.` ↔ 공식 `50,000 miles accrued — If you have earned 30,000 miles or more from boarding Korean Air flights, the remaining mileage can be earned with partners.` ✓
- 원고 28·30·32행 `대한항공 탑승 **80포인트**를 채우면 됩니다.` · `국내선은 1회 1포인트, 국제선은 1회 2포인트예요.` · `국제선만 타면 40회, 국내선만 타면 80회가 필요합니다.` ↔ 공식 `80 points from the number of flights with Korean Air — One domestic flight within Korea equals one point, and one international flight equals two points.` ✓ (80÷2=40회 · 80÷1=80회 산술 일치)
- 원고 40~42행 `자격 기간은 **2년**입니다.` · `2년마다 다시 채워야 해요.` ↔ 공식 `Every 2 years from the date of becoming a SKYPASS member` ✓
- 원고 46~50행 유지 3갈래 ↔ 공식 `Condition 1 — 30,000 miles accrued (If you have earned 20,000 miles or more from boarding Korean Air flights, the remaining mileage can be earned with partners)` · `Condition 2 — 30,000 miles accrued and 30 points from boarding Korean Air flights` · `Condition 3 — 40 points from the number of flights with Korean Air` ✓
- 원고 54행 `취득할 때 5만 마일, 유지할 때 3만 마일이라 유지 쪽이 가볍습니다.` ↔ 공식 취득 50,000 / 유지 30,000 ✓
- 원고 82~86행 `골드는 **모닝캄**, 다이아몬드는 신설 **모닝캄 셀렉트**` · `기간제 다이아몬드 플러스도 모닝캄 셀렉트` · `평생 다이아몬드 플러스는 모닝캄 프리미엄, 플래티늄은 밀리언 마일러` ↔ oneskypass 등급 매칭 `Gold → Morning Calm Club` · `Diamond → Morning Calm Select Club (To be newly established)` · `Diamond Plus (Limited Term) → Morning Calm Select Club` · `Diamond Plus → Morning Calm Premium Club` · `Platinum → Million Miler Club` ✓
- 원고 88·90행 `양쪽 등급이 다 있으면 높은 쪽이 남습니다.` · `기존 자격 유효기간은 그대로 유지돼요.` ↔ 공식 `the higher tier between i) the matching tier … and ii) your existing Korean Air membership tier will be your final tier` · `the existing Elite membership period will remain the same` ✓
- 원고 104행 `복합결제는 최소 100마일부터 운임의 40%까지 됩니다.` ↔ 공식 `Cash and Miles — When purchasing a Korean Air ticket, you can pay with miles for a minimum of 100 miles up to 40% of the fare` ✓
- 원고 112·114행 `탑승 적립은 1대 1, 제휴 적립은 1대 0.82로 바뀌어요.` · `제휴 10,000마일을 넘기면 8,200마일이 됩니다.` ↔ 공식 conversion `Flight accrued mileage 100 miles Asiana → 100 miles SKYPASS` · `Partner accrued mileage 100 miles Asiana → 82 miles SKYPASS` · 뉴스룸(2026-09-15) `탑승 적립마일 1대 1, 제휴 적립마일 1대 0.82` ✓
- 원고 122·126행 `모닝캄 자격 기간 중 대한항공과 스카이팀 탑승 **10만 마일**이 필요해요.` · `탑승 140포인트로 가는 길도 있어요.` ↔ Select 공식 `Upon meeting one of the conditions below during your Morning Calm qualification period … Korean Air (including SkyTeam member airlines) … 100,000 miles or more` · `Earn 140 points or more from boarding Korean Air flights` ✓
- 원고 128행 `일반회원에서 바로 셀렉트로 뛰는 길은 없습니다.` ↔ Select 공식 `you cannot be upgraded directly from a SKYPASS member to a Morning Calm Select member` ✓
- 원고 80행 `2026년 12월 17일 통합과 함께 자동으로 맞춰졌습니다.` ↔ oneskypass `Korean Air and Asiana Airlines mileage will be integrated on December 17, 2026` · `Existing Asiana Airlines elite members will be granted Korean Air elite member status corresponding to their respective tiers` ✓

**② 걸림돌 원문 증거 (원고 직접 인용 ↔ 공식 원문)**

- 원고 22·24행 `카드나 제휴사로 모은 마일만 5만 마일이면 자격이 안 돼요.` · `나머지 2만 마일은 제휴사 실적으로 채울 수 있습니다.` ↔ 공식 `If you have earned 30,000 miles or more from boarding Korean Air flights, the remaining mileage can be earned with partners.` ✓
- 원고 52행 `못 채우면 일반회원으로 내려갑니다.` ↔ 공식 `Otherwise you will become a SKYPASS member.` ✓
- 원고 60·62·64·66행 `위탁 수하물이 **1개 추가**돼요.` · `일반석은 23kg 한 개가 더 붙습니다.` · `다만 미주 노선 일반석은 추가 수하물에서 빠집니다.` · `국내선 무게제 노선은 10kg 추가예요.` ↔ 공식 `Economy Class passengers are allowed one additional bag weighing up to 23 kg. (Economy Class passengers on Americas routes are excluded.)` · `Additional 10 kg allowed on routes that apply the baggage weight system used on domestic flights in South Korea` · `Not applicable for Economy Class routes to and from the Americas.` ✓
- 원고 68·70·72행 `대한항공 직영 프레스티지 라운지는 **2년간 총 4회** 들어갑니다.` · `대한항공 편명 탑승일, 출발 공항에서만 써요.` · `전용 짐 부치는 곳과 수하물 우선 처리도 붙습니다.` ↔ 공식 `Korean Air Prestige Lounge access — A total of 4 times over 2 years` · `Lounge access is available at the origin airport on the day of boarding Korean Air (flight number starting with KE)` · `Morning Calm bag-drop counter` · `Priority handling of checked baggage — When flying with Korean Air` ✓ — **다만 `access may be restricted depending on lounge seat availability` · `You can book your desired lounge entry date and time in advance` 문구 누락 → 수정 지시 3**
- 원고 74·76행 `국제선 일반석 사전 좌석 선택은 무료예요.` · `엑스트라 레그룸과 전방 선호좌석은 제외입니다.` ↔ 공식 `Advance seat selection in Economy Class for international flights free of charge — standard seat free of charge regardless of the Economy Class ticket fare. (Extra legroom seats and front zone seats are excluded.)` ✓
- 원고 96·98행 `합쳐서 쓰지는 못합니다.` · `아시아나 마일리지는 통합일부터 **10년간 따로** 운영돼요.` ↔ 공식 `the two types of mileage cannot be combined for a single award` · `Asiana Club mileage will be operated separately for 10 years after the integration` · `transferred to the Korean Air account as 'Asiana Mileage' with its existing balance and validity period` ✓ — **유효기간 유지(연장 아님) 문구 누락 → 수정 지시 5**
- 원고 100·102행 `대한항공 운항 노선에서 기존 아시아나 기준으로 보너스 항공권을 끊을 수 있습니다.` · `일반석과 프레스티지석, 좌석 승급이 대상이에요.` ↔ 공식 `Korean Air Economy Class and Prestige Class award ticket` · `Economy Class → Prestige Class seat upgrade award` · `use awards on all Korean Air routes according to the existing Asiana Airlines redemption table` ✓
- 원고 106·108행 `제휴 항공사 보너스는 안 돼요. 스카이팀 제휴사도 마찬가지입니다.` ↔ 공식 `Awards are available only for routes operated by Korean Air and are not available for SkyTeam or non-SkyTeam partner airlines.` ✓
- 원고 110·116행 `전환하면 합칠 수 있지만 **전량 전환**만 됩니다.` · `전환 뒤에는 취소가 안 됩니다.` ↔ 뉴스룸(2025-09-30) `전환 시에는 보유 마일리지 전량을 전환 신청해야 한다` · 공식 `cancellation is not possible after conversion` ✓
- 원고 124행 `카드와 제휴 적립은 이 10만 마일에 들어가지 않습니다.` ↔ 공식 `Mileage accrued from non-SkyTeam partner airlines, credit cards, and promotional events is excluded from the qualification criteria.` ✓ (문구 명확화 권장 → 수정 지시 8)
- 원고 130행 `셀렉트는 프레스티지 라운지에 동반 1명을 데려갈 수 있어요.` ↔ 공식 `You can bring one passenger who is flying with Korean Air or Sky Team member airlines. However, beginning in Apr, 2025, if a lounge directly operated by Korean Air is not offered, you can only bring a passenger who is traveling on the same flight.` ✓ — **동반 조건 누락 → 수정 지시 4**
- 원고 132행 `모닝캄은 2년 4회, 셀렉트는 동반까지 되는 점이 다릅니다.` ↔ 공식 Morning Calm `A total of 4 times over 2 years` · Select `you can bring one passenger` ✓

**③ 독자 확인 테스트** — 이 글만 보고 본인 등급을 판정하면 ① 취득은 5만 마일(대한항공 탑승 3만 마일 포함) 또는 탑승 80포인트(국내 1·국제 2) ② 유지 3갈래와 미충족 시 일반회원 ③ 수하물 1개 추가(일반석 23kg·미주 일반석 제외·국내 무게제 10kg) ④ 라운지 2년 4회(KE 편명·탑승일·출발 공항) ⑤ 사전 좌석 선택 무료(엑스트라 레그룸·전방 선호좌석 제외) ⑥ 아시아나 매칭 5단·유효기간 유지·양쪽 등급 중 높은 쪽 ⑦ 아시아나 마일리지 10년 별도·합산 불가·전환 1:1/1:0.82·전량·취소 불가 ⑧ 셀렉트 10만 마일/140포인트·일반회원 직접 승급 불가 — 화면에서 막히는 항목은 위 수정 지시 3·4(라운지 제한·동반 조건) 보완 후 없음 ✓

---

### 글 타입 시퀀스 재계산 (§2-3 · 2026-12-26 15:40 KST)

- 메타 `- 글 타입: C` — 변경 없음(타입 변경 사유 없음).
- 판정 집합(§2-3: `posts/*.json` type 보유분 + `blog/drafts/` `- 글 타입:` 보유분, **`hold`·`폐기` 제외**, 같은 slug 1건, 발행 예정일→실제/슬롯 대표 시각 오름차순, 슬롯 대표 시각 정기-오전 10:00·특별-낮 13:30·정기-오후 17:00·특별-저녁 20:00, D형 투명):
  - 12-24 12:22 제주항공 80% **D** (`posts/2026-12-24-jejuair-80-sale.json`, `type: D`) → **D 투명 처리**
  - 12-25 10:10 캐세이퍼시픽 **A** (posts `publish_at` 10:10 · draft `- 글 타입: A`)
  - 12-25 17:20 IHG **A**
  - 12-25 19:30 NOL 현대카드 **A**
  - 12-27 10:20 에어서울 제주 **A**
  - 12-28 10:00 PP카드 김해 **C** (draft, 정기-오전 → 10:00)
  - 12-28 17:00 PP카드 나고야 **A** (draft, 정기-오후 → 17:00)
  - 12-29 17:00 에어부산 **A** (draft, 정기-오후 → 17:00)
  - **이 초안(모닝캄 C·12-29 정기-오전)은 `- 상태: hold` → 판정 집합 제외** (§2-3 제외 규정)
- 판정 집합 기준 **직전 1편 = PP카드 나고야 A (12-28 17:00)** → 후보 **C**는 `직전 1편 연속 금지` 해당 없음 ✓
- 후보가 hold 해제되어 12-29 10:00에 그대로 들어올 경우 **후보 포함 최근 5편** = `[NOL A (12-25 19:30), 에어서울 A (12-27 10:20), 김해 C (12-28 10:00), 나고야 A (12-28 17:00), 모닝캄 후보 C (12-29 10:00)]` → **A 3 · C 2**. 후보 타입 C는 2회로 `동일 타입 최대 2회` 이내 ✓, A 3회는 3회 예외 상한에 해당하며 사유(12-25 A 4편 유산 — 특별편·초긴급 삽입으로 불가피하게 생긴 인접 연속)가 `RESEARCH.md` 12-21 편성표에 사전 기록돼 있음.
- **조치**: 타입 변경 지시 없음(§4-2·§4-3). `hold` 해제 시점에 판정 집합이 바뀔 수 있으므로 재검수 때 다시 계산합니다.

---

## 수정 지시

> 아래는 **HOLD 해제(마스킹 회원정보 사진 반영)·재검수 전에 미리 반영해 둘 항목**입니다. 반영본을 재푸시하면 `REVIEW_PRE` → `REVIEW.md` 재검수로 확인합니다. 반영본에서도 사진이 확인되지 않으면 계속 `hold`입니다. (`- 상태:`는 사진 반영 확인 전까지 `hold` 유지 — `[meta-only]`로 `초안` 되돌리지 않습니다.)

**필수 (린트 FAIL · 원칙 ② 걸림돌 누락)**

1. **금지 표현 1건 — 138행 (`§3-4 6항` · `lint_style.py` FAIL 1건)**
   - `아시아나 등급이 넘어온 분은 남은 자격 기간부터 확인하는 편이 낫습니다.` → `~편이 낫다`는 금지 목록(`편이 좋아요 / 편이 안전해요`) 정규식에 걸립니다.
   - 예: `아시아나 등급이 넘어온 분은 남은 자격 기간부터 확인하면 됩니다.` / `아시아나 등급이 넘어온 분은 본인 계정의 남은 자격 기간부터 챙겨 보면 됩니다.`
   - 반영 후 `python3 tools/lint_style.py blog/drafts/2026-12-29-koreanair-morning-calm-club.md` → **FAIL 0건(PASS)** 확인.
2. **첫 질문 오타 — 16행**
   - `Q. 마일 5만 마일을 모으면 바로 모닝캄이 되나요?` → `마일` 중복. `Q. 5만 마일을 모으면 바로 모닝캄이 되나요?`
3. **라운지 이용 제한·사전 예약 누락 — 68~70행 (`원칙 ②` · `§3-0 2항`)**
   - 공식 원문 `access may be restricted depending on lounge seat availability` · `You can book your desired lounge entry date and time in advance` 가 빠져 있습니다.
   - 70행 뒤에 한 줄 추가: `다만 라운지 좌석 상황에 따라 이용이 제한될 수 있고, 원하는 날짜와 시간을 미리 예약할 수도 있습니다.`
4. **모닝캄 셀렉트 라운지 동반 조건 누락 — 130행 (`원칙 ②` · `§3-0 2항`)**
   - `셀렉트는 프레스티지 라운지에 동반 1명을 데려갈 수 있어요.` → 공식 `You can bring one passenger who is flying with Korean Air or Sky Team member airlines. However … if a lounge directly operated by Korean Air is not offered, you can only bring a passenger who is traveling on the same flight.`
   - 예: `셀렉트는 프레스티지 라운지에 대한항공이나 스카이팀 항공 탑승객 1명을 동반할 수 있어요. 대한항공 직영 라운지가 없는 공항에서는 같은 항공편 탑승객만 동반됩니다.`

**권장 (사진 대기 중 함께 반영)**

5. **아시아나 마일리지 유효기간 — 98~100행 (`원칙 ②`)**: `**10년간 따로** 운영돼요` 옆에 `마일리지 유효기간은 연장되지 않고 기존 만료일 그대로입니다` 한 줄 보완 권장(공식 `with its existing balance and validity period` · `the mileage validity remains the same as before`).
6. **썸네일 구도 비중복 (`§3-2` · `5a5f4be`)**: 직전 5편 중 PP카드 김해(12-28, 남색 그라데이션+모서리 원+가운데 흰 한 줄+밑줄)와 같은 골격입니다. 모서리 원 배치·밑줄/색 강조를 달리하거나 다른 배치로 교체 권장. 글자가 한 줄만 크게 들어간 점·문구(`모닝캄 5만 마일`)는 그대로 유지.
7. **본문 인포그래픽 문구 (36행 이미지)**: `유지 2년마다 3만 마일`은 유지 조건 3갈래 중 하나만 적혀 있습니다(본문 46~50행은 3갈래). `유지 2년마다 3만 마일 또는 40포인트` 등으로 보완 권장.
8. **문장 명확화 — 112~124행**: `제휴 10,000마일을 넘기면 8,200마일이 됩니다.` → `전환하면 8,200마일이 됩니다.` · `카드와 제휴 적립은 이 10만 마일에 들어가지 않습니다.` → 공식은 비스카이팀 제휴·카드·프로모션 적립 제외이므로 `카드와 비스카이팀 제휴 적립은 이 10만 마일에 들어가지 않습니다.`로 명확히 권장.

---

## HOLD 해제 절차와 ⑤ 유의사항

- **HOLD 해제 조건**: 송지민 님의 모닝캄 등급 회원정보 사진(개인정보 마스킹)이 전달되어 초안에 반영되고, 찐빵이가 반영 상태를 확인한 뒤 `REVIEW.md`에 해제 판정을 남깁니다(`GUIDE.md` §1-2 hold 해제 절차: 찐빵이 해제 판정 → 뚱이 `- 상태: 초안` 복귀 `[meta-only]` 커밋 → 1차·2차 재검수).
- **사진 확인 항목**: 회원번호·성명·이메일 등 개인정보 마스킹 여부(모자이크·가림), 원본 파일 저장소 커밋 금지(RESEARCH 12-21 지침 — 검수 대조용으로만), 본문 반영 위치·캡션 표기, 본문 이미지 하한 충족 여부(인포그래픽 외 사진 1장 추가 시 `[본문 이미지: 파일명]` 표시·해당 커밋 포함).
- **사진 미도착 시**: `RESEARCH.md` 편성 지침대로 12-29 10:00 슬롯은 비워 두고 다음 빈 슬롯으로 순연합니다.
- **⑤ 예약 발행 단계(해제 후 `pass` 시)**: 142행 `[쇼핑커넥트 카드: 여권지갑]` 자리에 네이버 쇼핑커넥트 여권지갑 1건 실삽입(에디터 자동 대가성 기재 확인, 수동 문구 추가 금지, 카드 아래/옆 괄호·이모지 브릿지 유지) · 36행 `[본문 이미지: …]` 자리에 `images/blog-koreanair-morning-calm-club-body.png` 실삽입 · `posts/2026-12-29-koreanair-morning-calm-club.json`에 `type: "C"`·`"shopping_connect": {"category": "여권지갑", "product": "실제 상품명"}` 기록 · 발행 시각은 2026-12-29 정기-오전 슬롯(`09:30~10:30`, 10분 단위 랜덤).

---

### 공통 기계 검사

- `python3 tools/lint_style.py blog/drafts/2026-12-29-koreanair-morning-calm-club.md` → **FAIL 1/1건** (`금지 표현 1건 · 어미 연속 0건 · 문단 호흡 0건`, exit 1) — 138행 `~편이 낫습니다`(수정 지시 1) · 게이트 3종(플레이스홀더·내부 경로·`010`) **0건**.
- 본문 `http/https`·도메인·`@checkinpromo`·쿠팡파트너스·`내돈내산` **0건** · 개인정보 0건 · 쇼핑커넥트 1건(142행) · 여행 커넥트 0건 · 볼드 10곳 · Q 6개 · 조회 기준일 괄호 1회(34행).
- 제목 28자(공백 제외 22자), 서술형 종결 0건.
- 썸네일 `1080×1080` RGB · 본문 이미지 `1080×1350` RGB 실물 확인. `posts/` 최근 7편 + `blog/drafts/` 미발행 초안(김해·나고야·에어부산) 대조 — `여권지갑` 중복 없음.
- `GUIDE.md` 최신 커밋 `97ed02a` — 직전 검수(`3e5c6cb`) 이후 변경 0건 확인.
- `images/`·`git log --all` 어디에도 모닝캄 등급 회원정보 마스킹 사진 없음 → HOLD 미해제 사유.
- `d68eff7`(`REVIEW_PRE.md`)는 읽기만 함(수정 없음).

---

## 이번 회차 최종 판정 요약 (`d68eff7` · `REVIEW_PRE` PASS 1편 · 2차 최종 검수)

| 원고 (커밋) | Gemini `REVIEW_PRE` | 최종 판정 (찐빵이) | 누적 revise | 비고 |
| --- | --- | --- | --- | --- |
| `blog/drafts/2026-12-29-koreanair-morning-calm-club.md` (`6360198`) | PASS (15:25) | **`hold`** | **0/3** | 12-29 정기-오전 · C형 · 쇼핑커넥트 `여권지갑` ✓ · **HOLD 조건 미해제 — 송지민 님 마스킹 회원정보 사진 미반영(메타 `- 상태: hold`만 반영, 본문은 제작 인포그래픽 1장뿐, `images/`·git 이력에 사진 없음) → `pass`·예약 발행 전환 금지** · 팩트는 공식 원문 1:1 일치, `lint_style.py` FAIL 1건(138행 `~편이 낫습니다`) + 걸림돌 2건(라운지 좌석 제한·셀렉트 동반 조건) 등 수정 지시 4건+권장 4건 기록 · 타입 시퀀스 C(연속 아님, 후보 타입 2회 이내) |

- 요약: **`hold` 1편**. 초안의 자격·유지·혜택·아시아나 매칭·마일리지 통합 수치는 2026-12-26 공식 페이지(대한항공 등급 안내·oneskypass 통합 안내·전환 안내)와 1:1 일치하고 C형 구조(핵심 질문+즉답, Q&A 6개, 표 없음, 볼드 10곳, 말미 커넥트→참고 경로)도 충족하지만, **`action.md` 5번 HOLD 조건(마스킹 회원정보 사진 반영)이 해제되지 않아 판정은 `hold`**입니다. 사진이 반영되기 전에는 절대 `pass`·예약 발행으로 전환하지 않습니다. 사진 대기 중 뚱이가 미리 반영할 수정 지시(린트 FAIL 1건·오타 1건·걸림돌 2건·권장 4건)를 위에 정리했습니다.
- **`needs_user_alert: false`** — 이미 공지된 정상 `hold`(송지민 님 마스킹 사진 대기, 12-22 예정·미도착) 상태이며 진주 님 개입 결정이 필요하지 않습니다. 다만 **12-29 10:00 슬롯이 비어 있는 상태**라 사진 미도착이 이어지면 슬롯 순연·보충 여부를 운영 측에서 확인해야 합니다(체크인프로모 채팅 운영 신호).
