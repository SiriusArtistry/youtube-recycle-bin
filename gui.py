import config, os, search_parse, search_youtube, json_file, device_info
from nicegui import app as nicegui_app, ui, run
from fastapi.responses import FileResponse
from contextlib import contextmanager

print('\n'*1)
print('*'*40+'\nGUI: STARTING APPLICATION...\n'+'*'*40)
try:
    config.init()
    VERBOSE = config.VERBOSE
except (TypeError, AttributeError):
    VERBOSE = True
    ui.navigate.to('/no-lead')

ENVIRONMENT = config.ENVIRONMENT
WORKING_DIR = config.WORKING_DIR
BACKEND_DIR = config.BACKEND_DIR
WEB_ID      = config.WEB_ID

TITLE = 'YouTube Recycle Bin'

@nicegui_app.on_page_exception
def error_page(exception: Exception) -> None:
    common_header()
    gui_style()
    with ui.column().classes('absolute-center items-center gap-8 w-auto'):
        ui.icon('error_outline', size='xl').style('color: gray')
        ui.label(f'Encountered an issue...').classes('text-2xl').style('color: gray')
        ui.code(str(exception)).classes('w-auto')
        ui.button('Try Again',on_click=lambda:ui.navigate.to('/')).classes(f'w-40px justify-self-center !text-{flat_color}')

@ui.page('/no-lead')
def raise_filenotfound_error():
    gui_style()
    if not config.lds:
       raise FileNotFoundError(f'Could not find leads file in \'{BACKEND_DIR}\'...')
    else:
        ui.navigate.to('/')

@ui.page('/rate-limit')
def raise_ratelimit_error():
    gui_style()
    raise ConnectionError('Couldn\'t reach YouTube...')

@ui.page('/search-error')
def raise_search_error():
    gui_style()
    if 'params' not in nicegui_app.storage.user or not nicegui_app.storage.user['params']['st']:
        gui_init()
        raise TypeError(f'Had trouble using lead \'{nicegui_app.storage.user['lead']}\'...')
    else:
        ui.navigate.to('/')

@contextmanager
def disable(button: ui.button):
    button.disable()
    try:
        yield
    finally:
        button.enable()

@ui.refreshable
def gui_style():
    ui.add_head_html('<meta name="darkreader-lock">')
    # TODO: Get dark_mode preference from system
    dark_mode = nicegui_app.storage.user.get('dark_mode', True)
    gui_color_primary   = ['#FFFFFF','#212121']
    gui_color_secondary = ["#F0F0F0",'#1D1D1D']
    gui_color_accent    = ['#FF0033','#FF0033']
    gui_color_page      = ["#FDFDFD",'#111111']
    ui.colors(primary   = gui_color_primary[dark_mode], 
              secondary = gui_color_secondary[dark_mode], 
              accent    = gui_color_accent[dark_mode], 
              page      = gui_color_page[dark_mode])
    ui.query('body').style(f'background-color: {gui_color_page[dark_mode]} text: xl')
    ui.dark_mode(dark_mode)

def gui_init():
    if config.lds:
        if VERBOSE: print("GUI: FOUND LEADS...")
        user_settings = ['results','last_search','cat','lvt','list_view','dark_mode']
        default_settings = [False,[0,"",0],'old',100,False,True]
        for setting, default in zip(user_settings,default_settings):
            if setting not in nicegui_app.storage.user: nicegui_app.storage.user[setting] = default
        nicegui_app.storage.user['lead'], nicegui_app.storage.user['params'] = search_parse.randomize_lead(nicegui_app.storage.user['cat'])
        true_settings = ['allow_try_again','allow_search','cat_lock']
        for setting in true_settings:
            nicegui_app.storage.user[setting] = True
        false_settings = ['lead_lock']
        for setting in false_settings:
            nicegui_app.storage.user[setting] = False
        if VERBOSE: print("GUI: LOADED USER SETTINGS...")
    else:
        ui.navigate.to('/no-lead')

