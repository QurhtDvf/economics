# Economics Models

[日本語](#日本語) | [English](#english)

本リポジトリでは、経済に関する独立したシミュレーション・計量モデルを管理する。AI推論市場モデルと日本経済モデルは、目的・分析単位・モデル体系が異なるため、別のディレクトリに分離している。

## 日本語

| プロジェクト | 内容 | ドキュメント |
|---|---|---|
| [AI Inference Economy](ai-inference/README.md) | AI推論需要、GPU供給制約、効率改善、価格、投資、バリューチェーンのシナリオ分析。旧v0・v1を保持する。 | [v0](ai-inference/v0/README.md) · [v1 日本語](ai-inference/v1/ja/readme.md) · [v1 English](ai-inference/v1/readme.md) |
| [United States Economic Model](us/README.md) | 1607年の植民地形成から現代までの歴史統計・動学マクロモデル。植民地期の所得復元、近代統計、DSGE/HANK/OLG拡張、時系列予測を区分して扱う。 | [日本語](us/README.md) · [English](us/README.en.md) · [Model](https://qurhtdvf.github.io/economics/us/) |
| [United Kingdom Economic Model](uk/README.md) | イングランドの中世・近世史料から近現代の英国公式統計までを領域区分に注意して接続し、DSGEとFLAIR系予測比較を行う長期モデル。 | [日本語](uk/README.md) · [English](uk/README.en.md) · [Model](https://qurhtdvf.github.io/economics/uk/) |\n| [Japan Economic Model](japan/README.md) | 日本の実質GDPと人口動態を基礎とする、データ更新型のマクロ計量モデル。 | [日本語](japan/README.md) · [English](japan/README.en.md) |

各モデルは独立して管理し、データ、推定、予測、可視化を分離する。出力は前提条件に依存する推計・シナリオであり、確定的な将来予測を意味しない。

## English

This repository hosts independent economic simulation and econometric projects. The AI inference market model and the Japan macroeconomic model are maintained separately because they have different purposes, analytical units, and model structures.

| Project | Scope | Documentation |
|---|---|---|
| [AI Inference Economy](ai-inference/README.md) | Scenario analysis of AI inference demand, GPU supply constraints, efficiency, prices, investment, and the value chain. Legacy v0 and v1 are preserved. | [v0](ai-inference/v0/README.md) · [v1 English](ai-inference/v1/readme.md) · [v1 Japanese](ai-inference/v1/ja/readme.md) |
| [United States Economic Model](us/README.en.md) | Historical and dynamic macroeconomic model from colonial formation in 1607 to the present, separating colonial reconstructions, modern statistics, structural theory, and time-series forecasting. | [English](us/README.en.md) · [日本語](us/README.md) · [Model](https://qurhtdvf.github.io/economics/us/en/) |
| [United Kingdom Economic Model](uk/README.en.md) | Long-run UK model connecting historical reconstructions and modern statistics with a deterministic DSGE core and FLAIR-inspired forecasting experiments. | [English](uk/README.en.md) · [日本語](uk/README.md) · [Model](https://qurhtdvf.github.io/economics/uk/en/) |\n| [Japan Economic Model](japan/README.en.md) | A macroeconometric prototype based on Japan's real GDP and population dynamics. | [English](japan/README.en.md) · [日本語](japan/README.md) |

Each project is maintained independently, with data, estimation, forecasting, and presentation kept separate. Outputs are conditional estimates and scenarios, not guaranteed forecasts.
