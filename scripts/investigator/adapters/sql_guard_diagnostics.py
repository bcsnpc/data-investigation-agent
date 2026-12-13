"""Closed permission labels for own-session guard diagnostics; never driver text."""
PERMISSIONS=frozenset(('VIEW CHANGE TRACKING','REFERENCES','UNMASK','CONTROL','ALTER','TAKE OWNERSHIP',
                      'INSERT','UPDATE','DELETE','EXECUTE','RECEIVE','UPDATE STATISTICS'))

def permission_label(value):
    return value if isinstance(value,str) and value in PERMISSIONS else None