def toggle_button(button_element,setting,icons=['toggle_off','toggle_on']):
    nicegui_app.storage.user[setting] = not nicegui_app.storage.user[setting]
    button_element.set_icon(icons[nicegui_app.storage.user[setting]])
    if VERBOSE: print(f'GUI: Setting \'{setting}\' toggled to {nicegui_app.storage.user[setting]} ')

def common_header():
    global main_header, dark_mode, flat_color
    ui.add_head_html('''
        <style>
            /* For Chrome, Safari, Edge, Opera */
            input[type="number"]::-webkit-outer-spin-button,
            input[type="number"]::-webkit-inner-spin-button {
                -webkit-appearance: none;
                margin: 0;
            }

            /* For Firefox */
            input[type="number"] {
                -moz-appearance: textfield;
            }
        </style>
            ''')
    dark_mode = nicegui_app.storage.user.get('dark_mode', True)
    dark_icons = ['light_mode','dark_mode']
    flat_color = ['black','white'][dark_mode]
    img_invert = ['','invert'][dark_mode]
    reveal = 'reveal' if device_info.is_mobile() else ''
    with ui.header().props(f'{reveal}').classes(replace='gap-4 row items-center min-h-14 px-4 grid-rows-1 grid-flow-col absolue-full') as main_header:
        @ui.refreshable
        def header_content():
            ui.button(on_click=lambda: left_drawer.toggle(), icon='menu').props(f'flat color={flat_color}').classes('md:px-0')
            # ui.label('YouTube Recycle Bin')
            with ui.link(target='/'):
                ui.interactive_image(f'{WORKING_DIR}YTRB_logo_beta_{flat_color}.png').style('max-width: 100px').classes('display:block')
        header_content()
    
    with ui.left_drawer(value=False).classes(f'disable-scrollbar').props('width=60') as left_drawer:
        @ui.refreshable
        def drawer_content():
            with ui.column().classes('h-full w-full'):
                with ui.button(icon=dark_icons[dark_mode], on_click=lambda: (
                    toggle_button(dark_view_btn,setting='dark_mode',icons=dark_icons), 
                    gui_style.refresh(), 
                    header_content.refresh(), 
                    drawer_content.refresh(),
                    ui.navigate.reload()
                    )).props(f'flat color={flat_color}').classes('w-full') as dark_view_btn:
                    ui.tooltip(['Light Mode','Dark Mode'][dark_mode]).props('delay="1000"')
                ui.space()
                with ui.link(target='https://github.com/zauberzeug/nicegui',new_tab=True):
                    with ui.interactive_image('https://nicegui.io/logo.png').classes(f'w-full h-auto {img_invert}'):
                        ui.tooltip('Built with NiceGUI').props('delay="1000" anchor="center right" self="center left"')
                with ui.link(target='https://github.com/SiriusArtistry/youtube-recycle-bin',new_tab=True):
                    with ui.interactive_image(f'https://cdn.jsdelivr.net/gh/selfhst/icons@main/png/github.png').classes(f'w-full h-auto {img_invert}'):
                        ui.tooltip('Source code on Github').props('delay="1000" anchor="center right" self="center left"')
                with ui.link(target='/about'):
                    with ui.icon('info',color=flat_color, size='32px'):
                        ui.tooltip('About').props('delay="1000" anchor="center right" self="center left"')
        drawer_content()

class YouTubeLink(ui.link):
    def __init__(self, target = '', text = 'Go to Youtube', new_tab = True):
        filter_invert = ['50%','100%'][dark_mode]
        super().__init__(text, f'https://www.youtube.com/results?search_query={target}', new_tab)
        ui.add_css(f"""
            .ext[href^="http"]::after {{
                content: "";
                display: inline-block;
                width: 0.8em;
                height: 0.8em;
                margin-left: 0.25em;
                background-size: 100%;
                background-image: url('{WORKING_DIR}external-link-26.png');
                filter: invert({filter_invert});
            }}
        """)
        self.classes('text-accent ext w-40px')

