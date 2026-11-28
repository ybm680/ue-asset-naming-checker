import unreal

paths = unreal.EditorAssetLibrary.list_assets("/Game",recursive=True)

print("找到资产数量:",len(paths))
for p in paths:
     print(p)
