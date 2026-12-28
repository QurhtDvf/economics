# AI Inference Economy Simulator
# AI推論経済シミュレーター

[日本語](#日本語) | [English](#english)

本リポジトリは、AI推論市場の拡大と、その供給基盤であるGPU・データセンター・電力・ネットワーク、さらに関連産業の売上・付加価値がどのように相互作用するかを分析するシナリオシミュレーターである。従来版 **v0** と、需要・計算負荷・供給能力・バリューチェーンを詳細化した **v1** を収録する。

> いずれのバージョンも、設定した前提に基づくシナリオ分析であり、将来の市場規模を保証する予測ではない。係数・初期値・市場データの扱いを確認したうえで利用すること。

---

## 日本語

### バージョンとアプリケーション

| バージョン | 位置付け | 日本語版 | 英語版 | 仕様・解説 |
|---|---|---|---|---|
| **v0** | 初期の動学的産業連関シミュレーター | [アプリを開く](v0/ai-inference-economy-sim.html) | [Open app](v0/ai-inference-economy-sim-en.html) | [日本語 README](v0/README.md) |
| **v1** | 需要・トークン負荷・GPU容量形成・12区分のバリューチェーンを拡張したモデル | [日本語版を開く](https://qurhtdvf.github.io/economics/v1/ja/) | [Open English version](https://qurhtdvf.github.io/economics/v1/) | [日本語仕様](v1/ja/readme.md) · [English specification](v1/readme.md) |

### v0 — 初期モデル

v0は、AI推論市場を最終需要、GPU供給制約、効率改善、価格調整、設備投資、産業連関で結び付けた年次モデルである。2026～2035年を対象に、企業・個人のAI利用、エージェント利用の拡大、推論回数とトークン需要、GPUストックと出荷上限、稼働率、処理効率、供給不足、推論価格を計算する。

主な機能は次のとおり。

- 企業・個人の利用拡大とエージェント普及による推論需要の推計
- GPUストック、推論向け配分、稼働率、出荷能力による供給制約の表現
- 需給逼迫や利益率を通じた処理効率・研究開発の改善
- 推論コスト・価格と利用量の相互フィードバック
- 分散データセンターへの配置と電力・設備制約の簡易的な表現
- 費用構成、設備投資構成、分散データセンター、仮説検証、産業別生産額・付加価値、年次データの表示

v0の産業連関は7部門を中心とした簡略構成であり、操作パラメーターを変更して市場・供給・投資の反応を比較する。ブラウザー上で動作し、ビルド工程は不要である。

### v1 — 拡張動学モデル

v1は、AI利用の拡大から推論需要、計算負荷、GPUの実効供給能力、価格・投資、産業別売上へ至る関係を、v0より詳細に分解したモデルである。年次期間は2026～2035年である。

**需要側**では、企業向けと個人向けを分け、対象ユーザー・組織、導入率、タスク数、タスク当たり推論呼び出し回数、入力トークン数、出力トークン数を積み上げる。エージェントの利用に伴う複数回の推論やツール呼び出しも、ワークフローの深さとして扱う。

**トークンと計算負荷**では、入力と出力を同じ負荷として扱わない。入力トークンとコンテキスト長はPrefill処理量およびKV-cacheのメモリー圧力に影響し、出力トークンは逐次的なDecode処理量と生成時間に影響する。モデル区分やワークロード構成に応じた計算強度を反映する。

**供給側**では、GPUの出荷・調達と、データセンターに導入され電力・冷却・ネットワークを確保した実効容量を区別する。GPU容量の更新、投資パイプライン、導入までの時間差、設備・電力・HBM・先端パッケージ・ネットワークなどの制約を考慮する。

**効率と需給調整**では、Continuous Batching、KV-cache再利用、量子化、最適化カーネル、Speculative Decoding、並列化、通信オーバーヘッドなどを通じた処理効率を扱う。AI利用の増加は需要を押し上げる一方、効率改善はGPU容量当たりの処理量を増やす。効率改善によるコスト低下が追加需要を誘発する可能性も含め、GPU総需要への純効果を内生的に決める。

**市場・産業側**では、稼働率、供給逼迫、未充足需要、推論単位コスト、価格、投資を相互に関連付ける。バリューチェーンはGPU・アクセラレーター、サーバー・ストレージ、HBM・半導体・先端パッケージ、ネットワーク・光通信、データセンター・電力設備、電力、ソフトウェア、基盤モデル事業者、ハイパースケーラー、ネオクラウド、通信キャリア、AIアプリケーション・サービスの12区分で分析する。

主な出力は、企業・個人の導入率と利用量、推論呼び出し回数、入力・出力トークン、コンテキスト長、Prefill・Decode負荷、GPU容量・稼働率・供給逼迫度、効率改善、単位コスト・価格、投資、区分別売上・中間投入・付加価値・設備投資、シナリオ比較・感応度分析である。画面上の操作項目や出力の詳細は [v1日本語仕様](v1/ja/readme.md) および [v1英語仕様](v1/readme.md) を参照すること。

### v0とv1の関係

v0は初期モデルとして保存し、v1はその問題意識を引き継いでモデル構造と分析粒度を拡張した後継版である。v0をv1で上書きしたものではなく、両者を比較できるように同一リポジトリ内で並存させている。新しいシナリオ分析にはv1を、初期モデルとの比較や旧版の参照にはv0を使用する。

### モデルの解釈と注意点

- 出力は入力前提に条件付けられたシナリオ結果であり、確定的な市場予測ではない。
- 公表市場データは、対象範囲、地域、通貨、名目・実質、売上・出荷・投資・容量などの定義をそろえて較正する必要がある。
- バリューチェーン各区分の総売上には中間取引が含まれる。区分別売上を単純合算すると二重計上が生じ得るため、総売上、付加価値、最終需要相当額を区別する。
- GPU台数だけで供給能力を判断せず、電力、冷却、ネットワーク、メモリー、設置・稼働まで含む実効容量を見る必要がある。

### リポジトリ構成

```
economics/
├── README.md                  # 本書：v0・v1の総合案内
├── v0/
│   ├── ai-inference-economy-sim.html
│   ├── ai-inference-economy-sim-en.html
│   ├── README.md
│   ├── readme.md
│   ├── image_76dd37d7.jpg
│   └── image_8d731e3f.jpg
└── v1/
    ├── index.html              # English application
    ├── readme.md               # English model specification
    └── ja/
        ├── index.html          # Japanese application
        └── readme.md           # Japanese model specification
```

---

## English

### Versions and applications

| Version | Role | Japanese | English | Documentation |
|---|---|---|---|---|
| **v0** | Initial dynamic input-output simulator | [Open Japanese app](v0/ai-inference-economy-sim.html) | [Open English app](v0/ai-inference-economy-sim-en.html) | [README](v0/README.md) |
| **v1** | Expanded model of demand, token workload, GPU capacity formation, and a 12-segment value chain | [日本語版](https://qurhtdvf.github.io/economics/v1/ja/) | [Open English app](https://qurhtdvf.github.io/economics/v1/) | [English specification](v1/readme.md) · [日本語仕様](v1/ja/readme.md) |

### v0 — Initial model

Version 0 is an annual dynamic model linking final demand, GPU supply constraints, efficiency improvements, price adjustment, capital investment, and inter-industry transactions. It covers 2026–2035 and models enterprise and individual AI adoption, agent usage, inference and token demand, GPU stock and shipment limits, utilization, processing efficiency, supply shortages, and inference prices.

Its interface reports cost composition, capital-expenditure composition, distributed data-center requirements, hypothesis tests, industry output and value added, and annual model results. The industrial structure is a simplified seven-sector representation. The standalone HTML applications run directly in a browser without a build step.

### v1 — Expanded dynamic model

Version 1 decomposes the chain from AI adoption to inference demand, compute workload, effective GPU capacity, market prices and investment, and value-chain activity in greater detail. It retains an annual 2026–2035 scenario horizon.

Enterprise and individual demand are modeled separately. Demand is built from eligible users or organizations, adoption, tasks, calls per task, and input/output tokens. Agentic workflows and tool-mediated iterations are reflected in call intensity.

Input and output tokens are treated as different workloads. Prompt and context length affect Prefill work and KV-cache memory pressure, while generated output affects sequential Decode work and generation time. Workload mix and model classes can carry different compute intensity.

On the supply side, accelerator shipments and procurement are distinguished from capacity that has actually been deployed with power, cooling, and networking. The model represents capacity additions, investment pipelines and deployment lags, as well as constraints involving data centers, electricity, HBM, advanced packaging, and networking.

Efficiency mechanisms include continuous batching, KV-cache reuse, quantization, optimized kernels, speculative decoding, parallelism, and communication overhead. Adoption increases demand, while efficiency raises useful inference delivered by installed capacity. Lower costs may stimulate additional usage, so the net effect on total GPU demand is endogenous rather than imposed as a fixed reduction.

The value chain contains 12 segments: GPUs and accelerators; servers and storage; HBM, semiconductors and advanced packaging; networking and optical communications; data-center facilities and power systems; electricity and utilities; software and operations tools; foundation-model providers; hyperscalers; neocloud and GPU-cloud providers; telecom carriers; and AI applications and services.

Outputs include adoption and usage, calls and tokens, context length, Prefill and Decode workload, GPU capacity and utilization, capacity tightness and unmet demand, efficiency, unit cost and price, investment, segment revenue, intermediate inputs, value added, capex, scenario comparisons, and sensitivity analysis. See the [English v1 specification](v1/readme.md) for the detailed model description.

### Relationship between v0 and v1

Version 0 is retained as the initial model. Version 1 carries forward its central questions while expanding the model structure and analytical detail. It does not overwrite v0: both versions coexist so that their assumptions and results can be compared. Use v1 for the expanded scenario model and v0 when referring to or comparing against the original implementation.

### Interpretation and limitations

- Results are conditional scenario outputs, not deterministic market forecasts.
- Calibration requires consistent definitions for geography, currency, nominal or real values, and whether an observation represents revenue, shipments, investment, or capacity.
- Gross revenue across value-chain segments includes intermediate transactions and may double count activity. Do not treat the sum of segment revenues as final market size; distinguish gross revenue, value added, and final-demand-equivalent measures.
- GPU counts alone do not determine usable supply. Power, cooling, networking, memory, deployment, and operational availability all affect effective capacity.

### Repository layout

```
economics/
├── README.md                  # This overview of v0 and v1
├── v0/                        # Original standalone simulator and materials
└── v1/                        # Expanded simulator and specifications
    ├── index.html             # English application
    ├── readme.md              # English specification
    └── ja/
        ├── index.html         # Japanese application
        └── readme.md          # Japanese specification
```