@ui.page('/')
def main_page():
    if VERBOSE: print('.'*40+'\nGUI: MAIN PAGE')
    if VERBOSE: print(f'USER: {nicegui_app.storage.browser['id']}')
    gui_style()
    gui_init()
    common_header()
    lock_icons = ['lock_open','lock']
    dark_mode = nicegui_app.storage.user.get('dark_mode', True)
    show_params = True

    @ui.refreshable
    def gui_lead_header():
        global lead_lock_btn
        nicegui_app.storage.user['allow_try_again'] = True
        with ui.button(icon=lock_icons[nicegui_app.storage.user['lead_lock']], on_click=lambda: toggle_button(lead_lock_btn,setting='lead_lock',icons=lock_icons)).props(f'flat color={flat_color}') as lead_lock_btn:
            ui.tooltip('Lock Lead').props('delay="1000"')
        with ui.select(label='Lead',options=list(config.lds[nicegui_app.storage.user['cat']].keys()),\
                    with_input=True,on_change=lambda: gui_lead_select()).bind_value(nicegui_app.storage.user,'lead')\
                        .classes(f'w-500px text-{flat_color}'):
            ui.tooltip('Lead').props('delay="1000"')
                
        gui_update_params.refresh()

    def gui_lead_select():
        nicegui_app.storage.user['params'] = search_parse.lead_select(nicegui_app.storage.user['cat'],nicegui_app.storage.user['lead'])
        gui_update_params.refresh()

    def gui_cat_select():
        try:
            nicegui_app.storage.user['lead'], nicegui_app.storage.user['params'] = search_parse.cat_select(nicegui_app.storage.user['cat'])
        except (RuntimeError):
            ui.navigate.to('/search-error')
        gui_lead_header.refresh()

    def get_params():
        try:
            nicegui_app.storage.user['params'] = search_parse.params(nicegui_app.storage.user['cat'],nicegui_app.storage.user['lead'])
        except (IndexError, TypeError):
            ui.navigate.to('/search-error')
        gui_update_params.refresh()

    @ui.refreshable
    def gui_update_params():
        nicegui_app.storage.user['params'] = search_parse.params(nicegui_app.storage.user['cat'],nicegui_app.storage.user['lead'])
        if nicegui_app.storage.user['params']['rh']:
            for r in nicegui_app.storage.user['params']['rh']:
                ui.input(label='X'*len(r),value=r).classes('max-w-15').set_enabled(False)

        if nicegui_app.storage.user['params']['rn']:
            i=0
            for r in nicegui_app.storage.user['params']['rn']:
                if 'between' in nicegui_app.storage.user['params']['prm']:
                    b = nicegui_app.storage.user['params']['prm']['between']
                    if any(isinstance(el, list) for el in b):
                        A = b[i][0]
                        B = b[i][1]
                        i+=1
                    else:
                        A = b[0]
                        B = b[1]
                    rmin, rmax = A, B
                else:
                    rmin = 0
                    rmax = 9999
                ui.number(label='X'*len(r),value=r,min=rmin,max=rmax)\
                    .classes('max-w-15').set_enabled(False)

        if nicegui_app.storage.user['params']['date_eval'][0]:
            date_picker = nicegui_app.storage.user['params']['date_eval'][1]
            if 'after' in nicegui_app.storage.user['params']['prm']:
                date_after = f' (after {nicegui_app.storage.user['params']['prm']['after']})'
            else:
                date_after = ''
            ui.date_input(label=f'Date{date_after}', value=date_picker)\
                .classes('w-auto max-w-38').set_enabled(False)\
            # .bind_value_from(date_picker)

        if nicegui_app.storage.user['params']['time_eval'][0]:
            time_picker = nicegui_app.storage.user['params']['time_eval'][1]
            ui.time_input(label='Time', value=time_picker).classes('max-w-32').set_enabled(False)
                # .bind_value_from(time_picker)\
    
    @ui.refreshable
    def gui_searched_term():
        if int(nicegui_app.storage.user['last_search'][0])>0:
            with ui.row().classes(replace='row items-center w-[100%] no-wrap').style('margin: 0; padding: 0; display: flex;'):
                info = f'Found {nicegui_app.storage.user['last_search'][0]} videos matching \'{nicegui_app.storage.user['last_search'][1]}\' with less than {format(nicegui_app.storage.user['last_search'][2],',')} views...\t'
                info = info.replace('less than 0','no').replace('1 videos', '1 video')
                ui.label(info)
                ui.space()
                grid_icons = ['list','grid_view']
                with ui.button(icon=grid_icons[nicegui_app.storage.user['list_view']], on_click=lambda: (toggle_button(list_view_btn,setting='list_view',icons=grid_icons), gui_load_cards.refresh())).props(f'flat color={flat_color}') as list_view_btn:
                    ui.tooltip('Toggle View').props('delay="1000"')
                YouTubeLink(nicegui_app.storage.user['last_search'][1])
    
    @ui.refreshable
    def gui_load_cards():
        global try_again_row
        if nicegui_app.storage.user['results'] and isinstance(nicegui_app.storage.user['results'],list):
            if VERBOSE: print(f"GUI: FETCHING RESULTS...")
            results = nicegui_app.storage.user['results']
            list_view = nicegui_app.storage.user['list_view']
            layout = ['columns','rows'][list_view]
            layout_class = ['',' flex-row no-wrap'][list_view]
            layout_style = ['500px','100%'][list_view]
            with ui.grid().classes('w-full').style(f'grid-template-{layout}: repeat(auto-fit, minmax(300px, 1fr))'):
                for result in results:
                    if result['thumbnails']:
                        tmb = result['thumbnails']
                    ti = result['title']
                    ti_ml = 45
                    ch = result['channel']
                    ch_ml = 25
                    if not list_view: 
                        if len(ti) > ti_ml:
                            ti = ti[:ti_ml-3] + "..."
                        if len(ch) > ch_ml:
                            ch = ch[:ch_ml-3] + '...'
                    ds = result['long_desc']
                    dr = result['duration']
                    vw = result['views']
                    up = result['publish_time']
                    lnk = 'https://youtube.com' + result['url_suffix']
    
                    with ui.link(target=lnk,new_tab='true').classes('text-primary !no-underline justify-center').style(f'max-width: {layout_style};'):
                        with ui.card().tight().props('flat').style(f'max-width: full; max-height: 280px').classes(f'bg-secondary{layout_class}'):
                            img_class = ['full','sm'][list_view]
                            with ui.image(tmb[-1]).classes(f'aspect-180/101; max-h-md max-w-{img_class}'):
                                ui.label(dr).classes(f'text-right rounded-md text-white text-xs font-semibold p-1 right-4 bottom-2')
                            with ui.card_section():
                                ui.label(ti).style(f'color: {flat_color}; font-weight: 1000')
                                with ui.row().style('color: grey'):
                                    ui.label(vw)
                                    ui.label(up)
                                ui.label(ch).classes('text-accent')
                                ui.label(ds)

        else:
            if nicegui_app.storage.user['results'] == False or not isinstance(nicegui_app.storage.user['results'],list):
                if VERBOSE: print(f"GUI: NO RESULTS, NEW INSTANCE...")
                with ui.column().classes('absolute-center w-3/4'):
                    ui.space()
                    ui.label('Welcome to the YouTube Recycle Bin').style('font-size: 200%')
                    ui.label('🎲 Randomize and 🔎 Search to get started...')
            else:
                if VERBOSE: print(f"GUI: NO RESULTS, NO MATCH...")
                with ui.column().classes('absolute-center w-7/8').style(replace=''):
                    ui.space()
                    ui.icon('help_outline', size='xl').style('color: gray')
                    with ui.row(wrap=False):
                        info = f'Nothing here for \'{nicegui_app.storage.user['last_search'][1]}\' with less than {format(nicegui_app.storage.user['last_search'][2],',')} views...\t'
                        info = info.replace('less than 0','no').replace('1 videos', '1 video')
                        ui.label(info).style('color: gray').classes('w-3/5 justify-center')
                        ui.space()
                        YouTubeLink(nicegui_app.storage.user['last_search'][1])
                    with ui.row() as try_again_row:
                        ui.button('Try Again',on_click=lambda e: gui_try_again(e.sender)).classes(f'w-40px justify-self-center !text-{flat_color}').set_enabled(nicegui_app.storage.user['allow_try_again'])

    async def gui_search_youtube(button: ui.button) -> None:
        with disable(button):
            try:
                nicegui_app.storage.user['results'] = await run.cpu_bound(search_youtube.search, nicegui_app.storage.user['cat'], nicegui_app.storage.user['params']['st'], nicegui_app.storage.user['lvt'])
            except (ConnectionError, KeyError):
                ui.navigate.to('/rate-limit')
            gui_load_cards.refresh()
            nicegui_app.storage.user['last_search'] = [len(nicegui_app.storage.user['results']),nicegui_app.storage.user['params']['st'],int(nicegui_app.storage.user['lvt'])]
            gui_searched_term.refresh()

    async def gui_try_again(button: ui.button) -> list:
        global try_again_row
        nicegui_app.storage.user['allow_try_again'] = False
        with disable(button):
            with try_again_row:
                ui.spinner(size='lg', color='accent')
            try:
                nicegui_app.storage.user['results'] = await run.cpu_bound(search_youtube.try_again, nicegui_app.storage.user['cat'], nicegui_app.storage.user['params']['st'], nicegui_app.storage.user['lvt'])
            except (ConnectionError, KeyError):
                ui.navigate.to('/rate-limit')
            nicegui_app.storage.user['last_search'] = [len(nicegui_app.storage.user['results']),nicegui_app.storage.user['params']['st'],int(nicegui_app.storage.user['lvt'])]
            gui_load_cards.refresh()

    def gui_randomize():
        nicegui_app.storage.user['allow_try_again'] = True
        if VERBOSE: print('?'*40+'\nGUI: RANDOMIZING...')
        if not nicegui_app.storage.user['cat_lock']:
            nicegui_app.storage.user['lead_lock'] = False
            nicegui_app.storage.user['cat'], nicegui_app.storage.user['lead'], nicegui_app.storage.user['params'] = search_parse.randomize_cat()
            gui_lead_header.refresh()
        else:
            if not nicegui_app.storage.user['lead_lock']:
                nicegui_app.storage.user['lead'], nicegui_app.storage.user['params'] = search_parse.randomize_lead(nicegui_app.storage.user['cat'])
                gui_lead_header.refresh()
            else:
                get_params()

    def toggle_params():
        pass

    with main_header:
        with ui.button(on_click=lambda: gui_randomize(), icon='casino').props(f'flat color={flat_color}'):
            ui.tooltip('Randomize').props('delay="1000"')

        if show_params:
            with ui.button(icon=lock_icons[nicegui_app.storage.user['cat_lock']], on_click=lambda: toggle_button(cat_lock_btn,setting='cat_lock',icons=lock_icons)).props(f'flat color={flat_color}') as cat_lock_btn:
                ui.tooltip('Lock Category').props('delay="1000"')
            with ui.select(options=list(config.cats),on_change=lambda: gui_cat_select()).bind_value(nicegui_app.storage.user,'cat'):
                ui.tooltip('Category').props('delay="1000"')
            
            gui_lead_header()
            get_params()
            gui_update_params()

            ui.space()
            with ui.number(label='Views',value=nicegui_app.storage.user['lvt'],precision=0,min=0).bind_value(nicegui_app.storage.user,'lvt').classes('max-w-15 disable-scrollbars'):
                ui.tooltip('Max Viewcount').props('delay="1000"')
        else:
            with ui.button(on_click=lambda: toggle_params(), icon='tune').props(f'flat color={flat_color}'):
                        ui.tooltip('Parameters').props('delay="1000"')
            ui.space()

        with ui.button(icon='search',on_click=lambda e:gui_search_youtube(e.sender)).props('flat color=accent') as search_btn:
            ui.tooltip('Search').props('delay="1000"')

    gui_searched_term()
    gui_load_cards()

    return {'Hello':'World'}

