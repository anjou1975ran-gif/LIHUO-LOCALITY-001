# 《AI殺很大！》V0.4.0｜Walkthrough 052
# 上海飯局：社交場合與情報披露權限

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** GITHUB ACTIONS VERIFIED / 103 TESTS PASS / DRAFT PR / NOT MERGED / NOT DEPLOYED

## 目標

建立場景敏感的 NPC 情報披露授權。NPC 必須判斷當前場合、實際聽眾、披露目的、情報來源、授權證據與所有權範圍是否允許說出來。

## 核心資料邊界

- \`PersonalMemory\`：人物自己的私人記憶，不是可披露情報，也不能直接轉換成披露授權。
- \`Intelligence\`：明確記錄 item、subject、owner、co-owner、source、sensitivity 與 verification 狀態。
- \`DisclosureGrant\`：授權記錄具有 grant evidence ID、verified 狀態及單調遞增 version，並綁定 item、source、Runtime、scene、grantors、speaker、recipient、scene scope、purpose、生效時間、到期時間及撤回狀態。
- \`Scene\`：明確記錄 scene ID、場景類型、實際 audience、purpose 與 Runtime ID。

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

新增 \`DisclosureGuardedTurnAssembler052\`：
- 以 051 的人物回合組裝器作為下游。
- 只有 052 ALLOW 且候選子句與授權內容逐字一致，才保留 accepted status。
- 缺少授權、發話者不匹配、接收者不匹配或文字不匹配時，將該子句轉為 HOLD，且不把原敏感文字回顯成追問。
- 051 組裝後，保存 dialogue SHA-256；發話前檢查文字摘要未被替換。
- 發話時重新讀取目前授權，並在 Registry 同一把鎖內完成授權檢查與 sink 呼叫，令撤回與輸出有明確線性化順序。

此為隔離候選 adapter；測試使用 051 實際 assembler 類別及最小 dataclass disposition fixture。尚未接上完整 050→051 生產鏈、正式 NPC transport 或持久化 Runtime。

## 實作檔案

- \`walkthrough-052-social-disclosure-boundaries/social_disclosure_052.py\`
- \`walkthrough-052-social-disclosure-boundaries/grant_registry_052.py\`
- \`walkthrough-052-social-disclosure-boundaries/emission_gate_052.py\`
- \`walkthrough-052-social-disclosure-boundaries/disclosure_guarded_turn_052.py\`
- \`walkthrough-052-social-disclosure-boundaries/test_social_disclosure_052.py\`
- \`walkthrough-052-social-disclosure-boundaries/test_grant_registry_052.py\`
- \`walkthrough-052-social-disclosure-boundaries/test_emission_gate_052.py\`
- \`walkthrough-052-social-disclosure-boundaries/test_disclosure_guarded_turn_052.py\`
- \`1111/game_room_v040/actor_perspective_turn_assembly_051.py\`

## 驗證證據

**乾淨主線候選分支：** \`node505/walkthrough-052-mainline-integration\`  
**測試程式碼 HEAD（已實測）：** \`6cf5ef99efc1dc055bbd909ad75780821c18434b\`  
**Draft PR：** [#102](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/pull/102)

| 測試組 | 實際結果 |
|---|---:|
| 核心披露授權（含 malformed identity／scope／flag edge cases） | 56/56 PASS |
| 即時授權、群體／跨情報隔離、撤回、版本、證據更新與併發 | 16/16 PASS |
| 發話前核驗及 dialogue tamper | 4/4 PASS |
| 051 guarded-turn adapter（Runtime snapshot／audience／tamper／multi-NPC／SQLite revoke） | 16/16 PASS |
| SQLite 持久化／跨 Registry 實例／跨 Process／Crash Recovery | 11/11 PASS |
| **052 專項總計** | **103/103 PASS** |

- [052 專項 GitHub Actions｜Run 50916821243](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50914509128)：SUCCESS；log 明確記錄 \`Ran 69 tests\`、\`OK\`。
- [Locality Kernel Tests｜Run 50916821277](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50914509122)：SUCCESS；整體 unittest discovery 記錄 \`Ran 77 tests\`、\`OK\`。
- [FULL CI｜Run 50916821381](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50914509046)：SUCCESS；Locality Kernel 與 pinned RANA Stage 1 REC-L1 工作均完成。
- 052 專項 compileall 與 051 module py_compile：PASS。

## 對先前錯誤宣告的更正

先前曾將 44+10+4 測試數量記為 58/58 PASS，但當時沒有實際執行證據；後續發現 DisclosureGrant 缺少 registry 所依賴的 version 欄位。該 58/58 宣告已正式撤回，不作為有效證據。本節所列 69/69 是修正後由 GitHub Actions 實際執行並取得 log 的結果。

## 未完成／限制

- Registry 仍為記憶體實作；鎖只保證單一 process 內的撤回／發話序列化，不代表跨程序或跨節點持久化一致性。
- 尚未與完整 050→051 orchestration pipeline 做端到端整合；本輪使用真實 051 assembler class，但以最小 dataclass fixture 提供 disposition。
- 尚未接入正式 NPC 對話 transport、正式情報登錄／授權／撤回儲存或正式上海飯局 Runtime。
- dialogue hash 可偵測 prepare 後文字竄改，但不能取代受信任 transport、持久化授權服務或跨節點共識。
- 不宣稱正式 Runtime 能力已部署。

## 治理

- 正式 MAIN：未修改。
- PR #102：Draft、未合併。
- SAVE：未寫入。
- 部署：未執行。
- 新增支出：0。


## 052-E｜多 NPC 群體桌面隔離

新增雙 NPC 同桌交錯回合測試：每名發話者只能使用自己的 owner-bound grant；同桌群體披露授權須精確覆蓋實際全體聽眾；另一名 NPC 的 grant 不得跨發話者重用。新增 2 項測試已包含於 79/79 專項 Runner 與 87/87 repository unittest 結果。


## 052-F｜輸入契約與型別邊界

新增 malformed identity、空白 subject/content、空白 audience member、錯誤 SceneScope/Sensitivity 型別、非布林 verification/public-record flag、空白 grant/speaker ID，以及 Registry 非 Grant 物件拒絕測試。這些輸入一律 fail closed；新增測試已包含於 89/89 專項 Runner 與 97/97 repository unittest 結果。


## 052-G｜授權撤回不可復活

新增 Registry 狀態轉移限制：已撤回 grant ID 為終態，不能用更高 version 重新啟用；若要重新授權必須建立新 grant ID。對既有 grant 的範圍或主體變更必須提供新的授權證據 ID。新增兩項測試已納入 91/91 專項 Runner 與 99/99 repository unittest 結果。


## 052-H｜SQLite 持久化授權 Registry

新增標準函式庫 SQLite Registry 原型，使用 WAL、FULL synchronous、BEGIN IMMEDIATE 與跨連線資料庫鎖，讓不同 Registry 實例共享同一份持久化授權狀態。最終授權檢查與同步 sink 呼叫置於同一資料庫寫入交易中。9 項測試覆蓋重新開啟後持續存在、另一 Registry 實例撤回可見、撤回後不可復活、新 grant ID 重新授權、版本衝突及跨實例 emission/revocation 序列化。這仍是本地 SQLite 原型，尚未部署至正式 Runtime；不假設網路檔案系統具備可靠 SQLite locking。


另新增一項 051 guarded-turn × SQLite registry 整合測試：回合 prepare 後，由第二個 Registry 實例撤回授權，第一個實例在 emit 時必須讀到最新撤回狀態並阻止輸出。該測試已包含於 101/101 專項 Runner。


## 052-I｜SQLite 跨 Process 競態驗證

新增 multiprocessing spawn 測試，讓獨立 OS process 對同一 SQLite DB 執行 revoke，並驗證其必須等待另一 process 所持有的 emission transaction 完成。測試確認同步 sink 在 SQLite transaction 內執行；輸出先線性化，撤回後完成，後續 evaluate 即為 HOLD。該測試已納入 102/102 專項 Runner 與 110/110 repository unittest 結果。此證據僅適用於本地 SQLite/WAL 與測試環境檔案系統，不推廣至未驗證的網路檔案系統。


## 052-J｜SQLite Crash Recovery

新增獨立 OS Process 在 SQLite BEGIN IMMEDIATE 交易中更新撤回狀態、尚未 COMMIT 即遭終止的測試。重開 Registry 後，SQLite recovery 回滾未提交的撤回，原授權仍保持有效；已提交撤回則仍由先前測試確認可跨實例讀取。此結果只證明測試環境本地 SQLite WAL 的交易復原行為，不宣稱涵蓋硬體故障、儲存裝置損毀或網路檔案系統。
