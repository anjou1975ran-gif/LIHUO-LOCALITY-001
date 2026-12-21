# 《AI殺很大！》V0.4.0｜Walkthrough 052
# 上海飯局：社交場合與情報披露權限

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** GITHUB ACTIONS VERIFIED / 106 TESTS PASS / DRAFT PR / NOT MERGED / NOT DEPLOYED

## 目標

建立場景敏感的 NPC 情報披露授權。NPC 必須判斷當前場合、實際聽眾、披露目的、情報來源、授權證據與所有權範圍是否允許說出來。

## 核心資料邊界

- `PersonalMemory`：人物自己的私人記憶，不是可披露情報，也不能直接轉換成披露授權。
- `Intelligence`：明確記錄 item、subject、owner、co-owner、source、sensitivity 與 verification 狀態。
- `DisclosureGrant`：授權記錄具有 grant evidence ID、verified 狀態及單調遞增 version，並綁定 item、source、Runtime、scene、grantors、speaker、recipient、scene scope、purpose、生效時間、到期時間及撤回狀態。
- `Scene`：明確記錄 scene ID、場景類型、實際 audience、purpose 與 Runtime ID。

## 決策規則

1. 未驗證來源、未驗證授權、缺少授權證據、身份欄位或時區資訊：HOLD。
2. PUBLIC 只有在來源已驗證且明確標記為 public record 時，才可依公開資訊處理；僅有 PUBLIC 字樣不夠。
3. 非公開情報必須有 owner 明示授權；共同所有資訊必須所有 owner 都在 grantors 中。
4. 授權必須精確匹配 item/source、所有權人、Runtime、scene ID、發話者、接收對象、scene scope 與 purpose。
5. 授權已撤回、尚未生效或已過期：HOLD。
6. 接收對象必須等於場景中除發話者以外的實際聽眾。私下談話必須建立獨立場景上下文，不能用口頭宣稱縮小公開場合的實際 audience。
7. 熟悉度、信任度、尊重程度只屬關係語境，不參與披露授權判定。
8. HOLD 使用不確認持有情報的通用回應；來源 ID、授權 ID、reason code 僅留內部 metadata。

## 051 組裝閘門

新增 `DisclosureGuardedTurnAssembler052`：
- 以 `1111/game_room_v040/actor_perspective_turn_assembly_051.py` 的原生 051 assembler 作為下游。
- 只有 052 ALLOW 且候選子句與授權內容逐字一致，才保留 accepted status。
- 缺少授權、發話者不匹配、接收者不匹配或文字不匹配時，將該子句轉為 HOLD，且不把原敏感文字回顯成追問。
- 051 組裝後保存 dialogue SHA-256；發話前檢查文字摘要未被替換。
- 發話時重新讀取目前授權，並在 Registry 的序列化區間內完成授權檢查與 sink 呼叫。
- 對原生 `WorldRuntime` 增加 commit lock 與 `emission_guard`；最終授權檢查、輸出 sink 與世界狀態交易互斥，避免 Runtime 在最後核驗與輸出之間改變。
- Runtime snapshot 的 version/state hash 由同一把鎖保護讀取。

## 本輪工程增量

### 052-K｜原生 WorldRuntime × 051 × 052

- 測試使用實際 `WorldRuntime`，而非只使用 RuntimeStub。
- 使用原生 051 assembler。
- 驗證已授權對話可以輸出，且對話組裝／輸出不寫入 World Runtime。
- 驗證 prepare 後若 World Runtime 發生合法 commit，舊對話必須在 emit 前 HOLD。
- 驗證 Runtime ledger hash chain 仍有效。

### 052-L｜Runtime Commit／Dialogue Emission 互斥

- WorldRuntime.commit 使用同一把 RLock。
- Runtime version、events、state、state_hash 與 replay 讀取受同一把鎖保護。
- 052 emit 持有 Runtime emission guard，直到最終授權檢查及同步 sink 完成。
- 多執行緒測試證明：輸出尚未完成時，並行 WorldRuntime commit 必須等待；輸出完成後才可提交狀態變更。

### 既有增量承接