@ui.page('/about')
def about_page():
    gui_style()
    common_header()
    with main_header:
        ui.space()
        with ui.button(icon='search',on_click=lambda: ui.navigate.to('/')).props('flat color=accent'):
            ui.tooltip('Search').props('delay="1000"')
    with ui.column().classes('justify-center h-full'):
        ui.markdown(json_file.readme())
        ui.space()
        ui.label(nicegui_app.storage.browser['id']).style('color: gray')
        ui.label(device_info.get_device_info()).style('color: gray')

@ui.page('/{path}')
def not_found_page(path: str):
    if path == 'favicon.ico':
        return FileResponse(f"{WORKING_DIR}favicon.ico")
    gui_style()
    common_header()
    with ui.column().classes('absolute-center items-center gap-8 w-auto'):
        ui.label('404').classes('text-h1')
        ui.icon('error_outline', size='xl').style('color: gray')
        ui.label(f'This page does not exist...').classes('text-2xl').style('color: gray')
        ui.button('Go Home',on_click=lambda:ui.navigate.to('/')).classes(f'w-40px justify-self-center !text-{flat_color}')

if WEB_ID:
    ui.add_head_html(f'''
        <script defer 
                src="https://metrics.siriusartistry.io/script.js" 
                data-website-id="{WEB_ID}">
        </script>
        ''', shared=True)
    print(f"GUI: Sending analytics to Umami Web ID \'{WEB_ID}\'")
