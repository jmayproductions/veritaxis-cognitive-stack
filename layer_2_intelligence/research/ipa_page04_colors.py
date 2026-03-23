from __future__ import annotations
import math, random, colorsys
from typing import List, Tuple, Dict

SEED=42
_rng=random.Random(SEED)
Color=Tuple[int,int,int]

def _clamp8(x:int)->int: 
    return 0 if x<0 else 255 if x>255 else x

def _clip(c:Color)->Color: 
    r,g,b=c
    return (_clamp8(r),_clamp8(g),_clamp8(b))

def _luma(c:Color)->float:
    r,g,b=c
    return 0.299*r+0.587*g+0.114*b

def choose_mid_third_swatches(candidates:List[Color], k:int=5)->List[Color]:
    """Select k colours from the middle third of luma range.
    Implements 'pick from the middle third' heuristic for safe palettes."""
    if not candidates or k<1: 
        raise ValueError("need candidates and k>=1")
    
    cs=[_clip(c) for c in candidates]
    cs.sort(key=_luma)
    n=len(cs)
    lo=n//3
    hi=(2*n)//3 or (n-1)
    mid=cs[lo:hi] or cs
    
    step=max(1,len(mid)//k)
    out=[mid[min(i*step,len(mid)-1)] for i in range(k)]
    
    # dedupe while preserving order
    seen=set()
    uniq=[]
    for c in out:
        if c not in seen: 
            seen.add(c)
            uniq.append(c)
    return uniq

def face_brightness_top_left()->Dict[str,int]:
    """Brightness ordering for cube faces under top-left light: left>top>right."""
    return {"left":3,"top":2,"right":1}

def outline_color(base:Color, style:str="tinted")->Color:
    """Outline style per guide: 'black' or 'tinted' (~2–3× darker than base)."""
    style=style.lower()
    if style=="black": 
        return (0,0,0)
    if style not in ("tinted","soft"): 
        raise ValueError("style ∈ {'black','tinted','soft'}")
    
    r,g,b=base
    # move toward darker by factor; keep hue-ish by scaling each channel
    f=0.35
    return (_clamp8(int(r*f)), _clamp8(int(g*f)), _clamp8(int(b*f)))

# Dithering utilities per guide (checker → smoother with more tones)
_CHECKER=[[0,1],[1,0]]
_BAYER4=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]

def checker_mask(w:int,h:int)->List[int]:
    if w<1 or h<1: 
        raise ValueError("w,h>=1")
    return [ _CHECKER[(y&1)][(x&1)] for y in range(h) for x in range(w) ]

def ordered_bayer4_mask(w:int,h:int)->List[int]:
    return [ _BAYER4[y&3][x&3] for y in range(h) for x in range(w) ]

def dither_blend(a:Color, b:Color, w:int, h:int, method:str="checker")->List[Color]:
    """Return w*h pixels blending a→b via mask; 'checker' or 'bayer4'."""
    if method=="checker":
        m=checker_mask(w,h)
        out=[]
        for i,v in enumerate(m):
            out.append(a if v<1 else b)
        return out
    
    if method in ("bayer","bayer4","ordered"):
        m=ordered_bayer4_mask(w,h)
        out=[]
        # threshold at half-scale to split evenly
        for v in m:
            out.append(a if v<8 else b)
        return out
    
    raise ValueError("method ∈ {'checker','bayer4'}")

def ramp_indices_two_to_four(steps:int=4)->List[int]:
    """Example of expanding from 2 to 4 tones for smoother transitions."""
    if steps<2: 
        raise ValueError("steps>=2")
    return list(range(steps))

def highlight_edges(points:List[Tuple[int,int]])->List[int]:
    """Mark edge indices to highlight (corners with curvature spikes)."""
    n=len(points)
    if n<4: 
        return []
    
    marks=[0]*n
    for i in range(1,n-1):
        x0,y0=points[i-1]
        x1,y1=points[i]
        x2,y2=points[i+1]
        v1=(x1-x0,y1-y0)
        v2=(x2-x1,y2-y1)
        dot=v1[0]*v2[0]+v1[1]*v2[1]
        if dot<0: 
            marks[i]=1
    return marks

def apply_lighting_scheme(base_color:Color, scheme:str="top_left")->Dict[str,Color]:
    """Apply standard lighting scheme to generate face colors."""
    if scheme != "top_left":
        raise ValueError("only 'top_left' scheme supported")
    
    r,g,b = base_color
    
    # Generate three face tones: lit (brightest), top (mid), shadow (darkest)
    lit = (_clamp8(r+40), _clamp8(g+40), _clamp8(b+40))
    top = (_clamp8(r+10), _clamp8(g+10), _clamp8(b+10))
    shadow = (_clamp8(r-35), _clamp8(g-35), _clamp8(b-35))
    
    return {
        "left": lit,    # brightest face
        "top": top,     # middle brightness
        "right": shadow # darkest face
    }

if __name__=="__main__":
    # Demo usage
    base = (120, 80, 60)
    faces = apply_lighting_scheme(base)
    print("Face colors:", faces)
    
    palette = [(i*32, i*16, 255-i*32) for i in range(8)]
    selected = choose_mid_third_swatches(palette, 3)
    print("Mid-third palette:", selected)