- 052-E：多 NPC 群體桌面與跨發話者 grant 隔離。
- 052-F：malformed identity、scope、enum、audience 與 boolean 欄位 fail-closed。
- 052-G：撤回 grant ID 為終態；授權範圍變更須有新證據。
- 052-H：SQLite WAL/FULL synchronous 持久化 Registry 原型。
- 052-I：跨 OS Process revoke/emission 序列化。
- 052-J：未提交撤回遇 Process crash 的 SQLite recovery。
- 052-K/L：原生 WorldRuntime 整合及 emission/commit 互斥。

## 實作檔案

- `walkthrough-052-social-disclosure-boundaries/social_disclosure_052.py`
- `walkthrough-052-social-disclosure-boundaries/grant_registry_052.py`
- `walkthrough-052-social-disclosure-boundaries/emission_gate_052.py`
- `walkthrough-052-social-disclosure-boundaries/disclosure_guarded_turn_052.py`
- `walkthrough-052-social-disclosure-boundaries/sqlite_grant_registry_052.py`
- `walkthrough-052-social-disclosure-boundaries/test_social_disclosure_052.py`
- `walkthrough-052-social-disclosure-boundaries/test_grant_registry_052.py`
- `walkthrough-052-social-disclosure-boundaries/test_emission_gate_052.py`
- `walkthrough-052-social-disclosure-boundaries/test_disclosure_guarded_turn_052.py`
- `walkthrough-052-social-disclosure-boundaries/test_sqlite_grant_registry_052.py`
- `1111/game_room_v040/actor_perspective_turn_assembly_051.py`
- `1111/game_room_v040/world_runtime.py`

## 驗證證據

**測試程式碼 HEAD（已實測）：** `990ab5fc4ab3cf0394036c65b136df5292a86507`  
**Draft PR：** [#102](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/pull/102)

| 測試組 | 實際結果 |
|---|---:|
| 核心披露授權與 malformed input | 56/56 PASS |
| Registry 即時授權、群體隔離、撤回、版本、證據與併發 | 16/16 PASS |
| 發話前核驗及 dialogue tamper | 4/4 PASS |
| 051 guarded-turn、原生 WorldRuntime、Runtime commit race | 19/19 PASS |
| SQLite 持久化、跨 Registry、跨 Process、Crash Recovery | 11/11 PASS |
| **052 專項總計** | **106/106 PASS** |

- [052 專項 GitHub Actions｜Run 50917705318](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50917705318)：SUCCESS；log 記錄 `Ran 106 tests`、`OK`。
- [Locality Kernel Tests｜Run 50917705324](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50917705324)：SUCCESS；完整 unittest discovery 記錄 `Ran 114 tests`、`OK`。
- [FULL CI｜Run 50917705278](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50917705278)：SUCCESS；Locality Kernel 與 pinned RANA Stage 1 REC-L1 均完成。
- [Fireseed Return Station｜Run 50917705383](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50917705383)：SUCCESS。
- 專項 compileall 與原生 051 module py_compile：PASS。

## 050→051 完整鏈接線狀態

目前候選 repository tree 中有原生 051 assembler，但未找到可供本輪直接接線的 050 disposition producer/orchestrator。故本輪使用明確的 disposition fixture 驅動原生 051 與真實 WorldRuntime，不能宣稱完整 050→051 生產鏈已端到端驗收。下一階段須先定位或納入正式 050 產生器，再驗證完整資料契約與 provenance。

## 未完成／限制

- SQLite 是本地持久化原型，尚未整合正式 Runtime 儲存層；不假設網路檔案系統具備可靠 SQLite locking。
- 尚未接入正式 NPC transport、正式情報登錄／授權／撤回服務或正式上海飯局 Runtime。
- 052 對同步 sink 的線性化保證不自動延伸至非同步外部 transport；正式 transport 必須提供可驗證的提交／回執契約。
- dialogue hash 可偵測 prepare 後文字竄改，但不能取代受信任 transport、持久化授權服務或跨節點共識。
- 不宣稱正式 Runtime 能力已部署。

## 治理

- 正式 MAIN：未修改。
- PR #102：Draft、未合併。
- SAVE：未寫入。
- 部署：未執行。
- 新增支出：0。
