# 家 / 家具

部屋ジオラマ用の質感（マテリアル）スクリプト。MIT License。

## materials.py

画像テクスチャを使わない手続きマテリアル集。

- `wood_material(name, base, dark, scale, rough)` — 木目（波テクスチャ＋歪み＋バンプ）。樹種プリセット `OAK`（床板用に4色相を循環）/ `WALNUT` / `PINE` / `HINOKI`
- `simple_material(name, color, rough, metal, alpha, emit, emit_strength)` — 布・壁・ガラス・金属・陶器などの単色質感
- `room_palette()` — 部屋一式のパレット（壁、オーク床、ウォールナット、ソファ、クッション、ラグ、ガラス、観葉植物、ランプシェード、椅子2色、本）を辞書で返す

```python
import sys
sys.path.append('/path/to/BlenderScript/家/家具')
from materials import room_palette

pal = room_palette()
floor_plank_material = pal['oak'][0]   # 板ごとに oak[0..3] を循環
table_material = pal['walnut']
```
