import json_file as jf
import os

def init():
    global lds, cats, lvt, ENVIRONMENT, APP_PORT, WORKING_DIR, BACKEND_DIR, USE_SSL, SSL_CERT_PATH, VERBOSE

    VERBOSE = os.environ.get('VERBOSE',False)
    ENVIRONMENT = os.environ.get('ENVIRONMENT','local')
    APP_PORT    = int(os.environ.get('APP_PORT',9900))
    print(f'CFG: Running on port {APP_PORT}')
    WORKING_DIR = os.environ.get('WORKING_DIR','img/')
    BACKEND_DIR = os.environ.get('BACKEND_DIR','docs/')
    WEB_ID = os.environ.get('WEB_ID', '')
   
    lds = jf.leads()
    cats = lds.keys()
    if VERBOSE: print("CFG: GOT ALL LEADS...")
    if VERBOSE and WEB_ID: print(f'CFG: Website ID: {WEB_ID}')