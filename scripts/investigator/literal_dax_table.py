"""Recognize a closed literal DATATABLE declaration; never evaluate its values."""
import re


def declared_columns(expression):
    if not isinstance(expression,str) or len(expression)>100000:return None
    string=r'"(?:[^"\r\n]|"")*"'
    number=r'-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?'
    token=re.compile(r'\s*('+string+'|'+number+r'|[A-Za-z_][A-Za-z_0-9]*|[(),{}])')
    parts=[];at=0
    while at<len(expression):
        if not expression[at:].strip():break
        match=token.match(expression,at)
        if not match:return None
        parts.append(match[1]);at=match.end()
    index=0
    def take(value=None):
        nonlocal index
        if index>=len(parts):raise ValueError()
        result=parts[index];index+=1
        if value is not None and result.upper()!=value:raise ValueError()
        return result
    try:
        take('DATATABLE');take('(');columns=[]
        while True:
            name=take()
            if not name.startswith('"'):return None
            columns.append(name[1:-1].replace('""','"'));take(',')
            if take().upper() not in ('STRING','INTEGER','DOUBLE','CURRENCY','BOOLEAN','DATETIME'):return None
            take(',')
            if parts[index]=='{':break
        if len(set(columns))!=len(columns):return None
        take('{')
        while True:
            take('{')
            for position in range(len(columns)):
                if position:take(',')
                value=take()
                if not (re.fullmatch(string,value) or re.fullmatch(number,value) or value.upper() in ('TRUE','FALSE')):return None
            take('}')
            if parts[index]!=',':break
            take(',')
        take('}');take(')')
        return columns if index==len(parts) else None
    except (ValueError,IndexError):return None
