"""Calibration test artwork using the ordinary shared label model."""
from .model import Document,Element

def calibration_label(width,height):
    if width<5 or height<5: raise ValueError('Calibration marks need a label at least 5 × 5 mm')
    inset=min(1.0,width/10,height/10)
    w,h=width-2*inset,height-2*inset
    elements=[Element(kind='rectangle',x=inset,y=inset,width=w,height=h,foreground='#000000')]
    mark=min(10.0,w/3,h/3)
    # Horizontal and vertical 10 mm (or smaller) reference marks.
    cx,cy=width/2,height/2
    elements.extend([
        Element(kind='line',x=cx-mark/2,y=cy-.15,width=mark,height=.3,foreground='#000000'),
        Element(kind='line',x=cx+.15,y=cy-mark/2,width=mark,height=.3,rotation=90,foreground='#000000'),
    ])
    if width>=25 and height>=15:
        elements.append(Element(x=inset+1,y=inset+1,width=w-2,height=min(5,h/4),
                                text=f'{width:g} × {height:g} mm • mark {mark:g} mm',
                                font_size=7,align='center',foreground='#000000'))
    return Document(width,height,elements=elements).validate()

def calibration_labels(doc,sheet):
    mark=calibration_label(doc.width,doc.height)
    # Test the remainder of the first sheet, including the selected start slot.
    return [mark]*(sheet.rows*sheet.cols-sheet.start)
