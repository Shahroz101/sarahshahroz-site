import sys,importlib
sys.path.insert(0,'.');sys.dont_write_bytecode=True
for p in sys.argv[1:]:
    C=importlib.import_module(p+'_content')
    bad=[(i[0],len(' '.join(i[2]).split())) for _,g in C.GROUPS for i in g if len(' '.join(i[2]).split())<45]
    print(p,'thin:',bad)
