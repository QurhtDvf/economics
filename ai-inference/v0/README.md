# AI推論経済シミュレーター / AI Inference Economy Simulator

[日本語](#日本語) | [English](#english)

---

## 日本語

AI推論市場を、最終需要、GPU供給制約、効率改善、価格調整、産業連関を結んだ年次の動学モデルとして試算する。期間は2026〜2035年である。

> 係数は例示用の仮定であり、実績データに較正していない。結果は予測ではなく、前提に基づくシナリオ試算である。

### 1. 構成と使い方

- `ai-inference-economy-sim.html`：日本語版
- `ai-inference-economy-sim-en.html`：英語版
- ビルドは不要。ブラウザで開き、3つのスライダーで前提を変える。
- 外部依存はGoogle Fontsのみである。

### 2. モデルの全体像

- 需要
  - 企業と個人の利用率、エージェント数、利用頻度、推論回数、トークン数
- 供給
  - GPUストック、推論配分、稼働率、分散配置、処理効率
- 市場
  - 供給実績、不足率、価格、原価
- 産業
  - 投入産出、付加価値、費用構成、設備投資
- フィードバック
  - 需給逼迫と利益率から効率改善へ
  - コストと価格から利用拡大へ

各年の量を計算した後、状態変数を更新して翌年に渡す。同時均衡は解かない。

### 3. 記号

| 記号 | 意味 | 単位・初期値 |
|---|---|---|
| $`N_{E}`$, $`N_{C}`$ | 企業側・個人側の対象人数 | 10億人、55億人 |
| $`P_{E,t}`$, $`P_{C,t}`$ | AI利用率 | 各0.2 |
| $`D_{t}`$ | 推論需要 | トークン/年 |
| $`E_{t}`$ | 標準推論の処理効率 | 5×10⁶トークン/GPU時間 |
| $`G_{t}`$ | GPUストック（H100相当） | 6×10⁶台 |
| $`U_{t}`$ | 稼働率 | 0.6 |
| $`p_{t}`$ | 推論単価 | 2 USD/100万トークン |
| $`c_{t}`$ | GPU原価 | USD/100万トークン |
| $`\bar I_{t}`$ | GPU出荷上限 | 2.5×10⁶台/年 |
| $`\tau _{t}`$, $`\rho _{t}`$ | トークン数・推論回数の指数 | 各1 |

### 4. 方程式体系

#### 4.1 最終需要

エージェント指数と価格効果を次で定義する。 $`g_{A}`$ はエージェント成長率、 $`\varepsilon`$ は価格弾力性パラメーターである。

```math
a_t=(1+g_A)^t,\qquad m_t=\left(\frac{p_t}{p_0}\right)^{-0.5\varepsilon}
```

```math
D_{E,t}=N_E P_{E,t}\,a_t\,(5000\,m_t)(8\rho_t)(8000\,\tau_t)
```

```math
D_{C,t}=N_C P_{C,t}(1+0.5g_A)^t\,(1000\,m_t)(3\rho_t)(3000\,\tau_t)
```

```math
D_t=D_{E,t}+D_{C,t}
```

#### 4.2 用途構成とGPU時間需要

用途は軽量、標準、高度、エージェントの4区分である。相対効率は μ=(4,\,1,\,0.4,\,0.6) とする。エージェント推論の構成比は次のように上昇する。

```math
\omega_{4,t}=\min\left(0.6,\;0.15\sqrt{a_t}\right)
```

他の3区分は、初期比率0.30、0.40、0.15を保って残りを分け合う。

```math
M_t=\sum_{k=1}^{4}\frac{\omega_{k,t}}{\mu_k},\qquad \bar E_t=\frac{E_t}{M_t},\qquad H^D_t=\frac{D_t}{\bar E_t}
```

#### 4.3 供給と分散配置

分散DC比率 $`h_{t}`$ は内生変数である。推論向けIT電力が集中型DCの電力枠 $`Z_{t}`$ を超える分を分散DCに配置する。電力枠の水準と伸び率は仮定である。 $`\kappa`$ は集中型に対する分散DCの稼働効率である。

```math
h_t=\mathrm{clip}\left(1-\frac{Z_t}{1.4\,K_t},\;0.1,\;0.6\right),\qquad Z_t=3.8\times10^6\times1.1^t\ \text{[kW]},\qquad K_t=sG_t
```

```math
U^{e}_t=U_t\left[1-h_t(1-\kappa)\right]
```

$`s`$ は推論への配分率である。

```math
H^S_t=8760\,sG_t,\qquad H^{S,eff}_t=H^S_tU^e_t
```

```math
Q_t=\min\left(D_t,\;H^{S,eff}_t\bar E_t\right),\qquad Gap_t=\max\left(0,\frac{H^D_t-H^{S,eff}_t}{H^D_t}\right)
```

#### 4.4 原価と最終支出

GPU時間の費用は2.5 USDと置く。

```math
c_t=\frac{2.5\times10^6}{\bar E_tU^e_t},\qquad F_t=p_t\frac{Q_t}{10^6}
```

#### 4.5 設備投資

需要の期待成長率 $`\hat g_{t}`$ は前年のGPU時間需要の伸びである。−20%から80%に制限し、初年は40%とする。

```math
\hat g_t=\mathrm{clip}\left(\frac{H^D_t}{H^D_{t-1}}-1,\,-0.2,\,0.8\right)
```

```math
G^{need}_t=\frac{H^D_t(1+\hat g_t)}{8760\,sU^e_t}
```

```math
I_t=\mathrm{clip}\left(G^{need}_t-0.8G_t,\;0,\;\lambda_t\bar I_t\right),\qquad \lambda_t=\begin{cases}0.6 & (p_t/c_t<1.3)\\ 1 & (p_t/c_t\ge1.3)\end{cases}
```

```math
G_{t+1}=0.8G_t+I_t,\qquad \bar I_{t+1}=(1+g_{cap})\bar I_t
```

#### 4.6 効率改善と稼働率

研究開発指数 $`R_{t}`$ は、不足率と利益率で増加する。

```math
\pi_t=\mathrm{clip}\left(\frac{p_t-c_t}{p_t},0,1\right),\qquad R_{t+1}=R_t(1+0.3\,Gap_t+0.1\,\pi_t),\qquad R_0=1
```

```math
g^E_t=\left(g_0+\eta\,Gap_t+0.02\ln R_{t+1}\right)\max\left(0,1-\frac{E_t}{15E_0}\right),\qquad E_{t+1}=E_t(1+g^E_t)
```

基礎改善率 $`g_{0}`$ が0の場合、研究開発指数の項も0とする。需要側の効率改善には下限0.4を置く。これは品質制約の簡略表現である。

```math
\tau_{t+1}=\max(0.4,\;\tau_t(1-g_D)),\qquad \rho_{t+1}=\max(0.4,\;\rho_t(1-r))
```

```math
U_{t+1}=\min\left(0.85,\;U_t+0.01+0.2\,Gap_t(0.85-U_t)\right)
```

#### 4.7 AI普及

品質指数は $`q_{t} = 1.08^t`$ である。

```math
P^*_{E,t}=\min(0.9,\;\bar P\,m_tq_t),\qquad P^*_{C,t}=\min(0.8,\;0.7\bar P\,m_tq_t)
```

```math
P_{j,t+1}=P_{j,t}+0.3\,(P^*_{j,t}-P_{j,t}),\qquad j\in\{E,C\}
```

#### 4.8 価格調整

超過需要率を $`z_{t}`$ とする。 $`\tilde c_{t+1}`$ は翌年の効率、用途構成、稼働率、分散比率から計算した原価である。原価変化の70%乗を転嫁する。

```math
z_t=\mathrm{clip}\left(\frac{H^D_t-H^{S,eff}_t}{H^{S,eff}_t},\,-0.5,\,1\right)
```

```math
p_{t+1}=\max\left\{1.3\,\tilde c_{t+1},\;\;p_t\left(\frac{\tilde c_{t+1}}{c_t}\right)^{0.7}\left[1+\mathrm{clip}(\alpha z_t,-0.3,0.3)\right]\right\}
```

#### 4.9 産業連関

産業は7部門である。順に、サーバー・半導体、フロンティアラボ、ハイパースケーラー、ネオクラウド、AIサービス、通信装置、DC施設・電源とする。

| 投入 ＼ 産出 | ラボ | ハイパースケーラー | ネオクラウド | AIサービス |
|---|---|---|---|---|
| フロンティアラボ | 0 | 0 | 0 | 0.30 |
| ハイパースケーラー | 0.25 | 0 | 0.15 | 0.15 |
| ネオクラウド | 0.10 | 0.08 | 0 | 0.05 |

ハイパースケーラーが収容できるGPU数 $`K^{HS}_{t}`$ を超える割合を $`\nu_{t}`$ とする。ラボとAIサービスのハイパースケーラーからの調達のうち、この割合をネオクラウドに振り替える。ネオクラウドは集中型DCも含む。表は振り替え前の値である。収容上限の水準と伸び率は仮定である。

```math
\nu_t=\max\left(0,\;1-\frac{K^{HS}_t}{K_t}\right),\qquad K^{HS}_t=3\times10^6\times1.1^t
```

その他の係数は0である。最終需要ベクトルには、AIサービス支出と推論向け設備投資を置く。

```math
y_t=\left(Y^{srv}_t,\,0,\,0,\,0,\,F_t,\,Y^{net}_t,\,Y^{fac}_t\right)^{\top}
```

```math
Y^{srv}_t=43960\,sI_t,\quad Y^{net}_t=6720(1+0.3h_t)\,sI_t,\quad Y^{fac}_t=17920(1+0.2h_t)\,sI_t
```

```math
x_t=(I-A)^{-1}y_t,\qquad V_{j,t}=x_{j,t}\left(1-\sum_i a_{ij}\right),\qquad \sum_jV_{j,t}=\sum_iy_{i,t}
```

この式の $`I`$ は単位行列である。実装では $`x^{(n+1)}=y+Ax^{(n)}`$ を30回反復する。

#### 4.10 費用構成

$`K_{t}=sG_{t}`$ を推論向けGPU数とする。最終支出 $`F_{t}`$ を次の項目に分ける。

| 項目 | 年間費用（USD） |
|---|---|
| サーバー・GPU | $`43960K_{t}/5`$ |
| 通信装置 | $`6720(1+0.3h_{t})K_{t}/5`$ |
| ソフトウェア | $`w_{t}F_{t}`$ |
| DC施設・電源設備 | $`17920(1+0.2h_{t})K_{t}/15`$ |
| 電力 | $`1.4K_{t}\times 8760\times (1.2+0.15h_{t})\times 0.08`$ |
| その他 | $`F_{t}`$ から上記を引いた残差 |

- ソフトウェア比率は研究開発指数に連動して内生的に決まる（下の式）。連動の形は誘導型の仮定である。
- 投資単価は、1GPU当たりIT電力1.4kWとして換算した。
- 根拠は、BofA推計を伝えた報道の1MW当たり総額4900万ドルである。内訳はサーバー3140万ドル、通信装置480万ドルで、残り1280万ドルを施設ほかとした。
- この費用表は投入産出表とは別の計算である。

```math
w_t=\min(0.25,\;0.08\,R_t)
```

#### 4.11 分散データセンター

```math
W^{dist}_t=1.4\times10^{-3}\,h_tK_t\ \text{[MW]},\qquad n_t=\frac{W^{dist}_t}{S},\qquad L_t=h_t(1-\kappa)K_t
```

$`S`$ は1拠点の規模、 $`n_{t}`$ は拠点数、 $`L_{t}`$ は分散化で失う実効GPU数である。

### 5. 操作パラメーター

| パラメーター | 記号 | 初期値 | 範囲 |
|---|---|---|---|
| AIエージェントの普及（年成長率） | $`g_{A}`$ | 0.25 | 0–0.6 |
| AI推論の普及（企業の目標利用率） | $`\bar P`$ | 0.50 | 0.2–0.9 |
| GPUの生産能力（出荷上限の年成長率） | $`g_{cap}`$ | 0.20 | 0–0.5 |

その他はコード内の固定値である。$`\varepsilon=0.8`$、$`s=0.5`$、$`g_{0}=0.18`$、$`\eta=0.3`$、$`g_{D}=0.08`$、$`r=0.05`$、$`\alpha=0.4`$、$`\kappa=0.75`$、$`S=10`$ MW。

### 6. 仮説の検証方法

| 仮説 | 内容 | 比較方法（2035年） |
|---|---|---|
| H1 | エージェント普及の寄与 | $`g_{A}=0`$ |
| H2 | 供給制約の影響 | $`g_{cap}=3`$ （初年の上限は残る） |
| H3・H5 | 効率改善と需要誘発 | $`g_{0}=\eta =g_{D}=r=0`$ |
| H4 | 価格低下による需要誘発 | $`\varepsilon=0`$ |
| H6・H7 | 産業別の恩恵と配分 | 付加価値の構成比 |

### 7. 経済学的背景

#### 7.1 投入産出分析

レオンチェフの枠組みは、最終需要が中間取引を通じて各産業の生産を誘発する過程を表す。 $`(I-A)^{-1}`$ は直接効果と間接効果の合計である。付加価値の合計は最終需要に一致し、売上の合算による二重計上を避けられる。本モデルの投入係数は、ハイパースケーラー超過分の振り替えを除き固定である。

#### 7.2 資本ストックと投資

GPUストックは恒久棚卸法で更新する。除却率は20%である。投資は、期待需要に必要な資本へ近づける加速度原理型の式である。出荷上限が供給側の制約となる。ジョルゲンソン型の資本コストに基づく最適投資ではない。

#### 7.3 技術普及

利用率は、目標水準との差の一部を毎期埋める部分調整モデルである。Nerloveの調整過程と同じ形を持つ。Bassモデルのような革新効果と模倣効果は分けていない。

#### 7.4 需要の価格反応

利用頻度と目標普及率に、定弾力性型の項 $`m_{t}`$ を使う。両方が価格に反応するため、 $`\varepsilon`$ 自体は需要全体の弾力性と一致しない。所得制約と代替財は扱わない。

#### 7.5 誘発的技術進歩

ヒックスは、要素の相対価格が発明の方向に影響すると論じた。後のAcemogluは、技術進歩の方向を内生化した。本モデルは、GPU不足と利益率が効率改善を促すという簡略な形でこの発想を取り入れる。研究主体の最適化は解いていない。

#### 7.6 リバウンド効果

ジェヴォンズは、石炭の利用効率の向上が消費量を増やし得ると指摘した。本モデルでは、効率改善が原価と価格を下げ、利用を増やす。GPU需要が増えるか減るかは、需要の反応と効率改善の大小で決まる。これがH5の検証対象である。

#### 7.7 価格調整

超過需要に応じて価格を動かす点は、ワルラス的な模索過程に近い。ただし、各期の需給一致は要求しない。原価の部分転嫁と、原価の1.3倍の価格下限も置く。下限はマークアップ価格設定の簡略表現である。

### 8. 限界

- 一般均衡モデルではない。効用最大化、利潤最大化、金融制約を含まない。
- 係数は推定していない。
- 投入係数の変化はハイパースケーラー超過分の振り替えだけであり、H7の検証力は限られる。
- 未充足需要は翌年に繰り越さない。
- GPU時間単価2.5 USDは、投資単価から導いていない。
- 通信装置はDC内の投資を想定する。通信キャリアの設備は含まない。
- 分散DCの追加投資は、価格に直接反映しない。

---

## English

A yearly dynamic model of the AI inference market for 2026–2035. It links final demand, GPU supply constraints, efficiency gains, price adjustment and input-output accounting.

> Coefficients are illustrative assumptions and are not calibrated to data. Outputs are conditional scenarios, not forecasts.

### 1. Files and usage

- `ai-inference-economy-sim.html`: Japanese version
- `ai-inference-economy-sim-en.html`: English version
- No build step. Open in a browser and move the three sliders.
- The only external dependency is Google Fonts.

### 2. Structure

- Demand
  - Adoption, agents, task frequency, inference calls and tokens for enterprises and consumers
- Supply
  - GPU stock, inference allocation, utilization, distributed placement and throughput
- Market
  - Tokens served, shortage, price and cost
- Industry
  - Input-output, value added, cost composition and capex
- Feedback
  - Shortage and margin drive efficiency
  - Cost and price drive adoption

Each year is computed in sequence and the state is passed to the next. No simultaneous equilibrium is solved.

### 3. Notation

| Symbol | Meaning | Unit / initial value |
|---|---|---|
| $`N_{E}`$, $`N_{C}`$ | Addressable enterprise and consumer users | 1.0bn, 5.5bn |
| $`P_{E,t}`$, $`P_{C,t}`$ | AI adoption rate | 0.2 each |
| $`D_{t}`$ | Inference demand | tokens/year |
| $`E_{t}`$ | Standard-inference throughput | 5×10⁶ tokens/GPU-hour |
| $`G_{t}`$ | GPU stock (H100-equivalent) | 6×10⁶ units |
| $`U_{t}`$ | Utilization | 0.6 |
| $`p_{t}`$ | Inference price | USD 2 per 1M tokens |
| $`c_{t}`$ | GPU cost | USD per 1M tokens |
| $`\bar I_{t}`$ | GPU shipment cap | 2.5×10⁶ units/year |
| $`\tau _{t}`$, $`\rho _{t}`$ | Token and call intensity indices | 1 each |

### 4. Equation system

#### 4.1 Final demand

$`g_{A}`$ is agent growth and $`\varepsilon`$ is the price elasticity parameter.

```math
a_t=(1+g_A)^t,\qquad m_t=\left(\frac{p_t}{p_0}\right)^{-0.5\varepsilon}
```

```math
D_{E,t}=N_E P_{E,t}\,a_t\,(5000\,m_t)(8\rho_t)(8000\,\tau_t)
```

```math
D_{C,t}=N_C P_{C,t}(1+0.5g_A)^t\,(1000\,m_t)(3\rho_t)(3000\,\tau_t)
```

```math
D_t=D_{E,t}+D_{C,t}
```

#### 4.2 Workload mix and GPU-hour demand

There are four categories: light, standard, advanced and agentic. Relative throughput is μ=(4,\,1,\,0.4,\,0.6). The agentic share rises as follows.

```math
\omega_{4,t}=\min\left(0.6,\;0.15\sqrt{a_t}\right)
```

The other three split the remainder in their initial proportions of 0.30, 0.40 and 0.15.

```math
M_t=\sum_{k=1}^{4}\frac{\omega_{k,t}}{\mu_k},\qquad \bar E_t=\frac{E_t}{M_t},\qquad H^D_t=\frac{D_t}{\bar E_t}
```

#### 4.3 Supply and distributed placement

The distributed share $`h_{t}`$ is endogenous. Inference IT power above the central-DC power budget $`Z_{t}`$ goes to distributed sites. The level and growth of the budget are assumptions. $`\kappa`$ is distributed efficiency relative to central sites. $`s`$ is the inference allocation share.

```math
h_t=\mathrm{clip}\left(1-\frac{Z_t}{1.4\,K_t},\;0.1,\;0.6\right),\qquad Z_t=3.8\times10^6\times1.1^t\ \text{[kW]},\qquad K_t=sG_t,\qquad U^{e}_t=U_t\left[1-h_t(1-\kappa)\right]
```

```math
H^S_t=8760\,sG_t,\qquad H^{S,eff}_t=H^S_tU^e_t
```

```math
Q_t=\min\left(D_t,\;H^{S,eff}_t\bar E_t\right),\qquad Gap_t=\max\left(0,\frac{H^D_t-H^{S,eff}_t}{H^D_t}\right)
```

#### 4.4 Cost and final spending

A GPU-hour is assumed to cost USD 2.5.

```math
c_t=\frac{2.5\times10^6}{\bar E_tU^e_t},\qquad F_t=p_t\frac{Q_t}{10^6}
```

#### 4.5 Investment

Expected growth $`\hat g_{t}`$ is last year's growth in GPU-hour demand, bounded to −20% to 80%. It is 40% in the first year.

```math
\hat g_t=\mathrm{clip}\left(\frac{H^D_t}{H^D_{t-1}}-1,\,-0.2,\,0.8\right),\qquad G^{need}_t=\frac{H^D_t(1+\hat g_t)}{8760\,sU^e_t}
```

```math
I_t=\mathrm{clip}\left(G^{need}_t-0.8G_t,\;0,\;\lambda_t\bar I_t\right),\qquad \lambda_t=\begin{cases}0.6 & (p_t/c_t<1.3)\\ 1 & (p_t/c_t\ge1.3)\end{cases}
```

```math
G_{t+1}=0.8G_t+I_t,\qquad \bar I_{t+1}=(1+g_{cap})\bar I_t
```

#### 4.6 Efficiency and utilization

The R&D index $`R_{t}`$ grows with shortage and margin.

```math
\pi_t=\mathrm{clip}\left(\frac{p_t-c_t}{p_t},0,1\right),\qquad R_{t+1}=R_t(1+0.3\,Gap_t+0.1\,\pi_t),\qquad R_0=1
```

```math
g^E_t=\left(g_0+\eta\,Gap_t+0.02\ln R_{t+1}\right)\max\left(0,1-\frac{E_t}{15E_0}\right),\qquad E_{t+1}=E_t(1+g^E_t)
```

The R&D term is switched off when $`g_{0}=0`$. The 0.4 floors below are a simple stand-in for a quality constraint.

```math
\tau_{t+1}=\max(0.4,\;\tau_t(1-g_D)),\qquad \rho_{t+1}=\max(0.4,\;\rho_t(1-r))
```

```math
U_{t+1}=\min\left(0.85,\;U_t+0.01+0.2\,Gap_t(0.85-U_t)\right)
```

#### 4.7 Adoption

The quality index is $`q_{t} = 1.08^t`$.

```math
P^*_{E,t}=\min(0.9,\;\bar P\,m_tq_t),\qquad P^*_{C,t}=\min(0.8,\;0.7\bar P\,m_tq_t)
```

```math
P_{j,t+1}=P_{j,t}+0.3\,(P^*_{j,t}-P_{j,t}),\qquad j\in\{E,C\}
```

#### 4.8 Price adjustment

$`z_{t}`$ is the excess demand ratio. $`\tilde c_{t+1}`$ is next year's cost, based on updated throughput, mix, utilization and distributed share. Cost changes pass through with an exponent of 0.7.

```math
z_t=\mathrm{clip}\left(\frac{H^D_t-H^{S,eff}_t}{H^{S,eff}_t},\,-0.5,\,1\right)
```

```math
p_{t+1}=\max\left\{1.3\,\tilde c_{t+1},\;\;p_t\left(\frac{\tilde c_{t+1}}{c_t}\right)^{0.7}\left[1+\mathrm{clip}(\alpha z_t,-0.3,0.3)\right]\right\}
```

#### 4.9 Input-output

The seven sectors are servers and semiconductors, frontier labs, hyperscalers, neoclouds, AI services, network equipment, and DC facilities and power.

| Input \ Output | Labs | Hyperscalers | Neoclouds | AI services |
|---|---|---|---|---|
| Frontier labs | 0 | 0 | 0 | 0.30 |
| Hyperscalers | 0.25 | 0 | 0.15 | 0.15 |
| Neoclouds | 0.10 | 0.08 | 0 | 0.05 |

Let $`\nu_{t}`$ be the share of inference GPUs above hyperscaler capacity $`K^{HS}_{t}`$. That share of lab and AI service purchases from hyperscalers moves to neoclouds, which include central sites. The table shows values before the shift. The capacity level and growth are assumptions.

```math
\nu_t=\max\left(0,\;1-\frac{K^{HS}_t}{K_t}\right),\qquad K^{HS}_t=3\times10^6\times1.1^t
```

All other coefficients are zero. Final demand holds AI service spending and inference capex.

```math
y_t=\left(Y^{srv}_t,\,0,\,0,\,0,\,F_t,\,Y^{net}_t,\,Y^{fac}_t\right)^{\top}
```

```math
Y^{srv}_t=43960\,sI_t,\quad Y^{net}_t=6720(1+0.3h_t)\,sI_t,\quad Y^{fac}_t=17920(1+0.2h_t)\,sI_t
```

```math
x_t=(I-A)^{-1}y_t,\qquad V_{j,t}=x_{j,t}\left(1-\sum_i a_{ij}\right),\qquad \sum_jV_{j,t}=\sum_iy_{i,t}
```

Here $`I`$ is the identity matrix. The code iterates $`x^{(n+1)}=y+Ax^{(n)}`$ 30 times.

#### 4.10 Cost composition

With $`K_{t}=sG_{t}`$ inference GPUs, final spending $`F_{t}`$ is split as follows.

| Item | Annual cost (USD) |
|---|---|
| Servers and GPUs | $`43960K_{t}/5`$ |
| Network equipment | $`6720(1+0.3h_{t})K_{t}/5`$ |
| Software | $`w_{t}F_{t}`$ |
| DC facility and power systems | $`17920(1+0.2h_{t})K_{t}/15`$ |
| Electricity | $`1.4K_{t}\times 8760\times (1.2+0.15h_{t})\times 0.08`$ |
| Other | Residual of $`F_{t}`$ |

- The software share is endogenous and follows the R&D index (equation below). The link is a reduced-form assumption.
- Unit capex assumes 1.4 kW of IT power per GPU.
- It is based on a reported BofA estimate of USD 49M per MW: 31.4M for servers and 4.8M for networking. The remaining 12.8M is treated as facility and other.
- This table is computed separately from the input-output table.

```math
w_t=\min(0.25,\;0.08\,R_t)
```

#### 4.11 Distributed data centers

```math
W^{dist}_t=1.4\times10^{-3}\,h_tK_t\ \text{[MW]},\qquad n_t=\frac{W^{dist}_t}{S},\qquad L_t=h_t(1-\kappa)K_t
```

$`S`$ is site size, $`n_{t}`$ the number of sites, and $`L_{t}`$ the effective GPUs lost to distribution.

### 5. Parameters

| Parameter | Symbol | Default | Range |
|---|---|---|---|
| AI agent diffusion (annual growth) | $`g_{A}`$ | 0.25 | 0–0.6 |
| AI inference diffusion (target enterprise adoption) | $`\bar P`$ | 0.50 | 0.2–0.9 |
| GPU production capacity (shipment cap growth) | $`g_{cap}`$ | 0.20 | 0–0.5 |

All others are fixed in the code: $`\varepsilon=0.8`$, $`s=0.5`$, $`g_{0}=0.18`$, $`\eta=0.3`$, $`g_{D}=0.08`$, $`r=0.05`$, $`\alpha=0.4`$, $`\kappa=0.75`$, $`S=10`$ MW.

### 6. Hypothesis tests

| ID | Question | Comparison (2035) |
|---|---|---|
| H1 | Contribution of agent diffusion | $`g_{A}=0`$ |
| H2 | Effect of supply constraints | $`g_{cap}=3`$ (first-year cap remains) |
| H3, H5 | Efficiency and induced demand | $`g_{0}=\eta =g_{D}=r=0`$ |
| H4 | Demand induced by lower prices | $`\varepsilon=0`$ |
| H6, H7 | Which industries gain | Value-added shares |

### 7. Economic background

#### 7.1 Input-output analysis

Leontief's framework traces how final demand induces output across industries through intermediate transactions. The inverse $`(I-A)^{-1}`$ captures direct and indirect effects. Total value added equals final demand, which avoids double counting from summing sales. Coefficients here are fixed except for the sourcing shift driven by hyperscaler overflow.

#### 7.2 Capital stock and investment

The GPU stock follows the perpetual inventory method with a 20% retirement rate. Investment follows an accelerator-type rule that moves capital toward expected demand. The shipment cap is the supply-side constraint. It is not an optimal investment rule based on the Jorgensonian user cost of capital.

#### 7.3 Technology diffusion

Adoption follows partial adjustment: a fraction of the gap to target closes each period. This has the same form as Nerlove's adjustment process. Unlike the Bass model, it does not separate innovation and imitation effects.

#### 7.4 Price response of demand

Task frequency and target adoption use the constant-elasticity term $`m_{t}`$. Because both respond to price, $`\varepsilon`$ is not itself the elasticity of total demand. Income constraints and substitutes are omitted.

#### 7.5 Induced innovation

Hicks argued that relative factor prices affect the direction of invention. Acemoglu later endogenized the direction of technical change. The model adopts the idea in reduced form: GPU shortage and margins spur efficiency. No innovator's optimization problem is solved.

#### 7.6 Rebound effect

Jevons noted that more efficient use of coal could raise its consumption. Here, efficiency lowers cost and price, which expands usage. Whether GPU demand rises or falls depends on the demand response relative to the efficiency gain. This is what H5 tests.

#### 7.7 Price adjustment

Moving price with excess demand resembles Walrasian tâtonnement, but the market need not clear in any period. The model adds partial cost pass-through and a price floor at 1.3 times cost. The floor is a simple form of markup pricing.

### 8. Limitations

- Not a general equilibrium model. It has no utility maximization, profit maximization or financing constraints.
- Coefficients are not estimated.
- Input coefficients change only through the hyperscaler overflow shift, which limits the test of H7.
- Unmet demand does not carry over.
- The USD 2.5 GPU-hour cost is not derived from the unit capex figures.
- Network equipment means investment inside data centers. Telecom carrier equipment is excluded.
- Extra distributed capex does not feed directly into price.

---

## 参考文献 / References

- <strong>Leontief, W.</strong> (1936) <em>Quantitative Input and Output Relations in the Economic System of the United States</em>. Review of Economics and Statistics 18(3).<br><a href="https://doi.org/10.2307/1927837">https://doi.org/10.2307/1927837</a>
- <strong>Miller, R. E. and Blair, P. D.</strong> (2022) <em>Input-Output Analysis: Foundations and Extensions</em>, 3rd ed. Cambridge University Press.<br><a href="https://doi.org/10.1017/9781108676212">https://doi.org/10.1017/9781108676212</a>
- <strong>Jorgenson, D. W.</strong> (1963) <em>Capital Theory and Investment Behavior</em>. American Economic Review 53(2).
- <strong>Nerlove, M.</strong> (1958) <em>The Dynamics of Supply</em>. Johns Hopkins Press.
- <strong>Bass, F. M.</strong> (1969) <em>A New Product Growth for Model Consumer Durables</em>. Management Science 15(5).<br><a href="https://doi.org/10.1287/mnsc.15.5.215">https://doi.org/10.1287/mnsc.15.5.215</a>
- <strong>Hicks, J. R.</strong> (1932) <em>The Theory of Wages</em>. Macmillan.
- <strong>Acemoglu, D.</strong> (2002) <em>Directed Technical Change</em>. Review of Economic Studies 69(4).<br><a href="https://doi.org/10.1111/1467-937X.00226">https://doi.org/10.1111/1467-937X.00226</a>
- <strong>Jevons, W. S.</strong> (1865) <em>The Coal Question</em>. Macmillan.
- <strong>Saunders, H. D.</strong> (1992) <em>The Khazzoom-Brookes Postulate and Neoclassical Growth</em>. The Energy Journal 13(4).<br><a href="https://doi.org/10.5547/ISSN0195-6574-EJ-Vol13-No4-7">https://doi.org/10.5547/ISSN0195-6574-EJ-Vol13-No4-7</a>
- <strong>Finimize</strong> <em>AI Data Centers Are On Track For Trillion-Dollar Budgets</em> (BofA estimate).<br><a href="https://finimize.com/content/ai-data-centers-are-on-track-for-trillion-dollar-budgets">https://finimize.com/content/ai-data-centers-are-on-track-for-trillion-dollar-budgets</a>
