"""Original mathematical models shared by rendered validation scenes."""
import numpy as np
from manim import VMobject

def shear_vertices(k):
    return np.array([[0,0,0],[1,0,0],[1+k,1,0],[k,1,0]],dtype=float)

def wave_values(x,a):
    f=np.sin(x)
    g=a*np.sin(2*x)
    return f,g,f+g

def curve(axes,xs,ys,color,width=3):
    xs=np.asarray(xs,dtype=float);ys=np.asarray(ys,dtype=float)
    if (xs.ndim!=1 or ys.ndim!=1 or len(xs)!=len(ys) or len(xs)<2
            or not np.all(np.isfinite(xs)) or not np.all(np.isfinite(ys))):
        raise ValueError('Curves require equal-length finite 1D samples, with at least two points')
    return VMobject().set_points_as_corners([axes.c2p(float(x),float(y)) for x,y in zip(xs,ys,strict=True)]).set_stroke(color,width)

def conditional_counts():
    # Constructed example, not sampled observational data.
    h=set(range(20)); e=set(range(8))|set(range(10,18))|set(range(20,28))|set(range(30,38))
    return h,e
