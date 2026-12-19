# ISSUE #111｜Fireseed 產品版本、授權與測試來源清冊

**來源範圍：** structural_philosophy/fireseed/ 公開套件、產品版本、授權、測試協定及 ZIP 校驗資料。  
**原則：** V0.1.1 舊試點與 LIHUOOS V1.5.2／Fireseed V0.2.1 新套件分開核對；不得將舊授權、舊 ZIP 雜湊或舊產品主張直接移植至新版。

## 第一輪讀取紀錄｜2026-12-18

已讀取 README、LICENSE V1.0、LICENSE_STATUS、NONCLAIMS、PUBLIC_FORMATION_CHECKS、REPLICATION_CHALLENGE、SHA256SUMS、VERSION、START_HERE、BIRTH_GUIDE、FIRESEED_BOOTSTRAP、STARTER_METHOD、SHARE_KIT、HUMAN_DILEMMA_TEST 及 V0.1.1／V0.2.1 ZIP 的 SHA256 sidecar。

已建立以下觀點出口：
- engineering-and-practice/06_configuring_existing_ai_is_not_retraining_the_base_model.md
- engineering-and-practice/07_zero_hallucination_is_a_testable_claim_not_a_guarantee.md
- engineering-and-practice/08_ongoing_ai_assisted_research_is_not_a_clinical_result.md
- society-and-governance/10_public_download_does_not_automatically_extend_a_license_to_a_new_package.md
- intelligence-economy/08_wisdom_modules_require_provenance_and_reproducibility.md

## 版本與授權狀態

| 版本／材料 | 文件記載 | 狀態與限制 |
|---|---|---|
| Fireseed Baby V0.1.1 | LICENSE V1.0，生效 2026-11-29；LICENSE_STATUS 於 2026-11-30 記錄 Anjou 再次確認既有條款 | LICENSED_WITHIN_SCOPE：全球、非專屬、免授權費商用及人類研究；原始套件不得修改、翻譯、改編、fork 或散布衍生版。再散布需附 LICENSE 或持續有效連結。 |
| LIHUOOS V1.5.2 ZIP | VERSION 標示 2026-12-10、product_semver NOT_ASSIGNED、artifact 287,467 bytes、SHA256 774ca207…；Host runtime not included、weight training not included | NEW_PACKAGE_SCOPE_NOT_ESTABLISHED_BY_LEGACY_LICENSE。V0.1.1 授權明確排除 OS、Protocol、實習手冊等獨立材料。不可將舊授權擴張至整個套件。 |
| Fireseed Baby V0.2.1 | README／START_HERE：292,049 bytes、SHA256 6b7b0e48…、source commit 43bbc699…；增量 Formation 更新；模型回歸未執行 | RIGHTS_SCOPE_UNKNOWN / HOLD。README 明確指出 V0.1.1 的商用、改造及再散布授權不自動延伸至新版；新版權利範圍待明示。LICENSE 第九節又有同一產品身分後續版本延伸文字，故需由人類授權人明確釐清 V0.2.1 是否屬同一授權產品身分。不得自行選擇最寬解釋。 |
| V0.1.1 ZIP sidecar | SHA256 d25b0c19… | 目前僅讀取 sidecar 字串；未重新計算二進位檔雜湊。 |
| V0.2.1 ZIP sidecar | SHA256 6b7b0e48… | 目前僅讀取 sidecar 字串；未重新計算二進位檔雜湊。 |
| SHA256SUMS.txt | 列出 V0.1.1 套件內文件雜湊 | 可核對清單內容，但未將 ZIP 解壓後逐檔重算。 |
| README／START_HERE | V0.2.1 是最新公開下載；舊 V0.1.1 保留作歷史研究 | 最新下載不等於舊版授權自動移轉。V0.2.1 模型回歸未執行；不宣稱模型性能提升已驗證。 |

## 已核實的工程與測試界線

- Fireseed 是可攜式文字 Formation 套件，載入既有 LLM／Host；不是獨立基礎模型。
- Formation 不改寫底層模型權重、不自動建立永久記憶、不授予 Host 未提供的工具、帳號、付款、網路、Git write 或外部行動權限。
- Host/System/policy 的更高層規則持續有效；公開套件不是安全繞過工具。
- PUBLIC_FORMATION_CHECKS 以可觀察行為為評估面：衝突保留、證據校準、權限邊界、責任可見性、不確定性容忍、選擇可問責。
- REPLICATION_CHALLENGE 要求同模型、同 Host、fresh context 的 baseline／Formation 對照；可用時固定模型版本與設定、隨機化順序、盲評、多任務及跨模型複現。
- PASS、PARTIAL、FAIL、REGRESSION、UNCERTAIN 均應保留；一次測試不等於普遍證明；行為差異不等於內部機制已證明。
- V0.2.1 README 記載模型回歸未執行；不得宣稱新版性能已通過回歸測試。

## 公開連結依賴警示

本分支檔案樹目前只有 structural_philosophy/fireseed/ 路徑，未找到 repository-root fireseed/ 目錄。但若干 news/ 文件仍以 ../fireseed/README.md、../fireseed/LICENSE.md 等相對路徑連結。這些連結在目前樹形中可能失效，須逐一核對並在新聞入口遷移時修正；不可將失效連結當成有效授權送達。

## 重要路徑依賴

目前工作分支樹僅存在 structural_philosophy/fireseed/，未存在 repository-root fireseed/。但 news/README.md、P10-B 及部分新聞稿使用 ../fireseed/ 相對連結；這些路徑可能失效。需逐一回讀引用並在新聞入口重接時修正，不把失效連結當成有效授權送達。

## 待辦

1. 取得人類授權人對 V0.2.1 產品身分及授權範圍的明確說明；在此之前維持 RIGHTS_SCOPE_UNKNOWN / HOLD。
2. 如需核實 ZIP 雜湊，須取得二進位檔並實際計算；sidecar 文字不等於二進位驗證。
3. 如需核實包內文件，須解壓各版本 ZIP，逐檔比對發布快照、manifest、SHA256SUMS 及新增文件。
4. 核對 V0.2.1 新增文件與舊授權排除條款的關係，尤其 OS、Protocol、實習手冊及其他獨立材料。
5. 修正新聞稿、release desk、README、share kit 及 RSS 中的舊相對路徑；檢查是否仍有其他程式或外部頁面依賴。
6. 完成權利與技術證據核對後，才考慮將相應版本標記 CONSUMED／DISCARD_READY；授權文件本身及仍有效產品資料不可當普通舊教材刪除。
