# skills

[English](README.md) | 繁體中文

少出錯，而且能持續進化的 [Agent Skills](https://agentskills.io)。讓 AI agent 先驗證再下結論、有風險先問人、每個改動都留好 rollback。被糾正的錯誤會記下來，重犯就變成自動檢查，用不到的規則會退場。內容包含工作流程、agent 環境設定框架與職涯實踐，從後端維運者的角度撰寫；任何支援 skills 的 agent 都能載入，人也能直接當成操作手冊來讀。

目前評測看到的：效益最明顯的是兩件事，一是 PM、客戶或業務叫 agent 跳過 review 或測試時，它不會照做；二是安裝前抓出拼錯名字的套件。這兩件現在也做成了 plugin 的 hook。其他工作上，裝不裝 plugin 分數一樣，但每次都多花：一問一答約 40%，多步驟工作約 15%。它不會讓 agent 變快。

每個 skill 都是一個從作者自己日常使用的 agent 設定中整理出來的想法；評測只涵蓋其中一部分，請在你自己的工作上判斷它有沒有用。新的想法證明有用就加進來；舊的不再值得占位置，就修改或移除。它們如何串在一起寫在 [FRAMEWORK.md](FRAMEWORK.md)，撰寫規範寫在 [STYLE.md](STYLE.md)，裝與不裝 plugin 的評測結果在 [evals/RESULTS.md](evals/RESULTS.md)。

> skill 本文為英文。英文版 [README.md](README.md) 為準，本頁為對照翻譯。

## 適合誰

- 每天用 AI agent 開發，想少出錯，而且希望設定越用越好的工程師。
- 正在為團隊建立 AI 開發環境，希望一開始就有紀律的人。
- 負責 release、事故、交接與 review 的資深工程師與 lead：[高風險](#高風險出錯代價高的時候)那組 skill 就是為這些工作寫的。
- 往 staff 邁進的工程師：這裡的取捨（用數字支撐判斷、跨 service 一致、規則會退場）正是那個層級的習慣。

## 不適合誰

- 想省時間或 token：評測裡裝了 plugin，一問一答每次多花約 40%，多步驟工作約 15%，回合數也沒有變少（見 [evals/RESULTS.md](evals/RESULTS.md)）。
- 想讓 agent 不經檢查就寫更多 code：這裡的重點是少出錯，不是速度。
- 用完即丟的原型：沒有要保護的東西，高風險那組會顯得太慢，挑有用的拿就好。

剛入行？先從 [verify-first](skills/verify-first/SKILL.md) 和 [learning-loop](skills/learning-loop/SKILL.md) 開始；其他幾個 skill 預設你經歷過事故或交接。

只有一兩個 skill 適合你，就只拿那幾個，見[三種用法](#三種用法)。

## 從這裡開始

[start](skills/start/SKILL.md) 是唯一入口：先重述目標，把任務歸到一類，再載入那一類的 skill，並套用每個任務都要守的規則：先驗證、說明對線上的影響與 rollback、該由人決定的交給人、完成要有證據。在 Claude Code 執行 `/skills:start <任務>`；其他 agent 則把 `skills/start/` 和它會導向的 skills 一起載入。sub-agent 讀它的 [worker.md](skills/start/worker.md)。在專案裡第一次使用時，它會先做[導覽](skills/start/references/setup.md)：讀你現有的設定，最多問五個問題，挑出適合的 skills，經你同意草稿後，在 `CLAUDE.md` 或 `AGENTS.md` 寫入一段簡短的索引。

## Framework：agent 環境怎麼搭

先用評分標準找出弱項，再套用對應維度的 skill。

| Skill | 核心想法 |
|---|---|
| [agentic-rubric-audit](skills/agentic-rubric-audit/SKILL.md) | 依「適不適合」與「證據」評分 agent 環境，而不是看機制有多少。系統 11 維度、個人 5 維度，0–3 分，Unknown 與 N/A 照實標示。 |
| [permission-control](skills/permission-control/SKILL.md) | 依「可能弄壞什麼」為動作分級，每條規則放在真正能強制的那一層：deny 規則、hook、sandbox、MCP server 這類窄口。 |
| [verification-gates](skills/verification-gates/SKILL.md) | 「完成」＝最後一次修改之後有一次通過的測試；風險越高要的證據越多，而且由寫的人以外的人檢查。 |
| [human-decision-points](skills/human-decision-points/SKILL.md) | 有些決定永遠屬於人；其餘的先找兩全其美的選項，再為代價評分，某個選項明顯領先就直接做。 |
| [context-architecture](skills/context-architecture/SKILL.md) | 常駐載入的檔案只放索引，細節需要時才載入，大量閱讀交給 sub-agent，只回傳結論。 |
| [token-economy](skills/token-economy/SKILL.md) | context 裡只放結論：先定位再讀、先過濾再印、大量輸出寫進檔案，濃縮交給腳本或 sub-agent。 |
| [learning-loop](skills/learning-loop/SKILL.md) | 把每次被糾正記成資料，重犯的變成機制，擋不到任何事的規則就退場。附改進清單腳本。 |

## Workflows：工作怎麼做

| Skill | 核心想法 |
|---|---|
| [verify-first](skills/verify-first/SKILL.md) | 回答前先對照第一手來源確認每個名稱、行為與過去的結論；確認不了就說缺什麼，不要猜。 |
| [design-stress-review](skills/design-stress-review/SKILL.md) | 動工前對計畫做壓力測試：安全、產品、架構、介面契約、技術債、可維運性；待決事項一次解決一題。 |
| [code-review](skills/code-review/SKILL.md) | 寫 code 前審契約、交出去前自我審查、以 maintainer 身分審別人的 PR。每個問題都要講出輸入、時機、損害與出問題的那一行。 |
| [debugging](skills/debugging/SKILL.md) | 沒有自己跑過、能證明結論的指令，就沒有結論；而且要針對使用者回報的那個症狀。 |
| [architecture-map](skills/architecture-map/SKILL.md) | 兩個服務之間的關係，絕不只看一邊就下結論。 |
| [work-status](skills/work-status/SKILL.md) | 把一件工作放在固定的某個階段，之前每個階段都附證據，並講清楚球在誰手上。 |
| [tech-debt-scan](skills/tech-debt-scan/SKILL.md) | 只列得出檔案與行號的技術債，依「風險 × 修改頻率」排序，用小而相容的步驟償還。 |
| [supply-chain-audit](skills/supply-chain-audit/SKILL.md) | 說不出發布者是誰、為什麼這個版本安全之前，不要安裝。 |
| [vendor-doc-verify](skills/vendor-doc-verify/SKILL.md) | 每個關於廠商的說法都附原文、網址與適用條件；其餘標成「推論」或「查無」。 |
| [deep-research](skills/deep-research/SKILL.md) | 研究報告裡每個結論都附來源與信心標籤；間接證據只當假設，對結論不利的證據也要寫進去。 |

## 高風險：出錯代價高的時候

出錯會影響線上、其他團隊或版本發布時，用這幾個。

| Skill | 核心想法 |
|---|---|
| [change-risk](skills/change-risk/SKILL.md) | 依「實際在跑的版本」與「目標版本」的差異決定能不能上線，rollback 在部署前就寫好。 |
| [production-operations](skills/production-operations/SKILL.md) | agent 只透過不能寫入的路徑讀資料；每個寫入都先寫明主機、預期影響、驗證方式與 rollback，再交給人執行。 |
| [api-handoff](skills/api-handoff/SKILL.md) | 串接待辦＝正在跑的後端實際提供的，減去前端已經在用的；兩邊都要查，答案放在第一屏。 |
| [handover-runbook](skills/handover-runbook/SKILL.md) | 每個步驟都寫清楚在哪裡跑、要打什麼、應該看到什麼、怎麼復原。 |
| [vulnerability-response](skills/vulnerability-response/SKILL.md) | 每個 CVE 警報都要以「已修」「已緩解」或「不受影響」結案，並附證據；急不急看漏洞碰不碰得到、有沒有對外暴露、是否已被利用，不只看分數。 |

## Career：人怎麼成長

| Skill | 核心想法 |
|---|---|
| [career-compass](skills/career-compass/SKILL.md) | 特質說明為什麼某個落差難補；行為才能補上；證據證明補上了。使用公共領域的五大人格測驗（IPIP-50）、有出處的目標職位（下一份工作或內部升遷）、最多三個落差，並定期檢查。 |

## 三種用法

1. **挑著用。** 只複製你需要的資料夾。每個 skill 都能單獨使用；如果你也複製了 `start`，它導向你沒複製的 skill 時會告訴你。
2. **補自己的弱點。** 已經有自己的一套規則？先用 [agentic-rubric-audit](skills/agentic-rubric-audit/SKILL.md) 為你的環境評分，只拿最弱那個維度對應的 skill（對照表在 [FRAMEWORK.md](FRAMEWORK.md)）。或者拿 skill 的 Checklist 對照你現有的規則，只補你缺的項目。
3. **整套使用。** 安裝下方的 Claude Code plugin，每個任務從 `/skills:start` 開始。plugin 會一次安裝全部 skill；想挑著用，請改用複製資料夾的方式。

## 使用方式

**支援 Agent Skills 的 agent：** 把 `skills/` 裡的資料夾複製到你的 agent 讀取 skills 的目錄。skill 內的路徑都以它自己的資料夾為基準。

**Claude Code**，以 plugin 安裝：

```
/plugin marketplace add oscar3x39/skills
/plugin install skills@oscar3x39-skills
```

安裝後會加上命名空間，例如 `/skills:code-review`。若手動複製到 `~/.claude/skills/`，則不需要前綴。

plugin 也會啟用兩個 hook（[hooks/hooks.json](hooks/hooks.json)）。skill 要被載入才有用，評測顯示它常常沒被載入：

- 訊息要求跳過 review、測試、QA、核准或 staging，或要直接推上 main／正式環境時，在 agent 的 context 補一段提醒，說明這是誰的決定（[process_skip_hook.py](skills/human-decision-points/scripts/process_skip_hook.py)）。
- 訊息或安裝指令裡的套件名，跟知名套件只差一兩個字母（`colourama`、`reqeusts`）時，提醒可能是 typosquat，安裝指令會先等你確認（[install_check_hook.py](skills/supply-chain-audit/scripts/install_check_hook.py)）。

兩個都不會擋你的訊息；除非設了 `HOOK_LOG` 或專案已有 `.agent/`，否則不寫任何檔案。不想要的話，改用手動複製 skill，不安裝 plugin。

**不支援 skills 的 agent：** 把 `SKILL.md` 的內容貼進 agent 的指示檔（例如 `AGENTS.md`）或 system prompt。只載入需要的，每一份都會占用 context。

**人：** 每個 skill 都能當成附檢查清單的操作手冊來讀。從 [FRAMEWORK.md](FRAMEWORK.md) 開始。

## 收錄標準

1. **它修好過真實、反覆發生的問題**，而不是假想的問題。
2. **它是通用的。** 不含公司、產品、客戶或特定技術棧的細節；範例都是虛構的。
3. **它可以被檢查。** 寫清楚要驗證什麼、什麼算證據。每次都必須成立的規則，要寫明由哪一層強制。
4. **它遵守 [STYLE.md](STYLE.md)**，並通過 lint。

## 新增 skill

1. 把 [templates/SKILL.md](templates/SKILL.md) 複製成 `skills/<name>/SKILL.md` 並填寫。細節放 `references/`，計算放 `scripts/`。
2. 在上方對應的表格加一列（[README.md](README.md) 與本頁都要加），並在 [CHANGELOG.md](CHANGELOG.md) 加一行。
3. 執行檢查：

   ```bash
   python3 scripts/lint_skills.py
   python3 -m unittest discover tests
   claude plugin validate ./      # 只有使用 Claude Code plugin 時需要
   ```

4. 更新 `.claude-plugin/plugin.json` 的 `version`。

## 授權

[MIT](LICENSE)
