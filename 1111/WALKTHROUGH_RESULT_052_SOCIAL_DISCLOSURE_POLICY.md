# 《AI殺很大！》V0.4.0｜Walkthrough 052
# 上海飯局：社交場合與情報披露權限

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** ISOLATED CANDIDATE PASS / 23 TESTS PASS / NOT DEPLOYED

## 目標

區分資訊擁有者、來源、類別、接收對象與社交場合。公開資訊可在公開場合分享；個人與商業資訊必須有資訊擁有者明確授權，且授權需同時限定接收者、場合及場地。未知授權預設 HOLD；熟悉度與信任不得替代授權。

## 實作

新增 `social_disclosure_policy_052.py`：
- 場景：PUBLIC_TABLE、PRIVATE_FOLLOWUP、BUSINESS_MEETING。
- 資訊類別：PUBLIC、PERSONAL、BUSINESS、SENSITIVE。
- 資訊項目保留 owner、source、provenance 狀態。
- 授權保留 owner、item、recipient、allowed settings、venues、explicit consent、status。
- 決策：ALLOW、HOLD、DENY。
- 無授權、未知授權、場景超範圍、錯誤接收者或未驗證來源均不披露。
- 明確拒絕為 DENY；其他未知/不匹配狀況 HOLD。
- 不使用 relationship trust/familiarity 作為授權依據。
- Runtime 只讀；不寫入 SAVE。

## 驗證結果

- GitHub Actions：[Run 50906114404](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50906114404) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12。
- compileall：PASS。
- Unit tests：23/23 PASS。
- Clean-process walkthrough：PASS。
- Public menu：ALLOW。
- Personal family memory：無明確授權，HOLD。
- Business lead：無明確授權，HOLD。
- Explicit grant only works for matching recipient, setting and venue; denied grant returns DENY.
- Unknown authorization, unverified provenance, wrong recipient and out-of-scope venue do not disclose.
- Runtime ledger valid；write_performed：false；SAVE：NONE；MAIN modification：NONE；deployment：NONE。

首輪測試的共用 fixture 只把 NPC 放進 audience，導致以玩家為接收者的測試在政策檢查前就被拒絕。已修正 fixture 為雙方皆在場，未放寬生產政策；第二輪 Runner 23 項全部通過。

## 限制

目前 grant 是由上游可信授權來源提供的結構化資料；本模組不自行推定同意、不建立授權，也不連接正式上海飯局 Runtime。
