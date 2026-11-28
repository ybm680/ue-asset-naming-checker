# UE5 资产命名规范检查器

扫描 UE5 项目 `/Game` 下所有资产，按「资产类型 → 应有前缀」规则表逐个体检命名，把不合规资产导出成 CSV 清单，方便批量整改。

---

## 它解决什么问题

美术资产一多，命名就乱：贴图有的叫 `rock_big`、有的叫 `T_Rock_01`；动画资源用 `MM_` 开头却应该用 `AS_`。
靠人眼挨个翻不现实，靠规范文档又没人执行。这个工具让你一键扫出全项目的命名违规清单。

## 运行方式

> 前提：UE5 编辑器已启用 **EditorScriptingUtilities** 插件（`EditorAssetLibrary` 来自该插件）。

1. 打开 UE5 项目（本工具测试用 `TA_ThirdPerson`）
2. 菜单：窗口 → 开发者工具 → 输出日志
3. 日志输入框最右侧下拉切到 **Python**
4. 执行：
   ```
   py "E:/TA_Portfolio/工具代码/check_05.py"
   ```
5. 控制台会打印 `总数 239 违规数: 103`，违规清单写入 `E:\TA_Portfolio\report.csv`

## 规则表怎么配

规则写在脚本里的 `RULEs` 字典：

```python
RULEs = {
    "Texture2D": "T_",          # 贴图
    "Material": "M_",           # 材质
    "MaterialInstanceConstant": "MI_",
    "StaticMesh": "SM_",        # 静态网格
    "SkeletalMesh": "SKM_",     # 骨骼网格
    "Skeleton": "SKEL_",        # 骨架
    "AnimSequence": "AS_",      # 动画序列
    "Blueprint": "BP_",
    "WidgetBlueprint": "WBP_",
    # ...共 19 种
}
```

**白名单机制**：类型不在表里的资产（关卡内 Actor 实例、灯光、天空、World、ActorFolder 等）会被 `continue` 自动跳过，不参与检查。原因是这些对象要么不是独立 `.uasset`，要么命名不由美术控制。

> ⚠️ 命名规范没有唯一标准：Epic 官方、不同工作室、不同项目的前缀约定不同（例如 Skeleton 官方写 `SK_`，本项目用 `SKEL_`）。所以工具必须支持规则可配置——`RULEs` 字典就是配置入口，换团队改这一个字典即可。

## 示例输出

测试项目（UE5.7 Third Person 模板，239 个资产）扫出 **103 条违规**，`report.csv` 共 104 行（1 表头 + 103 数据），4 列：

| AssetPath | AssetName | AssetClass | ExpectedPrefix |
|---|---|---|---|
| `/Game/Characters/.../MM_Death_Back_01.MM_Death_Back_01` | `MM_Death_Back_01` | `AnimSequence` | `AS_` |
| `/Game/Input/Touch/UI_Thumbstick.UI_Thumbstick` | `UI_Thumbstick` | `WidgetBlueprint` | `WBP_` |
| `/Game/Characters/.../SK_Mannequin.SK_Mannequin` | `SK_Mannequin` | `Skeleton` | `SKEL_` |

Excel 用 `utf-8-sig` 编码打开中文不乱码；`newline=""` 保证 Windows 下不出现空行。

## 核心实现逻辑（输入 → 处理 → 输出）

```
输入  list_assets("/Game")            → 拿到全部资产虚拟路径列表
处理  load_asset(p)                   → 取出资产对象
      get_class().get_name()          → 类型名 "Texture2D"（判断用）
      get_name()                      → 资产名 "T_Rock"（检查对象）
      cls 不在 RULEs → continue       → 白名单跳过
      cls 在 RULEs → 取 prefix         → 资产名不以 prefix 开头 = 违规
      违规存入 wrong = [(路径, 资产名, 类型, 应有前缀), ...]
输出  csv.writer 逐行写 report.csv
```

**关键认知**：`get_class().get_name()` 是「它是什么类」，`get_name()` 是「它叫什么名」——检查对象永远是后者，搞反了一个违规都查不出来。

## 开发过程（迭代留痕）

> check_01 / check_03 / check_04 / check_06 / asset_checker 均在 `archive/` 目录，保留完整推导痕迹；主程序为根目录的 `check_05.py`。

| 文件 | 内容 |
|---|---|
| `check_01.py` | 纯 Python 雏形：硬编码 5 个名字查 `T_` 前缀，`f.write` 手拼 CSV（未用 csv 模块） |
| `check_03.py` | 接入 UE：`list_assets` 打印资产数量与路径 |
| `check_04.py` | 打通链路：取真实类型名 → `set` 去重得到 32 类型清单 → 建 19 键 RULES 表 → 第一次输出真实结果（239 / 105） |
| `check_05.py` | **当前主程序**：修 `SKM_` 前缀、存四元组、导出正式 CSV（239 / 103） |

> `check_02.py` 未留存（01→03 之间的过渡版）。

## 已知限制 / 后续

- **性能**：当前用 `load_asset` 全量加载 239 个资产本体，触发 85 次动画压缩构建，浪费严重。优化方向是换成 `AssetRegistry.find_asset_data(p).asset_class_path.asset_name`，只读元数据不加载资产，预计快几十倍——同口径实测对比就是后续 M3 性能报告的第一组数据。
- **批量改名（v1.1）**：违规记录已存完整四元组（路径 + 资产名 + 应有前缀），具备批量重命名的全部输入，下一步可加「一键把违规资产重命名为正确前缀」功能。
- **可配置规则**：`RULEs` 目前写在脚本内，后续可抽到外部 JSON 配置，让不写代码的美术也能改规则。
