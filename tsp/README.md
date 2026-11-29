# TSP 조직 마켓플레이스 설정

이 저장소는 [hany202507/finance-ai-skills](https://github.com/hany202507/finance-ai-skills)(MIT)의 TSP 비공개 사본입니다.

- `skills/` 는 원본 그대로 둡니다.
- 조직 마켓플레이스는 `.claude-plugin/marketplace.json` → `plugins/tsp-tax`, `plugins/tsp-accounting` 을 읽습니다.
- `plugins/` 는 `python3 tsp/build_plugins.py <버전>` 으로 원본 `skills/` 에서 만듭니다. 직접 고치지 마세요.
  - 스킬 폴더와 `name` 을 영문 소문자-하이픈으로 바꾸고, description 을 따옴표 문자열로 다시 씁니다.
- `vendor/skill-structure-check/` 는 [minsooparkk/skill-structure-check](https://github.com/minsooparkk/skill-structure-check)(MIT) 원본 사본이며 `plugins/tsp-skill-tools` 로 만듭니다. 원본 커밋은 `vendor/skill-structure-check.UPSTREAM` 에 적습니다.
- 원본 매니페스트는 `tsp/upstream-manifests/` 에 보관합니다.

원본을 갱신할 때: `skills/` 를 원본 최신으로 바꾼 뒤 버전을 올려 `build_plugins.py` 를 실행하고, PR 을 병합하면 자동 동기화가 새 판을 받습니다.
