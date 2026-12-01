"""Rebuild data/raw/gss_subset.pkl from the NORC GSS Cumulative File.

Downloads https://gss.norc.org/Documents/stata/GSS_stata.zip (~48 MB),
extracts gss7224_r3a.dta, and saves the 22 variables this build uses.
The .dta itself (~600 MB) is deleted afterwards; the subset is what the
analysis scripts read.
"""
import os
import urllib.request
import zipfile

import pandas as pd

URL = 'https://gss.norc.org/Documents/stata/GSS_stata.zip'
COLS = ['year', 'age', 'sex', 'marital', 'degree', 'childs', 'sibs',
        'socfrend', 'socrel', 'socommun', 'socbar', 'socpars', 'socsibs',
        'wtssall', 'wrkstat', 'hrs1', 'income', 'realinc', 'cohort',
        'region', 'happy', 'health']

os.makedirs('data/raw', exist_ok=True)
zpath = 'data/raw/GSS_stata.zip'
if not os.path.exists(zpath):
    print('downloading', URL)
    urllib.request.urlretrieve(URL, zpath)
with zipfile.ZipFile(zpath) as z:
    dta = [n for n in z.namelist() if n.endswith('.dta')][0]
    print('extracting', dta)
    z.extract(dta, 'data/raw')
df = pd.read_stata(os.path.join('data/raw', dta), columns=COLS,
                   convert_categoricals=False)
df.to_pickle('data/raw/gss_subset.pkl')
print('saved data/raw/gss_subset.pkl', df.shape)
os.remove(os.path.join('data/raw', dta))
os.remove(zpath)
print('cleaned up the .dta and the zip')
