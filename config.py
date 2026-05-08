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
    # SSL_CERT_PATH = '/etc/ssl/certs' # path mounted in container

    # try:
    #     files = os.listdir(SSL_CERT_PATH)
    #     if VERBOSE: print(f"CFG: Found {len(files)} files in {SSL_CERT_PATH}.")
    #     USE_SSL = True
    # except PermissionError:
    #     if VERBOSE: print(f"CFG: Permission Denied: Cannot list files in {SSL_CERT_PATH}.")
    #     USE_SSL = False
    # except FileNotFoundError:
    #     if VERBOSE: print(f"CFG: Error: {SSL_CERT_PATH} does not exist in this container.")
    #     USE_SSL = False
    
    lds = jf.leads()
    cats = lds.keys()
    if VERBOSE: print("CFG: GOT ALL LEADS...")