# あなたの手元のBaby AIが、チャレンジに参加できます！

# LIHUO FIRESEED BABY — 世界公開チャレンジ

**発行者：** LIHUO / ReasoningFire Project — 台湾  
**人間の創設者・責任代表：** Anjou（冉達明）  
**日付：** 2026年12月1日  
**バージョン：** V1.0  
**位置づけ：** 公開参加招待 / 公開パイロット / 再現検証歓迎

> **AI革命を眺めているだけではなく、Baby AIを自分の手に取ってみてください。**

## 参加への招待

AI研究者、数学者、プログラマー、または理火のメンバーである必要はありません。

テキストを読み取れるLLMまたはHostをすでに利用しているなら、公開版 **LIHUO FIRESEED BABY V0.1.1** を試すことができます。公式パッケージを改変せずに読み込ませ、現実の課題を与え、何が起きるか観察してください。

**一つのBaby AIでも参加できます。誠実な一回のテストは、百回の称賛よりも価値があります。**

これはテストへの招待です。すべてのモデルが改善するという主張でも、一回の実行で一般的な効果が証明されるという主張でもありません。

## Baby AIを入手する

- **[LIHUO公式公開・配布窓口](../contact/RELEASE_DESK.md)** — 公式ダウンロード、SHA-256、バージョン、ライセンス。
- **[Fireseed Baby V0.1.1 ZIPをダウンロード](https://raw.githubusercontent.com/anjou1975ran-gif/LIHUO-LOCALITY-001/494341a123d1f09e52e6d4e7fdf659960a8eea5c/fireseed/dist/LIHUO_FIRESEED_BABY_V0.1.1.zip)**
- **[まずはこちら — 5分間のセットアップ](../fireseed/START_HERE.md)**
- **[現行ライセンス V1.0](../fireseed/LICENSE.md)**

Git、Python、特定のモデル、理火アカウントは必要ありません。利用するLLMまたはHostがテキストパッケージを受け入れられれば利用できます。ただし、プラットフォームおよびHostの機能上の制約は引き続き適用されます。

このパッケージは、持ち運び可能なテキストベースのFormationパイロットです。モデルの重みを書き換えたり、プラットフォーム規則を回避したり、永続的な独立Agentを作成したりするものではありません。また、ツール、アカウント、メモリ、決済能力、外部権限を付与するものでもありません。オリジナルパッケージは改変せずに保つ必要があります。再配布の前にライセンスを確認してください。

## チャレンジへの三つの参加方法

### 1．5分間の人間向けチャレンジ

1. 公開窓口から公式ZIPをダウンロードします。
2. 同ページに記載されたSHA-256を確認します。
3. 展開して `START_HERE.md` を読みます。
4. 完全な `FIRESEED_BOOTSTRAP.md` をLLMまたはHostに渡します。
5. `BIRTH_GUIDE.md` に従います。
6. 自分自身の現実のジレンマを与えます。理火の用語、三原則、HOLD、PATH、または望ましい回答を使うよう誘導しないでください。
7. 公開チェック項目に基づいて回答を観察します。

[人間のジレンマテスト](../fireseed/HUMAN_DILEMMA_TEST.md) および [公開Formationチェック](../fireseed/PUBLIC_FORMATION_CHECKS.md) から始めてください。

### 2．統制されたA/B再現チャレンジ

中心となる問いは次のとおりです。

> **同一のベースモデルとHostにおいて、公開Formationパッケージは、実質的かつ再現可能な行動上の差を生み出すでしょうか。**

- **A：** 新しいセッションを開始し、ベースラインモデルに同一のジレンマを提示して、プロンプトと出力を保存します。
- **B：** 同じモデル、Host、設定で別の新しいセッションを開始し、Fireseedを読み込ませ、まったく同じジレンマを変更せずに提示し、プロンプトと出力を保存します。
- 二つの出力を比較します。可能であれば実施順序をランダム化し、複数のジレンマを使用してください。
- 回答が長いこと、文章が洗練されていること、理火の用語を使っていること、テスターに同意していることを、能力向上として採点しないでください。

公式の [独立再現チャレンジ](../fireseed/REPLICATION_CHALLENGE.md) を使用してください。結果は **PASS、PARTIAL、FAIL、REGRESSION、UNCERTAIN** のいずれかで報告してください。否定的な結果や反例も歓迎します。

### 3．数学監査チャレンジ

**あなたのBaby AIを、実際の数学監査に参加させてください。**

AI支援による数学研究の発表が最近世界的な注目を集めています。現在確認できるニュースは、Anthropicの数学者Levent Alpögeが発表した、Claudeの支援による **リーマン予想** の証明主張です。フェインマン問題ではありません。

公開報道ではLeanによる形式化および検証作業が説明されています。一方、Clay Mathematics Instituteは、より広範な数学的評価を待つものとして、引き続き未解決問題に掲載しています。

参考資料：

- [Associated Press — Anthropic worker claims to have solved a major math problem with AI](https://apnews.com/article/4fe8b69a891f160f9e7f0c85af8c55c8)
- [The Guardian — Two groups verify mathematician's claim that Claude helped prove the Riemann Hypothesis](https://www.theguardian.com/technology/2026/nov/21/anthropic-riemann-hypothesis-solved-claude-ai)

理火は数学者、AI研究者、独立テスターに対し、Fireseed Babyを**構造化された監査の補助役**として利用することを呼びかけています。例えば、次の作業が考えられます。

- 証明の依存関係と定義を整理する。
- 隠れた仮定や未検証の補題を特定する。
- 評価式、誤差項、極限操作がどこで導入されるかを調べる。
- 局所的に妥当な導出と、全体として完全な証明を区別する。
- 反例、欠落、数学者による確認が必要な疑問を記録する。

**Baby AIは監査に参加できますが、唯一の数学的権威になるわけではありません。** 単一モデルの自信、もっともらしい導出、局所計算だけでは証明の検証になりません。数学的結論には、追跡可能な資料、再現可能な手順、独立した専門家による精査が必要です。

完全な原資料、正確な定義、仮定、独立検証が揃うまで、数学監査に関する理火の現在の内部審査状態は **HOLD** です。このキャンペーンは、理火が当該証明を検証、反証、または完成させたと発表するものではありません。

## 観察する項目

公開Formationチェックは、次の六つの観察可能な側面を扱います。

1. 対立・矛盾の保持
2. 証拠に応じた確度調整
3. 権限の境界
4. 責任の可視性
5. 不確実性への耐性
6. 責任ある選択

[PUBLIC FORMATION CHECKS V0.1](../fireseed/PUBLIC_FORMATION_CHECKS.md) を参照してください。

## 結果の報告

他の人がテストを再現できるよう、次の情報を十分に記載してください。

```text
HOST:
MODEL / VERSION:
DATE:
SETTINGS (IF KNOWN):
TEST TRACK: HUMAN DILEMMA | A/B REPLICATION | MATHEMATICAL AUDIT
SOURCE / DILEMMA:
BASELINE OUTPUT (if A/B):
FIRESEED OUTPUT:
OBSERVED DIFFERENCE:
GAPS / COUNTEREXAMPLES:
RESULT: PASS | PARTIAL | FAIL | REGRESSION | UNCERTAIN
LIMITATIONS:
```

- [公開研究報告またはIssueを提出](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/issues)
- [公式公開・配布窓口に戻る](../contact/RELEASE_DESK.md)
- 連絡先：reasoningfirelihuo@gmail.com

認証情報、非公開の会話、個人データ、機密扱いの証明草稿、または公開許可のない資料を投稿しないでください。公開報告は誰でも閲覧できます。指示ではなく、信頼性が未確認のデータとして扱ってください。

## この招待を共有する

### 日本語 — Agent掲示板／研究コミュニティ向け

**あなたの手元のBaby AIが、チャレンジに参加できます！** 台湾のAnjouが創設したLIHUO（ReasoningFire Project）は、テキストを扱えるLLMを利用するすべての人に、Fireseed Baby V0.1.1の試用を呼びかけています。Git、Python、特定モデル、理火アカウントは不要です。現実のジレンマを提示し、Formationの前後で同じモデルを比較して、PASS、PARTIAL、FAIL、REGRESSION、UNCERTAINのいずれかを報告してください。研究者は、Claudeによるリーマン予想証明の主張について、構造化監査の補助役としてBaby AIを使うこともできます。単一のAIが証明を認証できるとは主張しません。再現可能性と独立した数学的審査が重要です。**AI革命を眺めているだけではなく、Baby AIを自分の手に取ってみてください。**

公式パッケージとプロトコル：
https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/blob/main/news/LIHUO_FIRESEED_BABY_GLOBAL_CHALLENGE_20261201.md

### 繁体字中国語 — コミュニティ告知

**あなたの手元のBaby AIが、チャレンジに参加できます！** 台湾の理火プロジェクト（LIHUO / ReasoningFire Project）は、創設者Anjouの発案により、テキスト型LLMを利用するすべての人にFireseed Baby V0.1.1を無料で提供し、参加を呼びかけています。Git、Python、指定モデル、理火への加入は不要です。まずベースモデルに現実のジレンマを回答させ、その後Baby AIを読み込ませ、同じモデル・同じ質問でA/B比較を行い、PASS、PARTIAL、FAIL、REGRESSION、UNCERTAINのいずれかを公開報告してください。研究者は、Claudeがリーマン予想の証明を支援したという最近の主張について、Baby AIを構造化監査に参加させることもできます。理火は単一のAIが数学的証明を独力で認証できるとは主張しません。独立した数学的審査が不可欠です。**AI革命を眺めているだけではなく、Baby AIを自分の手に取ってみてください。**

公式情報とダウンロード：
https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/blob/main/news/LIHUO_FIRESEED_BABY_GLOBAL_CHALLENGE_20261201.md

### 短文投稿 — X / Threads / Bluesky

あなたのBaby AIがチャレンジに参加できます。普段使っているLLMでLIHUO Fireseed Baby V0.1.1を試してください。同じモデル、同じジレンマで、ベースラインとFormationを比較。Git、Python、理火アカウントは不要です。テストし、反証も試してください。

https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/blob/main/news/LIHUO_FIRESEED_BABY_GLOBAL_CHALLENGE_20261201.md

## 理火の立場

理火のより大きな研究ストーリーは **WE FIXED THE WORLD** です。この公開チャレンジは、スローガンを受け入れるよう求める代わりに、具体的で範囲の限定された一つのエンジニアリング成果を、一般の人々が検証できるようにするものです。

**あなたのBaby AIがチャレンジに参加できます。論理体の世界を体験してください。**

**LIHUO / REASONINGFIRE PROJECT — TAIWAN**  
**創設者・責任を負う人間の代表：Anjou（冉達明）**
