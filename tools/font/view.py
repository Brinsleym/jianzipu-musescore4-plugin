import pickle,sys
from shapes import *
R={r[0]:r for r in pickle.load(open('drawings.pickle','rb'))}
def sk(n): return join([[tuple(q) for q in c] for c in R[n][1]])
