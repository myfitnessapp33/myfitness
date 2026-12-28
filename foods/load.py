import openpyxl,glob,json
wb=openpyxl.load_workbook(glob.glob('/mnt/user-data/uploads/*Dataset.xlsx')[0],read_only=True,data_only=True)
P={'359':'kcal','317':'p','318':'c','141':'f','168':'fib','19':'alc','356':'k0','218':'p0','172':'c0'}
v={}
for r in wb['Data_Normalised'].iter_rows(min_row=2,values_only=True):
    k=P.get(str(r[3]))
    if k and r[7] not in(None,'NULL'):v.setdefault(int(r[0]),{})[k]=float(r[7])
F=[]
for r in wb['Food'].iter_rows(min_row=2,values_only=True):
    if r[2] is None:continue
    i=int(r[2]);F.append(dict(id=i,da=r[0],en=r[1],g=r[11],ge=r[12],**v.get(i,{})))
json.dump(F,open('all.json','w'),ensure_ascii=False)
