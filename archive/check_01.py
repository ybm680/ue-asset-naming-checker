def check_names(names):
    bad = []
    for n in names:
        if not n.startswith("T_"):
            bad.append(n)
    return bad

bad =check_names([ "T_Rock_01" , "rock_big" , "T_Tree_02" , "grass" , "新建材质1" ])

with open("E:\\TA_Portfolio\\report.csv","w",encoding="utf-8")as f:
    f.write("资产名,问题\n")
    for b in bad:
        f.write(b + ",缺少前缀T_\n")

print("报告已生成，违规",len(bad),"项")        
