"""TSP 조직 마켓플레이스용 plugins/ 폴더를 원본 skills/ 에서 다시 만든다.

원본(hany202507/finance-ai-skills)의 skills/ 폴더는 손대지 않는다.
조직 마켓플레이스(GitHub 동기화)에 맞게 다음을 바꾼 사본을 plugins/ 아래에 만든다.
- 플러그인마다 폴더를 따로 둔다 (plugins/tsp-tax, plugins/tsp-accounting)
- 스킬 폴더 이름과 SKILL.md 의 name 을 영문 소문자-하이픈으로 바꾼다
- description 앞에 원래 한글 이름을 붙여 둔다

원본을 갱신한 뒤에는 저장소 루트에서 `python3 tsp/build_plugins.py <버전>` 을 실행한다.
버전을 올려야 자동 동기화가 새 판을 받는다.
"""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "skills"
OUT = ROOT / "plugins"

PLUGINS = {
    "tsp-tax": {
        "displayName": "TSP 세무",
        "description": "세무 스킬: 부가세 신고서 검토, 급여대장·원천세 신고, 법인세 검토·세액공제·감면, 양도소득세, 세법자문 회신, 법령검토",
        "skills": {
            "부가세신고서검토": "vat-return-review",
            "부가세신고서-빠른검토": "vat-return-quick-review",
            "급여대장 및 원천세신고": "payroll-withholding-tax",
            "법인세-검토에이전트": "corporate-tax-review",
            "법인세-통합고용": "corporate-tax-employment-credit",
            "법인세-창업감면": "corporate-tax-startup-reduction",
            "법인세-중소감면": "corporate-tax-sme-reduction",
            "양도소득세": "capital-gains-tax",
            "세법자문-회신": "tax-advisory-reply",
            "법령검토": "law-review",
        },
    },
    "tsp-accounting": {
        "displayName": "TSP 회계",
        "description": "회계·결산 스킬: 현금흐름표, 자금일보, 월 결산, 매입매출장 검토, 증권거래 전표, 리스회계(K-IFRS 1116), 회계기준 검토, 업무자동화 설계",
        "skills": {
            "현금흐름표": "cash-flow-statement",
            "자금일보": "daily-cash-report",
            "결산자동화": "month-end-close",
            "매입매출장검토": "sales-purchase-ledger-review",
            "증권거래전표": "securities-journal",
            "리스회계": "lease-accounting",
            "회계기준검토": "accounting-standards-review",
            "업무자동화설계": "work-automation-design",
        },
    },
    "tsp-skill-tools": {
        "displayName": "TSP 스킬 관리 도구",
        "description": "스킬 관리자용: 이미 쓰는 스킬 폴더를 점검해 scripts·references·assets 로 나누는 스킬-구조-점검",
        "src": "vendor",
        "homepage": "https://github.com/minsooparkk/skill-structure-check",
        "author": "minsooparkk (원작자), TSP 사본",
        "skills": {
            "skill-structure-check": ("skill-structure-check", "스킬-구조-점검"),
        },
    },
}

UPSTREAM = "https://github.com/hany202507/finance-ai-skills"


def rewrite_skill_md(path: Path, ko: str, en: str) -> None:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise SystemExit(f"frontmatter 없음: {path}")
    fm = m.group(1)
    fm, n = re.subn(r"^name:.*$", f"name: {en}", fm, count=1, flags=re.M)
    if n != 1:
        raise SystemExit(f"name 줄 없음: {path}")
    # 원본 description 은 따옴표 없이 ': ' 를 품고 있어 엄격한 YAML 파서가 거부한다.
    # 한 줄 JSON 문자열(유효한 YAML 큰따옴표 문자열)로 다시 쓴다.
    dm = re.search(r"^description:(.*?)(?=^[\w-]+:|\Z)", fm, re.S | re.M)
    if not dm:
        raise SystemExit(f"description 줄 없음: {path}")
    desc = " ".join(dm.group(1).split())
    if len(desc) >= 2 and desc[0] == desc[-1] and desc[0] in "\"'":
        desc = desc[1:-1]
    desc = f"{ko} 스킬. {desc}"
    if len(desc) > 1024:
        raise SystemExit(f"description 1024자 초과: {path}")
    fm = fm[:dm.start()] + "description: " + json.dumps(desc, ensure_ascii=False) + "\n" + fm[dm.end():]
    fm = fm.rstrip("\n")
    path.write_text(f"---\n{fm}\n---\n" + text[m.end():], encoding="utf-8")


def main(version: str) -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    entries = []
    for pname, spec in PLUGINS.items():
        pdir = OUT / pname
        src_root = ROOT / spec["src"] if "src" in spec else SRC
        for folder, en in spec["skills"].items():
            ko = folder
            if isinstance(en, tuple):
                en, ko = en
            src = src_root / folder
            if not (src / "SKILL.md").exists():
                raise SystemExit(f"원본 스킬 없음: {src}")
            dst = pdir / "skills" / en
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache"))
            rewrite_skill_md(dst / "SKILL.md", ko, en)
        (pdir / ".claude-plugin").mkdir(parents=True)
        manifest = {
            "name": pname,
            "displayName": spec["displayName"],
            "description": spec["description"],
            "version": version,
            "author": {"name": spec.get("author", "hany202507 (원작자), TSP 사본")},
            "homepage": spec.get("homepage", UPSTREAM),
            "license": "MIT",
        }
        (pdir / ".claude-plugin" / "plugin.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        lic = src_root / folder / "LICENSE" if "src" in spec else ROOT / "LICENSE"
        shutil.copy(lic, pdir / "LICENSE")
        entries.append({
            "name": pname,
            "source": f"./plugins/{pname}",
            "description": spec["description"],
            "version": version,
        })
    market = {
        "name": "tsp-finance",
        "owner": {"name": "TSP"},
        "metadata": {"description": "TSP 조직용 재무·회계·세무 스킬과 스킬 관리 도구 (원본 출처와 MIT 라이선스는 각 플러그인에 표기)", "version": version},
        "plugins": entries,
    }
    (ROOT / ".claude-plugin" / "marketplace.json").write_text(
        json.dumps(market, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"plugins/ 재생성 완료, 버전 {version}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "1.0.0")
