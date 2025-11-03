# PolkaDot Collage - ComfyUI Custom Nodes

ComfyUI用の水玉コラージュ作成ノード群です。

## 機能

### ノード一覧

1. **ShapeMaskGenerator** - シェイプマスク生成
   - 10種類のシェイプから選択可能
   - 回転、スケール、位置、ぼかし調整

2. **MultiShapeMaskGenerator** - 複数シェイプ配置
   - 複数の水玉を自動配置
   - 重なり許容量の設定（0.0-1.0）
   - 回転範囲の指定（-180°〜180°）
   - 3つの配置パターン（random, grid, scattered）
   - サイズのランダム化

3. **PolkaDotCollageLayer** - コラージュ層生成
   - RGB画像とマスクからコラージュ層を作成
   - 不透明度の調整

4. **MaskIntersection** - マスク交差
   - 2つのマスクの交差領域を計算

### 利用可能なシェイプ

- **circle** - 円形
- **heart** - ハート
- **star** - 星（5角星）
- **diamond** - ダイヤモンド
- **square** - 正方形
- **hexagon** - 六角形
- **triangle** - 三角形
- **cross** - 十字/プラス
- **moon** - 三日月
- **flower** - 花（5枚花弁）

## インストール

```bash
cd ComfyUI/custom_nodes
git clone [repository-url] tj_PolkaDot
```

## 使用例

1. 画像を読み込む
2. MultiShapeMaskGeneratorで水玉パターンを作成
3. 隠蔽部位のマスクを作成
4. MaskIntersectionで交差部分を取得
5. PolkaDotCollageLayerでコラージュ層を生成

## ライセンス

MIT License
