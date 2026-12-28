# Economics Models

[日本語](#日本語) | [English](#english)

本リポジトリは、世界歴史経済統計と共通の経済モデル基盤を核に、国家・地域・超国家経済圏・歴史的政治体を対象とする長期経済およびマクロ経済モデルを構築する。日本・米国・英国は現在の実装対象であり、今後は他の国・地域へ拡張する。各モデルは人口・労働・資本・生産性・国民経済計算を共通の分析基盤としつつ、史料、制度、領域、分析期間、推定・解法の実装段階に応じて個別に構築する。

## 日本語

### リポジトリ構成

世界歴史経済統計（historical）、共通モデル機能（common）、対象単位別モデル（models）を分離する。国家モデルは地域階層の下に配置し、200以上の国・地域へ拡張できる。フォルダ上の地域分類は管理用であり、歴史的な国境や統計対象領域を定義するものではない。

- [historical](historical/README.md)：歴史的政治体・地理的領域・経済地域と長期経済統計。
- [common](common/README.md)：人口・労働・生産・資本・交易・DSGE・推定の共通機能。
- [models](models/README.md)：国家・地域・超国家・歴史的経済体モデル。

既存の日本・米国・英国モデルは地域階層へ移設し、旧GitHub Pages入口は互換リダイレクトを置く。歴史データの独立データベースへの移管は、出典・参照・自動更新処理を保持して別段階で行う。


### プロジェクト一覧

| プロジェクト | 内容 | ドキュメント・実行画面 |
|---|---|---|
| [AI Inference Economy](ai-inference/README.md) | AI推論需要、GPU供給制約、効率改善、価格、投資、バリューチェーンのシナリオ分析。 | [v0](ai-inference/v0/README.md) · [v1 日本語](ai-inference/v1/ja/readme.md) · [v1 English](ai-inference/v1/readme.md) |
| [日本経済モデル](models/national/asia/east-asia/japan/README.md) | 1721年以降の歴史GDP再構成、近現代の成長会計、人口コーホート、四半期GDP、条件付きマクロ予測。 | [日本語](models/national/asia/east-asia/japan/README.md) · [English](models/national/asia/east-asia/japan/README.en.md) · [モデル](https://qurhtdvf.github.io/economics/models/national/asia/east-asia/japan/) · [統計ダッシュボード](https://qurhtdvf.github.io/economics/models/national/asia/east-asia/japan/data.html) |
| [米国経済モデル](models/national/north-america/united-states/README.md) | 1607年の植民地形成から現代まで。植民地期の人口・労働・部門別付加価値の復元と、近代マクロ系列・構造モデルを接続する。 | [日本語](models/national/north-america/united-states/README.md) · [English](models/national/north-america/united-states/README.en.md) · [モデル](https://qurhtdvf.github.io/economics/models/national/north-america/united-states/) · [統計ダッシュボード](https://qurhtdvf.github.io/economics/models/national/north-america/united-states/data.html) |
| [英国経済モデル](models/national/europe/northern-europe/united-kingdom/README.md) | 1086年以降の歴史復元と現代統計を接続し、人口・労働・資本・エネルギー・財政・金融・対外部門を含む年次動学モデルを構築する。 | [日本語](models/national/europe/northern-europe/united-kingdom/README.md) · [English](models/national/europe/northern-europe/united-kingdom/README.en.md) · [モデル](https://qurhtdvf.github.io/economics/models/national/europe/northern-europe/united-kingdom/) · [統計ダッシュボード](https://qurhtdvf.github.io/economics/models/national/europe/northern-europe/united-kingdom/data.html) |

### 3か国モデルの共通構造

3か国モデルは、次の共通ブロックを持つ。国ごとの差は、変数の定義、利用する統計、較正・推定方法、追加する制度・歴史モジュールに置く。

1. **人口・労働供給**：人口構成を年齢階級別に推計し、生産年齢人口、労働参加、就業、労働時間を通じて有効労働投入へ変換する。
2. **生産・生産性**：資本と労働を投入する生産関数で潜在的な生産能力を表し、TFPを技術・効率・組織等を含む生産性要因として扱う。
3. **資本蓄積・投資**：投資と固定資本減耗から資本ストックを更新する。投資率を固定的に外挿するのではなく、各国の実績投資・資本ストック・減耗率に基づき較正する。
4. **需要・所得勘定**：消費、投資、政府支出、純輸出をGDPと整合させる。国ごとのデータ定義に従い、名目・実質、季節調整、暦年・年度を区別する。
5. **政策・外部環境**：財政、金利、物価、貿易、エネルギー、人口移動等を、利用可能なデータと実装段階に応じて接続する。
6. **推定・予測・検証**：観測値、史料に基づく復元値、較正値、補間値、シナリオ値を区別し、予測器と構造モデルを混同せずにバックテストする。

#### 共通の基準方程式

以下は3か国を比較するための共通表記である。各国の実装で全方程式が同じ推定法・同じ解法により同時推定されているという意味ではない。

**生産関数**

\[
Y_t=A_t K_t^{\alpha}L_t^{1-\alpha}
\]

ここで、\(Y_t\) は実質GDP、\(A_t\) は全要素生産性（TFP）、\(K_t\) は実質資本ストック、\(L_t\) は有効労働投入、\(\alpha\) は資本分配率である。エネルギー投入を明示する英国モデル等では、例えば次の拡張形を用いる。

\[
Y_t=A_tK_t^{\alpha}L_t^{1-\alpha-\nu}(E_t\eta_t)^{\nu}
\]

\(E_t\) はエネルギー投入、\(\eta_t\) はエネルギー効率、\(\nu\) はエネルギー投入の弾力性である。

**資本蓄積**

\[
K_{t+1}=(1-\delta_t)K_t+I_t
\]

\(I_t\) は総固定資本形成に対応する実質投資、\(\delta_t\) は固定資本減耗率である。減耗率や投資調整は国別データから較正し、観測値がない期間は仮定・シナリオとして識別する。

**労働投入**

\[
L_t=N_t^{WA}\,p_t\,h_t
\]

\(N_t^{WA}\) は生産年齢人口、\(p_t\) は労働参加・就業を反映する率、\(h_t\) は就業者当たり労働時間またはその指数である。人口と労働投入を同一視せず、参加率・失業・労働時間の変化を分離する。

**成長会計**

\[
\Delta\ln Y_t=\Delta\ln A_t+\alpha\Delta\ln K_t+(1-\alpha)\Delta\ln L_t
\]

エネルギーを含む拡張では、エネルギー投入の寄与も加える。成長会計は成長の事後的な要因分解であり、それ自体が因果推定や将来予測を意味するものではない。

**財市場の整合性**

\[
Y_t=C_t+I_t+G_t+NX_t
\]

\(C_t\) は民間消費、\(G_t\) は政府最終消費等、\(NX_t=X_t-M_t\) は純輸出である。統計上の不突合や在庫変動等がある場合は、国民経済計算の定義に合わせて明示的に処理する。

**人口コーホートの基本式**

\[
N_{a+1,s,t+1}=N_{a,s,t}\,q_{a,s,t}+M_{a+1,s,t}
\]

\(a\) は年齢階級、\(s\) は性別、\(q\) は生存率、\(M\) は純移動である。出生は女性の年齢別出生率から別途計算し、最年少階級へ加える。年齢階級幅や更新頻度は各国の統計に合わせる。

### 国別モデルの特徴と数式

#### 日本：歴史GDP・成長会計・人口動態を接続するマクロモデル

日本モデルは、長期の歴史GDP再構成と現代の国民経済計算を、統計概念の違いを保持したまま接続する。1721年以降のGDP・人口ベンチマーク、1874年以降の歴史的成長会計、JIPの産業・要素投入統計、内閣府SNAの四半期実績を異なる統計パネルとして管理する。現代の条件付き予測では、最新の男女別・5歳階級別人口を初期値とするコーホート要因法を労働投入とGDPへ反映する。

- **長期GDPの再構成**：一人当たりGDPベンチマークと人口から総GDPを得る基本関係は \(GDP_t=y_t^{pc}P_t\)。ただし、ベンチマーク間の対数補間、研究論文の年次推計、WDI成長率による接続を別のデータ区分として保持する。補間値を実績値とは扱わない。
- **生産・成長会計**：

\[
Y_t=A_tK_t^{\alpha}L_t^{1-\alpha},\qquad
K_t=(1-\delta_t)K_{t-1}+I_t
\]

\[
\Delta\ln Y_t=\Delta\ln A_t+
\alpha\Delta\ln K_t+(1-\alpha)\Delta\ln L_t
\]

- **人口・労働**：男女別・5歳階級別の出生、生存、純移動を5年刻みで更新し、年次人口へ変換する。生産年齢人口に参加率・労働時間調整を適用して労働投入を算出する。
- **景気循環**：四半期GDPのトレンドと循環を分け、GDPギャップを潜在GDPからの乖離として扱う。概念的には \(gap_t=\ln Y_t-\ln Y_t^*\) とし、循環状態を自己回帰過程等で推定する。
- **統計接続**：1990年国際ドルの歴史系列、円建てSNA、JIPの異なる価格基準・ビンテージを無理に水準接続しない。重複期間の成長率比較をブリッジ診断に使う。

#### 米国：植民地期の歴史復元と近代マクロ構造を接続するモデル

米国モデルは1607年を歴史対象期間の起点とするが、1607年から年次GDPが観測されているという意味ではない。植民地期の人口・所得・労働・身分・職業・交易史料を地域別・植民地別に整理し、部門別付加価値の積み上げによるGDP再構成を進める。近代はFRED等のマクロ系列を使い、構造モデルと時系列予測器を分離して評価する。

- **植民地期の部門別GDP**：

\[
GDP_t^{colonial}=\sum_{r}\sum_{j}VA_{r,j,t}
\]

\[
VA_{r,j,t}=GO_{r,j,t}-IC_{r,j,t}
\]

\(r\) は地域または植民地、\(j\) は農業、製造・手工業、交易、その他サービス等の部門、\(GO\) は総産出、\(IC\) は中間投入である。現在の部門別勘定には較正仮定が含まれるため、史料から直接観測された付加価値と同一視しない。

- **人口・身分別労働力**：

\[
P^F_{r,t}=P_{r,t}(1-s_{r,t}),\qquad
P^S_{r,t}=P_{r,t}s_{r,t}
\]

\[
L_{r,t}=P^F_{r,t}a^F_{r,t}+P^S_{r,t}a^S_{r,t}
\]

\(s\) は奴隷化された人口の比率、\(a^F,a^S\) は自由人口・奴隷化された人口それぞれの年齢構成等を反映する労働参加率である。人種区分と法的身分区分を同一視せず、史料の空欄・対象範囲・信頼度を保持する。

- **近代のマクロ供給側**：基本生産関数と資本蓄積式を用いるが、現状の実装は実質GDPのトレンド・循環・条件付きシナリオを含むベースラインである。DSGE/HANK/OLG、内生的成長、金融摩擦は拡張可能な理論仕様であり、完全なHANK-DSGEソルバーを実装済みとはしない。
- **歴史接続**：植民地期の地域所得、人口、部門別付加価値、独立後の国民所得、近代GDPは、価格基準・地理範囲・GDP/GNI概念を検証して接続する。観測・史料推計・較正・シナリオを区別する。

#### 英国：資本蓄積を実績から較正する年次動学RBC/DSGE型モデル

英国モデルは、家計・企業・政府・金融政策・対外部門を接続した決定論的非線形RBC/DSGE型の遷移経路を中心とする。ONSの実質GDP、総固定資本形成、純資本ストック、固定資本減耗を同一年で照合し、基準年の投資率・資本産出比・減耗率を歴史実績から較正する。1086年以降の歴史復元は、イングランド、グレートブリテン、連合王国、現代英国の領域変化を明示して現代統計と接続する。

- **生産関数**：

\[
Y_t=A_tK_t^{\alpha}L_t^{1-\alpha-\nu}(E_t\eta_t)^{\nu}
\]

- **資本蓄積と内生投資**：

\[
K_{t+1}=(1-\delta_t)K_t+I_t
\]

\[
I_t=\delta_tK_t+
\lambda(\bar{k}Y_t-K_t)+\varepsilon^I_tY_t
\]

第1項は減耗補填、第2項は目標資本産出比 \(\bar{k}\) への調整、第3項は投資ショックである。基準年の投資率はONS実績GFCF/GDPを再現する。現行の \(\lambda\) は明示的な仮定であり、推計済みパラメータとは区別する。

- **財市場・政策**：

\[
Y_t=C_t+I_t+G_t+NX_t
\]

政府債務・税収・利払いとTaylor型金利ルールを接続する。家計労働供給は現段階では簡約的な賃金弾力性で表す。
- **実装上の範囲**：現在は決定論的遷移経路モデルであり、確率的合理的期待均衡の完全解法、家計Euler方程式の完全解法、Bayesian推定を実装済みとは称さない。産業別付加価値は固定ウェイト配分であり、内生的産業転換、OLG/HANKは拡張対象である。

### 3か国の比較

| 項目 | 日本 | 米国 | 英国 |
|---|---|---|---|
| 中核 | 歴史GDP・成長会計・人口動態・四半期景気 | 植民地期の史料復元・部門別GDP・近代マクロ | 年次RBC/DSGE型の決定論的遷移経路 |
| 歴史対象 | 1721年以降のベンチマークと近現代統計 | 1607年以降を対象、定量的植民地所得は主に1650年以降 | 1086年史料ベンチマーク、近現代統計 |
| 労働 | 男女・年齢階級別コーホートと参加率・労働時間 | 人口区分・法的身分・年齢・職業から再構成 | 人口・労働供給を生産関数へ接続 |
| 資本 | 投資・減耗による蓄積と成長会計 | 近代マクロの構造拡張。植民地期は部門別勘定が中心 | GFCF・純資本ストック・減耗率で歴史較正し、投資を内生化 |
| GDP | 歴史ベンチマーク、JIP、SNAを定義別に管理 | 植民地期は部門別付加価値を積み上げ | ONS実績と歴史復元を領域区分に注意して接続 |
| 予測 | 人口・労働・資本・TFPによる条件付き予測、四半期景気 | 近代マクロの条件付きシナリオと独立予測器 | 財政・金融・対外・エネルギーを含む遷移経路 |
| 実装上の注意 | 歴史系列と現代SNAの水準を無条件に接続しない | 植民地期の較正値・シナリオを実測と誤認しない | 決定論的モデルを完全な確率的DSGEと誤認しない |

### モデルの読み方

- **共通構造と実装済み範囲を区別する**：上記の共通式は比較のための基準体系である。国別に実装されている方程式、推定済みパラメータ、較正仮定、将来拡張を各国のREADME・設計書で確認する。
- **データの性格を区別する**：observed、published benchmark、reconstructed、estimated、calibrated、interpolated、scenario等の区分を保持し、補間・バックキャスト・仮定値を実績として表示しない。
- **統計定義を保持する**：実質・名目、価格基準、通貨、季節調整、頻度、暦年・年度、地域範囲、GDP/GNIの違いを明示する。
- **予測は条件付きである**：シナリオは人口、TFP、投資、政策、外部環境等の前提に依存し、確定的な将来予測ではない。
- **予測器と構造モデルを分離する**：FLAIR型Level/Shape分解等の時系列予測実験は、構造モデルの均衡条件や因果メカニズムを代替するものではなく、独立した比較対象として評価する。

### 各国の詳細

- [日本経済モデル・詳細](models/national/asia/east-asia/japan/README.md) · [長期モデル設計](models/national/asia/east-asia/japan/docs/long-run-model-ja.md)
- [米国経済モデル・詳細](models/national/north-america/united-states/README.md) · [モデル仕様](models/national/north-america/united-states/docs/model-ja.md)
- [英国経済モデル・詳細](models/national/europe/northern-europe/united-kingdom/README.md)

各モデルは独立して管理し、データ、推定、予測、可視化を分離する。出力は前提条件に依存する推計・シナリオであり、確定的な将来予測を意味しない。

## English

### Repository architecture

The repository separates world historical economic statistics (historical), shared model components (common), and models by analytical unit (models). National models are grouped under geographic regions to scale beyond 200 countries and territories. Folder placement is administrative; it does not define historical borders or statistical coverage.

- [historical](historical/README.md): historical polities, geographic territories, economic regions, and long-run statistics.
- [common](common/README.md): reusable population, labor, production, capital, trade, DSGE, and estimation components.
- [models](models/README.md): national, regional, supranational, and historical-entity models.

Existing Japan, US, and UK models are relocated under regional hierarchies. Legacy GitHub Pages entry points redirect to the new locations. Historical data will be migrated separately with provenance and refresh workflows preserved.


This repository develops a shared foundation for world historical economic statistics and macroeconomic models covering countries, subnational regions, supranational economic areas, and historical polities. Japan, the United States, and the United Kingdom are the current national implementations; the architecture is designed to expand to additional countries and regions. Models share analytical building blocks for population, labor, capital, productivity, and national accounting, while their data, territorial scope, institutions, estimation methods, and solution methods remain specific to each case. The repository also maintains a separate AI inference market model.

### Projects

| Project | Scope | Documentation and model |
|---|---|---|
| [AI Inference Economy](ai-inference/README.md) | Scenario analysis of AI inference demand, GPU supply constraints, efficiency, prices, investment, and the value chain. | [v0](ai-inference/v0/README.md) · [v1 English](ai-inference/v1/readme.md) · [v1 Japanese](ai-inference/v1/ja/readme.md) |
| [Japan Economic Model](models/national/asia/east-asia/japan/README.en.md) | Historical GDP reconstruction since 1721, modern growth accounting, cohort-based population dynamics, quarterly GDP, and conditional macroeconomic projections. | [English](models/national/asia/east-asia/japan/README.en.md) · [日本語](models/national/asia/east-asia/japan/README.md) · [Model](https://qurhtdvf.github.io/economics/models/national/asia/east-asia/japan/en/) |
| [United States Economic Model](models/national/north-america/united-states/README.en.md) | Historical reconstruction from colonial formation, sectoral value-added GDP estimates, and modern macroeconomic data and structural extensions. | [English](models/national/north-america/united-states/README.en.md) · [日本語](models/national/north-america/united-states/README.md) · [Model](https://qurhtdvf.github.io/economics/models/national/north-america/united-states/en/) |
| [United Kingdom Economic Model](models/national/europe/northern-europe/united-kingdom/README.en.md) | Historical reconstruction from 1086 onward, linked cautiously to modern statistics, with an annual dynamic model of population, labor, capital, energy, fiscal, monetary, and external sectors. | [English](models/national/europe/northern-europe/united-kingdom/README.en.md) · [日本語](models/national/europe/northern-europe/united-kingdom/README.md) · [Model](https://qurhtdvf.github.io/economics/models/national/europe/northern-europe/united-kingdom/en/) |

### Shared architecture and baseline equations

The three country models share six analytical blocks: (1) population and labor supply, (2) production and productivity, (3) capital accumulation and investment, (4) expenditure and income accounting, (5) policy and external environment, and (6) estimation, forecasting, and validation. The equations below provide a common notation for comparison; they do not imply that every equation is jointly estimated or solved in the same way in every country implementation.

**Production**

\[
Y_t=A_tK_t^{\alpha}L_t^{1-\alpha}
\]

An energy-augmented specification, used where relevant, is:

\[
Y_t=A_tK_t^{\alpha}L_t^{1-\alpha-\nu}(E_t\eta_t)^{\nu}
\]

**Capital accumulation**

\[
K_{t+1}=(1-\delta_t)K_t+I_t
\]

**Effective labor**

\[
L_t=N_t^{WA}p_th_t
\]

**Growth accounting**

\[
\Delta\ln Y_t=\Delta\ln A_t+\alpha\Delta\ln K_t+(1-\alpha)\Delta\ln L_t
\]

**Expenditure identity**

\[
Y_t=C_t+I_t+G_t+NX_t
\]

**Cohort population transition**

\[
N_{a+1,s,t+1}=N_{a,s,t}q_{a,s,t}+M_{a+1,s,t}
\]

Births are calculated separately from age-specific fertility rates and added to the youngest cohort. Definitions, age bands, frequencies, and data sources are country-specific.

### Country-specific model characteristics

**Japan — historical GDP, growth accounting, and demographic macro model**

Japan's model reconstructs long-run GDP from historical benchmarks and connects them cautiously to modern national accounts. It maintains separate panels for historical GDP and population benchmarks, historical growth accounting, RIETI JIP factor-input statistics, and quarterly Cabinet Office SNA observations. Its conditional projections use a cohort-component population model based on sex-specific five-year age groups.

\[
GDP_t=y_t^{pc}P_t
\]

The supply-side and capital equations are:

\[
Y_t=A_tK_t^{\alpha}L_t^{1-\alpha},\qquad
K_t=(1-\delta_t)K_{t-1}+I_t
\]

\[
\Delta\ln Y_t=\Delta\ln A_t+\alpha\Delta\ln K_t+(1-\alpha)\Delta\ln L_t
\]

Quarterly cyclical conditions are represented by the output gap:

\[
gap_t=\ln Y_t-\ln Y_t^*
\]

Historical interpolation, paper-based annual estimates, World Bank growth-linked values, and official SNA observations are explicitly distinguished. Historical international-dollar series and modern yen-denominated chained-volume measures are not mechanically joined in levels.

**United States — colonial reconstruction and modern macroeconomic structure**

The US model treats 1607 as the beginning of the historical scope, not as the first year of observed annual GDP. Colonial GDP reconstruction is organized around regional and colonial sectoral value added:

\[
GDP_t^{colonial}=\sum_r\sum_j VA_{r,j,t},\qquad
VA_{r,j,t}=GO_{r,j,t}-IC_{r,j,t}
\]

Population and labor reconstruction distinguishes free and enslaved populations:

\[
P^F_{r,t}=P_{r,t}(1-s_{r,t}),\qquad
P^S_{r,t}=P_{r,t}s_{r,t}
\]

\[
L_{r,t}=P^F_{r,t}a^F_{r,t}+P^S_{r,t}a^S_{r,t}
\]

Race categories are not treated as equivalent to legal status. Archival observations, reconstructed values, calibration assumptions, and sensitivity scenarios remain separate. For the modern period, public macroeconomic series support a transparent trend-cycle and conditional-scenario baseline. DSGE/HANK/OLG, endogenous growth, and financial frictions are theoretical extensions; a complete HANK-DSGE solver is not claimed as implemented.

**United Kingdom — annual deterministic RBC/DSGE-type transition-path model**

The UK model connects households, firms, government, monetary policy, and the external sector in a deterministic nonlinear annual transition-path framework. Historical calibration uses ONS real GDP, gross fixed capital formation, net capital stock, and consumption of fixed capital.

\[
Y_t=A_tK_t^{\alpha}L_t^{1-\alpha-\nu}(E_t\eta_t)^{\nu}
\]

\[
K_{t+1}=(1-\delta_t)K_t+I_t
\]

\[
I_t=\delta_tK_t+\lambda(\bar{k}Y_t-K_t)+\varepsilon^I_tY_t
\]

The investment equation separates replacement investment, adjustment toward a target capital-output ratio, and an investment shock. The baseline investment rate reproduces observed GFCF/GDP in the calibration year. The adjustment parameter \(\lambda\) is currently an explicit assumption, not an estimated parameter. The model is not presented as a fully solved stochastic rational-expectations DSGE with complete household Euler equations or Bayesian estimation. Historical geography is treated explicitly: England, Great Britain, the United Kingdom of Great Britain and Ireland, and the post-1922 UK are not assumed to have identical territorial coverage.

### Comparison and interpretation

| Dimension | Japan | United States | United Kingdom |
|---|---|---|---|
| Core | Historical GDP, growth accounting, demographics, quarterly cycle | Colonial archival reconstruction, sectoral GDP, modern macro | Deterministic annual RBC/DSGE-type transition path |
| Historical scope | Benchmarks since 1721 and modern statistics | Historical scope from 1607; quantitative colonial income mainly from 1650 onward | Historical benchmark from 1086 and modern statistics |
| Labor | Cohorts by sex and age, participation, hours | Population categories, legal status, age, occupation | Population and labor supply linked to production |
| Capital | Investment and depreciation with growth accounting | Modern structural extensions; colonial sectoral accounts | Historical calibration from GFCF, net capital stock, and depreciation |
| GDP | Historical benchmarks, JIP, and SNA kept definition-aware | Colonial sectoral value added | ONS data and historical reconstruction with territorial breaks |
| Forecasting | Conditional demographic and macro projections; quarterly cycle | Conditional modern macro scenarios and separate forecast experiments | Transition paths with fiscal, monetary, external, and energy channels |

The shared equations define a common analytical language, not identical implementation status. Users should distinguish observed data, published benchmarks, reconstructed estimates, calibrated parameters, interpolations, and scenarios; preserve price bases, currencies, frequency, seasonal adjustment, calendar/fiscal-year definitions, territorial coverage, and GDP/GNI concepts; and interpret forecasts as conditional on their assumptions. FLAIR-inspired Level/Shape forecasting experiments are evaluated as separate time-series predictors, not as substitutes for structural equilibrium conditions or causal mechanisms.

### Further documentation

- [Japan model](models/national/asia/east-asia/japan/README.en.md) · [Long-run model specification](models/national/asia/east-asia/japan/docs/long-run-model-en.md)
- [United States model](models/national/north-america/united-states/README.en.md) · [Model specification](models/national/north-america/united-states/docs/model-en.md)
- [United Kingdom model](models/national/europe/northern-europe/united-kingdom/README.en.md)

Each project is maintained independently, with data, estimation, forecasting, and presentation separated. Results are conditional estimates and scenarios, not guaranteed forecasts.
