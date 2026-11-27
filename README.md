# checkinpromo-sync

`@checkinpromo` X 발행 타래를 스레드(Threads) 발행용으로 동기화하는 공개 JSON 저장소입니다.
- `latest.json`: 가장 최근 X에서 확정·발행된 타래 원문 배열 (`threads_posts`)
- `posts/{id}.json`: 날짜별 아카이브 (오래된 항목은 주기적으로 정리 가능)
