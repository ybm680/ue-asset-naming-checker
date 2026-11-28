"""
UE5 资产命名规范检查器 v1.0

作用：扫描项目 /Game 下所有资产，按「类型 -> 应有前缀」规则表逐个体检命名，
     把不合规的资产导出成 CSV，方便批量整改。

运行：UE5 编辑器 -> 开发者工具 -> 输出日志 -> 输入 py "路径/asset_checker.py"
"""

import csv
import unreal

# ============================================================
# 配置区（换项目/换机器只改这里）
# ============================================================
SCAN_ROOT = "/Game"                            # 扫描根目录（UE 虚拟路径，/Game = 项目 Content）
OUT_PATH = r"E:\TA_Portfolio\report.csv"       # 报告输出路径（加 r 防止 \T \r 被当转义符）

# 规则表：资产类型名 -> 该类型应有的命名前缀
# 只收录能独立存成 .uasset 的可命名资产类型
# 关卡内 Actor 实例、World、ActorFolder 等不进表，靠下面的 continue 白名单自动跳过
RULEs = {
    "Texture2D": "T_",
    "Material": "M_",
    "MaterialInstanceConstant": "MI_",
    "MaterialFunction": "MF_",
    "StaticMesh": "SM_",
    "SkeletalMesh": "SKM_",
    "Skeleton": "SKEL_",
    "PhysicsAsset": "PHYS_",
    "Blueprint": "BP_",
    "WidgetBlueprint": "WBP_",
    "AnimBlueprint": "ABP_",
    "ControlRigBlueprint": "CR_",
    "AnimSequence": "AS_",
    "AnimMontage": "AM_",
    "BlendSpace": "BS_",
    "AimOffsetBlendSpace": "AO_",
    "NiagaraSystem": "NS_",
    "InputAction": "IA_",
    "InputMappingContext": "IMC_",
}

# ============================================================
# 输入：拿到所有资产的虚拟路径（每条形如 /Game/xxx/yyy.yyy）
# ============================================================
paths = unreal.EditorAssetLibrary.list_assets(SCAN_ROOT, recursive=True)

# ============================================================
# 处理：逐个资产检查，收集违规
# ============================================================
# 用列表不用集合：每条要存 4 个字段的整体，且导出时保持扫描顺序
# 每条记录 = (完整虚拟路径, 资产名, 资产类型, 应有前缀)
wrong = []
total = 0
feifa = 0

for p in paths:
    total += 1

    # 从路径取回资产对象，再分别拿「类型名」和「资产名」
    asset = unreal.load_asset(p)
    cls = asset.get_class().get_name()   # 类型名，如 "Texture2D"（同类资产共用一个名字）
    asset_name = asset.get_name()        # 资产名，如 "T_Manny_01_D"（每个资产独有，才是检查对象）

    # 类型不在规则表：关卡实例 / World 等，不参与命名检查，直接跳过本轮
    if cls not in RULEs:
        continue

    prefix = RULEs[cls]

    # 资产名不以应有前缀开头 = 违规
    if not asset_name.startswith(prefix):
        wrong.append((p, asset_name, cls, prefix))
        feifa += 1

print("总数", total, "违规数:", feifa)

# ============================================================
# 输出：写 CSV（Excel 可直接打开）
# ============================================================
# newline="" 防 Windows 每行多出空行；utf-8-sig 带 BOM 防 Excel 中文乱码
with open(OUT_PATH, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["AssetPath", "AssetName", "AssetClass", "ExpectedPrefix"])  # 表头，只写一次
    for row in wrong:                                                            # 每条元组自动拆成 4 列
        writer.writerow(row)

print("已导出:", OUT_PATH, "共", len(wrong), "条")
