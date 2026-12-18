p = "ui/tabs/encryption_lab_tab.py"
t = open(p).read()
t = t.replace("img=((x*256+y*256)%65536).astype(np.uint16)", "img=((x.astype(int)*256+y.astype(int)*256)%65536).astype(np.uint16)")
open(p,"w").write(t)
print("Fixed!")