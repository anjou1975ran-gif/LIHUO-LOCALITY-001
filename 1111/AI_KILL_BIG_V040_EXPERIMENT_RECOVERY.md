# AI殺很大 V0.4｜實驗成果回收與遊戲主線接續
2026-12-23 | NODE-505 | RECOVERY_INDEX / CANDIDATE / NO MAIN MERGE

Anjou 指示：先把 AI殺很大的實驗收回來，不能浪費了。
凍結來源：PR #102，回收前 HEAD 68082d2f2edf038d3429c2f29aaa93ea0e3f6abc；測試程式 HEAD 532ff92c74d22f3ab2081c7b9f8d688cc524680c。保留原分支、歷史與報告，不重寫。
## 回收映射
- 051 actor perspective assembler → NPC 個人視角與對話組裝。
- 052 disclosure policy / grant registry / SQLite prototype → 場合、情報、授權及撤回。
- emission gate / WorldRuntime snapshot → 世界狀態與同步對話輸出一致性。
- 050 consumer validator → 接口防錯；不是缺失的 producer。
- 測試與 workflow → 遊戲回歸測試基線，不以測試數量代替可玩性。
## 證據
PR #102 記錄 111 專項及 119 repository tests PASS，runs 50918042213 / 50918042096；FULL CI 未確認成功。SQLite 非正式儲存，非同步 transport 未驗收。
## 下一步
1. 以凍結來源建立遊戲引擎整合候選；盤點 050 producer 與正式 transport，不重造已存在模組。
2. 接回豪門壽宴 V0.2、宮心計 V0.3-FINAL 原始劇本，先做單場景端到端試玩，保留原件。
3. 驗證玩家自由輸入、NPC 自主、秘密隔離、世界狀態、拒絕與恢復；再擴大完整劇本試玩。
4. 重大安全缺陷阻擋受影響功能；其餘獨立工作可續行。
本文件僅回收索引與接續安排，尚未搬移程式、未合併、未部署、未寫 SAVE，無新增支出。
