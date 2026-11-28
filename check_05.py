import unreal
import csv 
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
    "MaterialFunction":"MF_","StaticMesh":"SM_","SkeletalMesh":"SKM_","Skeleton":"SKEL_",
    "PhysicsAsset":"PHYS_","Blueprint":"BP_","WidgetBlueprint":"WBP_","AnimBlueprint":"ABP_",
    "ControlRigBlueprint":"CR_","AnimSequence":"AS_","AnimMontage":"AM_",
    "BlendSpace":"BS_","AimOffsetBlendSpace":"AO_",
    "NiagaraSystem":"NS_","InputAction":"IA_","InputMappingContext":"IMC_"
}
wrong=[]
total=0#计数器
feifa=0#错误计数
for p in paths:
    total+=1
    asset=unreal.load_asset(p)#加载资产
    cls=asset.get_class().get_name()#获得类名
    asset_name=asset.get_name()#资产名
    if cls not in RULEs:
        continue
    prefix=RULEs[cls]#找到该类型应有的前缀
    if not asset_name.startswith(prefix):
        wrong.append((p, asset_name, cls, prefix))
        feifa+=1
print("总数",total,"违规数:",feifa)
print(wrong)
out_path=r"E:\TA_Portfolio\report.csv"#导出csv的路径
with open(out_path,"w",newline="",encoding="utf-8-sig")as f:#打开文件：newline防空行，utf-8-sig防Excel乱码
    writer =csv.writer(f)#csv写入器
    writer.writerow(["AssetPath","AssetName","AssetClass","ExpectedPrefix"])#写表头（只写一次）

    for row in wrong:
        writer.writerow(row)#循环写入