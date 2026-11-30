from math import*
import numpy as np
from Tkinter import *
root=Tk()
canvas=Canvas(root,height=300, width=200,bg='white')
def creationcoordonneeptsdecontrole(k,n,L):
    P=(k+1)*[0]
    for i in range (k+1): P[i]=(2)*[0]

    i=0
    for j in range (k+1):
        P[j][0] = L[i]
        P[j][1] = L[i+1]
        i=i+2
    return P


def listepointscourbe(k,P):
    t=0.0
    M=2*[0]
    z=0
    A=(101)*[0]
    for i in range (101): A[i]=(2)*[0]
    print ("*********************")
    while t<=1:#20 pts a cause de t
       #init xn(t)
        M[0]=P[0][0]*(1-t)**k+P[k][0]*(t)**k
        #init yn(t)
        M[1]=P[0][1]*(1-t)**k+P[k][1]*(t)**k
        I=2
        while I<=k:
            M[0]=M[0]+k*(1-t)**(k-I+1)*t**(I-1)*P[I][0]
            M[1]=M[1]+k*(1-t)**(k-I+1)*t**(I-1)*P[I][1]
            I=I+1
        A[z][0]=M[0]
        A[z][1]=M[1]
        z=z+1
        t=t+0.01
        t=round(t,5)
    return A

def trace_ligne_brisee(P):
    global root,canvas,x,y
    for i in range (1,len(P)):
        canvas.create_line(P[i-1][0]+50,P[i-1][1]+50,P[i][0]+50,P[i][1]+50)

#pp
x0=1
y0=2
x1=10
y1=11
x2=20
y2=95
x3=85
y3=31
x4=50
y4=50
x5=8
y5=10
L=[x0,y0,x1,y1,x2,y2,x3,y3,x4,y4]     #listedescoordoneesdes ptn de controles
print("la liste des poinst de controles: ")
print(L)
n=5      #nbrdeptsdecontrole
k=4       #deg
P=creationcoordonneeptsdecontrole(k,n,L)
A=listepointscourbe(k,P)
print("liste des points pour creations courbes ")
print("A= ",A)
canvas.pack()
trace_ligne_brisee(A)
root.mainloop()
