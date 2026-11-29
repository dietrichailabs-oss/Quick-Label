"""CSV parsing and explicit token substitution, without evaluation or macros."""
import csv,io,re
from dataclasses import replace
from pathlib import Path
from .model import Document
from .codes import validated_value, qr_matrix

TOKEN=re.compile(r'\{\{([^{}]+)\}\}')
def read_csv(path):
    with Path(path).open('rb') as f: raw=f.read(8*1024*1024+1)
    if len(raw)>8*1024*1024: raise ValueError('CSV exceeds 8 MiB')
    r=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),strict=True)
    headers=next(r,[])
    if not headers or len(headers)>200 or any(not h.strip() or len(h)>128 or h=='#' or '{' in h or '}' in h for h in headers) or len(set(headers))!=len(headers): raise ValueError('Invalid or duplicate CSV headers')
    rows=[]
    for lineno,row in enumerate(r,2):
        if not row or not any(x.strip() for x in row): continue
        if len(row)!=len(headers): raise ValueError(f'CSV record {lineno}: incorrect field count')
        if len(rows)>=10000: raise ValueError('CSV exceeds 10,000 records')
        rows.append(dict(zip(headers,row)))
    return headers,rows

def generate(doc,rows,indices=None,copies=1,start=1):
    if type(copies) is not int or not 1<=copies<=1000 or type(start) is not int or start<0: raise ValueError('Invalid batch options')
    selected=list(range(len(rows))) if indices is None else list(indices)
    if len(selected)*copies>100000: raise ValueError('Batch too large')
    for seq,idx in enumerate(selected,start):
        if type(idx) is not int or not 0<=idx<len(rows): raise ValueError('Invalid record selection')
        record=rows[idx]; fields={**record,'#':str(seq)}
        def substitute(m):
            if m[1] not in fields: raise ValueError(f'Unmapped field: {m[1]}')
            return fields[m[1]]
        els=[]
        for e in doc.elements:
            v=replace(e,text=TOKEN.sub(substitute,e.text)) if e.kind in ('text','barcode','qr') else replace(e)
            if v.kind=='barcode': validated_value(v.barcode,v.text)
            if v.kind=='qr': qr_matrix(v.text)
            els.append(v)
        result=Document(doc.width,doc.height,doc.background,els).validate()
        for _ in range(copies): yield result