else:
    print("GUI: Warning: Umami Web ID not set. Analytics disabled.")

# OG Meta Tags
ui.add_head_html('''
    <meta property="og:type" content="website" />
    <meta property="og:title" content="Enter YouTube's Recycle Bin" />
    <meta property="og:description" content="The internet's largest video graveyard" />
    <meta property="og:url" content="https://recyclebin.siriusartistry.io/" />
    <meta property="og:image" content="https://recyclebin.siriusartistry.io/img/YTRB_logo_beta_white.png" />
    <meta name="theme-color" content="#ED1C24" />
    
    <!-- Twitter / Large Card Support -->
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content="YouTube Recycle Bin" />
    <meta name="twitter:description" content="The internet's largest video graveyard" />
    <meta name="twitter:image" content="https://recyclebin.siriusartistry.io/img/YTRB_logo_beta_white.png" />
''', shared=True)

print(f'GUI: Running in environment \'{ENVIRONMENT}\'')
base_config = {'title':TITLE, 'storage_secret':TITLE,'host':'0.0.0.0','port':config.APP_PORT,'favicon':f'{WORKING_DIR}favicon.ico'}
nicegui_app.add_static_files(f"{WORKING_DIR}", f"{WORKING_DIR}")
nicegui_app.add_static_files('/img', 'img')

# TODO: Figure out why SSL isn't working
if ENVIRONMENT == 'local':
    ui.run(**base_config)
else:
    server_config = base_config | {
        'reload':False}
    # if USE_SSL:
    #     print("GUI: Using SSL...")
    #     SSL_CERT_PATH = config.SSL_CERT_PATH
    #     server_config = server_config | {
    #         'ssl_certfile':f'{SSL_CERT_PATH}/domain.cert.pem',
    #         'ssl_keyfile' :f'{SSL_CERT_PATH}/private.key.pem'}
    ui.run(**server_config)