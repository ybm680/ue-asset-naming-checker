import unreal
import csv

paths = unreal.EditorAssetLibrary.list_assets("/Game", recursive=True)

#规则表：按 UE 官方命名规范，只覆盖本项目实际出现的 19 种可命名资产类型
#关卡内 Actor 实例、World、ActorFolder 等不在表内，天然被跳过（白名单机制）
RULEs={
    "Texture2D": "T_","Material":"M_","MaterialInstanceConstant":"MI_",
    "MaterialFunction":"MF_","StaticMesh":"SM_","SkeletalMesh":"SKM_","Skeleton":"SKEL_",
    "PhysicsAsset":"PHYS_","Blueprint":"BP_","WidgetBlueprint":"WBP_","AnimBlueprint":"ABP_",
    "ControlRigBlueprint":"CR_","AnimSequence":"AS_","AnimMontage":"AM_",
    "BlendSpace": "BS_","AimOffsetBlendSpace":"AO_",
    "NiagaraSystem":"NS_","InputAction":"IA_","InputMappingContext":"IMC_"
}

#用列表而不是集合：每条要存 4 个值，且导出时保持扫描顺序
#每条记录 = (完整虚拟路径, 资产名, 资产类型, 应有前缀)
wrong=[]
total=0
feifa=0

for p in paths:
    total+=1
    asset=unreal.load_asset(p)
    cls=asset.get_class().get_name()
    asset_name=asset.get_name()

    #类型不在规则表内：关卡实例/World 等，不参与命名检查
    if cls not in RULEs:
        continue

    prefix=RULEs[cls]

    #资产名不以应有前缀开头 = 违规
    if not asset_name.startswith(prefix):
        wrong.append((p, asset_name, cls, prefix))
        feifa+=1

print("总数", total, "违规数:", feifa)

#导出 CSV：Excel 可直接打开
#utf-8-sig 保证 Excel 中文不乱码；newline="" 防止 Windows 下每行多出空行
out_path = r"E:\TA_Portfolio\report.csv"
with open(out_path, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["AssetPath", "AssetName", "AssetClass", "ExpectedPrefix"])
    for row in wrong:
        writer.writerow(row)

print("已导出:", out_path, "共", len(wrong), "条")
