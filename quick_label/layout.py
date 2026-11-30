"""Deterministic physical page layout, independent of printer and GUI."""
from dataclasses import dataclass
import math

@dataclass(frozen=True)
class Sheet:
    width:float=215.9
    height:float=279.4
    left:float=5
    top:float=5
    right:float=5
    bottom:float=5
    gap_x:float=2
    gap_y:float=2
    cols:int=2
    rows:int=5
    offset_x:float=0
    offset_y:float=0
    start:int=0
    def positions(self,w,h,count):
        nums=(self.width,self.height,self.left,self.top,self.right,self.bottom,self.gap_x,self.gap_y,self.offset_x,self.offset_y,w,h)
        if any(type(x) not in (int,float) or not math.isfinite(x) for x in nums): raise ValueError('Non-finite page setting')
        if min(self.width,self.height,w,h)<=0 or max(self.width,self.height,w,h)>1000 or min(self.left,self.top,self.right,self.bottom,self.gap_x,self.gap_y)<0 or max(self.left,self.top,self.right,self.bottom,self.gap_x,self.gap_y)>1000 or max(abs(self.offset_x),abs(self.offset_y))>100: raise ValueError('Invalid page geometry')
        if any(type(x) is not int for x in (self.cols,self.rows,self.start,count)) or not (1<=self.cols<=100 and 1<=self.rows<=100 and 0<=count<=100000): raise ValueError('Invalid layout quantity')
        slots=self.cols*self.rows
        if not 0<=self.start<slots: raise ValueError('Invalid starting position')
        used_w=self.cols*w+(self.cols-1)*self.gap_x
        used_h=self.rows*h+(self.rows-1)*self.gap_y
        # Validate nominal stock geometry first; calibration shifts the entire
        # sheet relative to the physical page, not the nominal margins.
        if self.left+used_w+self.right>self.width+1e-6 or self.top+used_h+self.bottom>self.height+1e-6:
            raise ValueError('Labels do not fit nominal page')
        x0=self.left+self.offset_x; y0=self.top+self.offset_y
        if x0 < -1e-6 or y0 < -1e-6 or x0+used_w>self.width+1e-6 or y0+used_h>self.height+1e-6:
            raise ValueError('Calibration shifts labels outside physical page')
        for i in range(count):
            page,slot=divmod(i+self.start,slots); row,col=divmod(slot,self.cols)
            yield page, x0+col*(w+self.gap_x), y0+row*(h+self.gap_y)
