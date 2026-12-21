# 《AI殺很大！》V0.4.0｜Host Experience Review 001
# 上海飯局｜Walkthrough Result 005：Factory-Enforced Seat Invariant

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED FACTORY INTEGRATION / SOURCE TEST / NO SAVE  
**法位：** ISOLATED CANDIDATE PASS / 7 TESTS PASS / MAIN NOT MODIFIED / NOT DEPLOYED  
**成本：** ZERO-NEW-COST

## 1｜本輪目的

Walkthrough 004 已證明 SeatAllocationInvariant 在 Runtime commit-time 可阻止重複座位指派，但 validator hook 仍是 optional。若 World Factory 建立場景時漏掉註冊，原缺口仍可重現。

本輪把約束推進到場景建立入口：提供專用上海飯局 Factory，固定建立含 SeatAllocationInvariant 的 WorldRuntime，且不提供可省略 invariant 或替換 Runtime class 的一般設定參數。

## 2｜實作

新增：
- `1111/shanghai_banquet_factory.py`
- `1111/test_shanghai_banquet_factory.py`
- `1111/run_shanghai_banquet_walkthrough_005.py`

Factory 行為：
1. 複製初始 state，避免呼叫端後續修改原始輸入而改變已建立世界。
2. 建立 SeatAllocationInvariant。
3. 在 Runtime 建立前先驗證整份初始 state；非法初始座位狀態直接拒絕建立。
4. 以固定 invariant tuple 建立 WorldRuntime。
5. 不暴露 `invariants` 或 `runtime_cls` override。

## 3｜預定驗收案例

- Accept：合法完整交易可提交。
- Partial assignment：只更新玩家 seat_id、未同步 seat record，必須拒絕且 world version 不變。
- Duplicate claim：兩名 actor 同時 claim 同一 seat，必須拒絕且不發布部分狀態。
- Invalid initial state：初始 occupied seat 無 occupant，必須在 Runtime 建立前拒絕。
- Decline：拒絕邀請後座位回到 available。
- Non-seat banquet state：不涉及座位的社交場景仍可正常提交。
- Factory surface：不提供 optional invariant/runtime override。

## 4｜安全邊界

這個 Factory 只能保證透過此入口建立的上海飯局 Runtime 必定帶有 invariant；Python 模組仍可被其他程式直接呼叫 WorldRuntime，因此這不是語言層或全倉庫的強制存取控制。後續若要將 Factory 定為唯一 production construction path，仍須由正式 World Factory／Host composition root 明確接線並由 owner 核准。

## 5｜本輪狀態

- 候選程式已建立於隔離分支。
- MAIN 未修改。
- 沒有建立正式 SAVE。
- 沒有部署 Host。
- Python：3.12.16；GitHub-hosted Ubuntu 22.04 Runner。
- Compileall：PASS。
- Factory unit tests：7/7 PASS（Run 50802012801）。
- Clean-process walkthrough：PASS；Accept=COMMITTED、partial assignment=REJECTED、world version 保持 0、invalid initial state=REJECTED。
- Workflow：[Run 50802012801](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50802012801) — SUCCESS。
- Runner log 已讀回；本 workflow 未配置 artifact upload，故沒有獨立 artifact ID。

**下一步：** 對本分支完整 source 做 clean-process readback；再設計 Walkthrough 006：人物知情／邀請關係與座位交易的跨回合一致性測試。
