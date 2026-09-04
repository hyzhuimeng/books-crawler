a=[1,2,3,4,5]
print(a)
a.append(6)
print(a)
a.insert(6,7)
print(a)
b=a[2]
print(b)
a.pop(3)
print(a)
a[3]=5
print(a)
count=0
for i in a:
    print(count)

m=(3,7,4)
k=m[2]
print(k)
cou=0
for q in m:
    print(q)

n={2,8,4,6,3,1}
n.add(9)
print(n)
n.discard(4)
print(n)
sin=0
for e in n:
    print(e)


o={"name":"mike","age":16}
o["name"]="joe"
print(o)
o["love"]="true"
print(o)
u=o["age"]
print(u)
o.pop("name")
print(o)
for k,v in o.items():
    print(f"键:{k},值:{v}")