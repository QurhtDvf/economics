# Economics Models

[日本語](#日本語) | [English](#english)

本リポジトリでは、経済に関する独立したシミュレーション・計量モデルを管理する。AI推論市場モデルと日本経済モデルは、目的・分析単位・モデル体系が異なるため、別のディレクトリに分離している。

## 日本語

| プロジェクト | 内容 | ドキュメント |
|---|---|---|
| [AI Inference Economy](ai-inference/README.md) | AI推論需要、GPU供給制約、効率改善、価格、投資、バリューチェーンのシナリオ分析。旧v0・v1を保持する。 | [v0](ai-inference/v0/README.md) · [v1 日本語](ai-inference/v1/ja/readme.md) · [v1 English](ai-inference/v1/readme.md) |
| [Japan Economic Model](japan/README.md) | 日本の実質GDPと人口動態を基礎とする、データ更新型のマクロ計量モデル。 | [日本語](japan/README.md) · [English](japan/README.en.md) |

各モデルは独立して管理し、データ、推定、予測、可視化を分離する。出力は前提条件に依存する推計・シナリオであり、確定的な将来予測を意味しない。

## English

This repository hosts independent economic simulation and econometric projects. The AI inference market model and the Japan macroeconomic model are maintained separately because they have different purposes, analytical units, and model structures.

| Project | Scope | Documentation |
|---|---|---|
| [AI Inference Economy](ai-inference/README.md) | Scenario analysis of AI inference demand, GPU supply constraints, efficiency, prices, investment, and the value chain. Legacy v0 and v1 are preserved. | [v0](ai-inference/v0/README.md) · [v1 English](ai-inference/v1/readme.md) · [v1 Japanese](ai-inference/v1/ja/readme.md) |
| [Japan Economic Model](japan/README.en.md) | A data-updating macroeconometric model centered on Japan's real GDP and population dynamics. | [English](japan/README.en.md) · [日本語](japan/README.md) |

Each project is maintained independently, with data, estimation, forecasting, and presentation kept separate. Outputs are conditional estimates and scenarios, not guaranteed forecasts.
