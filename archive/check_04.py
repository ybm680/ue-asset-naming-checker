import unreal
paths = unreal.EditorAssetLibrary.list_assets("/Game", recursive=True)
#这里得到了路径，接下来，需要去寻找有关规则表
#根据ai的提示，在定义规则表的时候，最好先打印一遍不重复的资产名
"""
types=set()
for p in paths:
    asset=unreal.load_asset(p)
    asset_name=asset.get_class().get_name()
    types.add(asset_name)
print(sorted(types))
"""
#根据命令我们得到了有关rules具体应该怎么写,但是获取的资产名似乎有的并不是我们所想要的实例资产
#因此，我们还需要根据命令在筛查一遍
#print(sorted(types),isinstance(types, unreal.Actor)) type只留存字符串，而isinstance保留实例
"""
a=set()
for m in paths:
    asset=unreal.load_asset(m)
    asset_name=asset.get_class().get_name()
    if isinstance(asset,unreal.Actor):
        a.add(asset_name)
print(a)   这里我没分清，我要查的是资产对应名字，所以使用判断语句，核查满足条件的即可
"""
RULEs={
    "Texture2D": "T_","Material":"M_","MaterialInstanceConstant":"MI_",
    "MaterialFunction":"MF_","StaticMesh":"SM_","SkeletalMesh":"SK_","Skeleton":"SKEL_",
    "PhysicsAsset":"PHYS_","Blueprint":"BP_","WidgetBlueprint":"WBP_","AnimBlueprint":"ABP_",
    "ControlRigBlueprint":"CR_","AnimSequence":"AS_","AnimMontage":"AM_",
    "BlendSpace":"BS_","AimOffsetBlendSpace":"AO_",
    "NiagaraSystem":"NS_","InputAction":"IA_","InputMappingContext":"IMC_"
}
wrong=set()
total=0
feifa=0
for p in paths:
    total+=1
    asset=unreal.load_asset(p)
    cls=asset.get_class().get_name()
    asset_name=asset.get_name()
    if cls not in RULEs:
        continue
    prefix=RULEs[cls]
    if not asset_name.startswith(prefix):
        wrong.add(p)
        feifa+=1
print("总数",total,"违规数:",feifa)
print(wrong)