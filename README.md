# checkinpromo-sync

`@checkinpromo` X 발행 타래를 스레드(Threads) 발행용으로 동기화하는 공개 JSON 저장소입니다.
- `latest.json`: 가장 최근 X에서 확정·발행된 타래 원문 배열 (`threads_posts`)
- `posts/{id}.json`: 날짜별 아카이브 (오래된 항목은 주기적으로 정리 가능)


## X 카드 이미지 첨부 규격
- 진주 님 뮤즈가 비교표·요약 카드 이미지를 생성하면 `images/{id}.png`에 저장하고 `drafts.json` 해당 항목에 `"image_path": "images/{id}.png"`를 추가합니다.
- X 발행 시 해당 이미지를 본문 트윗에 함께 첨부합니다.
