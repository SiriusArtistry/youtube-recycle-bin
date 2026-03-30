import json_file as jf
import os

def init():
    global lds, cats, lvt, VERBOSE
    
    VERBOSE = os.environ.get('VERBOSE',False)
    lds = jf.leads()
    cats = lds.keys()
    if VERBOSE: print("CFG: GOT ALL LEADS...")