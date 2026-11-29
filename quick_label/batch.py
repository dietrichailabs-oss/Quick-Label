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

def batch_plan(rows,indices=None,copies=1,quantity_field=None,limit=10000):
    """Validate the entire selection and quantity budget before yielding labels."""
    if type(copies) is not int or not 1<=copies<=1000:
        raise ValueError('Copies must be an integer from 1 to 1,000')
    if type(limit) is not int or not 1<=limit<=100000:
        raise ValueError('Invalid batch limit')
    selected=list(range(len(rows))) if indices is None else list(indices)
    plan=[]; total=0
    for idx in selected:
        if type(idx) is not int or not 0<=idx<len(rows):
            raise ValueError('Invalid record selection')
        count=copies
        if quantity_field is not None:
            raw=rows[idx].get(quantity_field)
            if not isinstance(raw,str) or not re.fullmatch(r'[0-9]{1,4}',raw.strip()):
                raise ValueError(f'Preview record {idx+1}: quantity must be a whole number from 0 to 1,000')
            count=int(raw.strip())
            if count>1000:
                raise ValueError(f'Preview record {idx+1}: quantity exceeds 1,000')
        if count==0: continue
        total+=count
        if total>limit:
            raise ValueError(f'Batch exceeds {limit:,} labels; select fewer records or quantities')
        plan.append((idx,count))
    return plan

def generate(doc,rows,indices=None,copies=1,start=1,quantity_field=None,limit=10000):
    if type(start) is not int or not 0<=start<=1_000_000:
        raise ValueError('Sequence start must be between 0 and 1,000,000')
    plan=batch_plan(rows,indices,copies,quantity_field,limit)
    for seq,(idx,count) in enumerate(plan,start):
        fields={**rows[idx],'#':str(seq)}
        def substitute(m):
            if m[1] not in fields: raise ValueError(f'Unmapped field: {m[1]}')
            return fields[m[1]]
        try:
            els=[]
            for e in doc.elements:
                v=replace(e,text=TOKEN.sub(substitute,e.text)) if e.kind in ('text','barcode','qr') else replace(e)
                if v.kind=='barcode': validated_value(v.barcode,v.text)
                if v.kind=='qr': qr_matrix(v.text)
                els.append(v)
            result=Document(doc.width,doc.height,doc.background,els,doc.sheet).validate()
        except (ValueError,TypeError) as exc:
            raise ValueError(f'Preview record {idx+1}: {exc}') from exc
        for _ in range(count): yield result
