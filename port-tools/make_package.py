#!/usr/bin/env python3
"""Fill the Max package Jamoma057 around the binaries the CMake build put there.

    python3 -I port-tools/make_package.py PACKAGE_DIR

PACKAGE_DIR is the build's package folder (build/package/Jamoma057). The build has already put
externals/*.mxe64, extensions/jcom.loader.mxe64 and support/ (the five Jamoma057*.dll and the *.ttdll
extensions) there. This script adds what Jamoma 0.5.7 installed beside its binaries (see
port-notes/research.md §9):

  patchers/library        Modular/Max/library (components such as jcom.initialized, javascript, jamoma.xsd),
                          plus javascript/jcom.js_systeminfo.js made from its template with the version, as
                          0.5.7's Shared/build.rb did (jmod.output~ and six other patchers load it)
  patchers/modules        Modular/Max/modules (jmod.*/jalg.* modules with their help, html and media)
  extras/Jamoma057.maxpat the start page: Max's Extras menu and the Package Manager's Launch button ("homepatcher")
  examples/, media/       Modular/Max/documentation's examples and media, in Max 9's places for them, and icon.png,
                          as in Cycling '74's own packages (port-tools/package_layout.py; user, 2026-12-13)
  patchers/documentation  the rest of Modular/Max/documentation (overview, tutorials, help abstractions), plus
                          documentation/tutorials: Modular/Resources/Tutorials/Patches (the qmetro module
                          tutorial with its HTML page, the MetaModules examples; user's request 2026-12-11)
  help/                   the .maxhelp of every external in externals/ and extensions/, and of the
                          library's classes (from documentation/jamoma-help)
  default-definitions/    jcom.ui.maxdefines, jcom.textslider.maxdefines (Object Defaults of the UI objects)
  default-settings/       the eight Jamoma*.maxdefaults colour schemes
  interfaces/             jamoma057-obj-qlookup.json (port-tools/make_qlookup.py, committed)
  docs/refpages/jamoma057 reference pages of the jcom.* objects (port-tools/make_refpages.py, committed in
                          port-tools/package/docs)
  init/                   port-tools/package/init (jamoma057-keycommands.txt: Jamoma's patcher keys J M I X,
                          the Max 9 way; 0.5.7 set them in C and also took x, B, D, O)
  package-info.json, License.txt, ReadMe.txt

Folders below patchers/ keep their old layout, so relative references inside the patchers stay valid. The copied
patchers are cleaned of the developers' machine paths (`clean_patcher`): Max's dependency cache is
emptied (`[ ]`, the form Max itself writes for "no dependencies"; it is a record of the last save, used
for collectives and standalones, not for loading, and Max refills it on save; current packages such as
Data Knot ship it empty) and absolute `umenu` prefixes are cleared. Module labels on jcom.ui get the background behind
them and, if they have none, Jamoma's black text (`port-tools/check_label_colors.py`; Max 9 themes would draw
them light on light, and black alone would not read on the dark editing background).
Windows that would open partly off the screen are moved onto it (top >= 100, left >= 60), and thispatcher objects lose
their saved Mac window state (`port-tools/check_windows.py`).
Jamoma's help abstractions get 0.5.7's ramp addresses, a clean grid and the full title (`port-tools/fix_help.py`).
The help files are laid out after port-notes/design-guideline.md (`port-tools/help_design.py`).
Patchers get the package style styles/<package>.maxstyle: the 2014 light look for number boxes, toggles,
menus, buttons and text fields without colours of their own, embedded in each patcher as Max 9 saves it
(`port-tools/check_light_style.py`). Text in presentation views that would not read in every Max 9 theme
(contrast below 4.5:1) gets colours of its own (`port-tools/check_contrast.py`).
Fonts only macOS has (Helvetica, Helvetica Neue, Geneva, Lucida Grande; Max 9 on Windows draws them in a fallback)
become Arial, Verdana or Tahoma (`port-tools/check_fonts.py`).
Every thispatcher that gets "front" gets a hidden jcom.place left of it, so the window opens on the display of
its parent window (`port-tools/check_window_place.py`). The sources stay unchanged. Left out:
Modular/Max/deprecated and object-palettes (Max 5 palette format), the .maxref.yml sources of
reference pages (converted later), editor and OS junk. Files are copied; only the copied patchers are cleaned; the script
is idempotent (it replaces only the folders it writes). The originals in the repo stay unchanged.
"""
import json, os, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX = os.path.join(ROOT, 'Modular', 'Max')
JUNK = ('.DS_Store', 'Thumbs.db', 'desktop.ini')
JUNK_EXT = ('.maxref.yml', '.maxref.png', '.rtf', '.applescript')


def keep(name):
    return not (name in JUNK or name.startswith('._') or name.endswith(JUNK_EXT))


def copy_tree(src, dst):
    n = 0
    for d, dirs, files in os.walk(src):
        dirs[:] = sorted(x for x in dirs if not x.startswith('.'))
        for f in sorted(files):
            if not keep(f):
                continue
            out = os.path.join(dst, os.path.relpath(d, src))
            os.makedirs(out, exist_ok=True)
            shutil.copy2(os.path.join(d, f), os.path.join(out, f))
            n += 1
    return n


def is_absolute(path):
    return path.startswith(('/', '~')) or (len(path) > 2 and path[1] == ':') or 'Macintosh HD:' in path


def clean_patcher(path):
    """Empty the dependency cache, clear absolute umenu prefixes; returns how many machine paths went."""
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    removed = 0
    changed = [False]

    def walk(o):
        nonlocal removed
        if isinstance(o, dict):
            if o.get('dependency_cache'):
                removed += sum(1 for e in o['dependency_cache'] if is_absolute(e.get('bootpath', '')))
                o['dependency_cache'] = []
                changed[0] = True
            if o.get('maxclass') == 'umenu' and is_absolute(o.get('prefix', '')):
                o['prefix'] = ''
                removed += 1
                changed[0] = True
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(data)
    if changed[0]:
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, indent='\t', ensure_ascii=False)
            f.write('\n')
    return removed


def built_names(pkg):
    names = []
    for sub in ('externals', 'extensions'):
        folder = os.path.join(pkg, sub)
        if os.path.isdir(folder):
            names += [f[:-len('.mxe64')] for f in os.listdir(folder) if f.endswith('.mxe64')]
    return sorted(names)


def help_files(names):
    """<Project>/implementations/MaxMSP/<name>/<name>.maxhelp for each built external."""
    found = {}
    for project in ('Modular', 'Foundation', 'DSP', 'Graph', 'AudioGraph'):
        impl = os.path.join(ROOT, project, 'implementations', 'MaxMSP')
        for name in names:
            p = os.path.join(impl, name, name + '.maxhelp')
            if os.path.isfile(p):
                found.setdefault(name, p)
    return found


def make_systeminfo_js(pkg):
    """jcom.js_systeminfo.js from its template, with the version and revision the libraries report
    (port-tools/stubs/TTModularVersion.h), as Shared/build.rb did for 0.5.7 releases."""
    import re
    stub = open(os.path.join(ROOT, 'port-tools', 'stubs', 'TTModularVersion.h'), encoding='utf-8').read()
    version = re.search(r'TT_MODULAR_VERSION "([^"]*)"', stub).group(1)
    rev = re.search(r'TT_MODULAR_REV "([^"]*)"', stub).group(1)
    js = os.path.join(pkg, 'patchers', 'library', 'javascript')
    text = open(os.path.join(js, 'jcom.js_systeminfo.template.js'), encoding='utf-8').read()
    text, n1 = re.subn(r'MODULAR_VERSION = "[^"]*"', f'MODULAR_VERSION = "{version}"', text)
    text, n2 = re.subn(r'MODULAR_REV = "[^"]*"', f'MODULAR_REV = "{rev}"', text)
    assert n1 == 1 and n2 == 1, 'template changed'
    with open(os.path.join(js, 'jcom.js_systeminfo.js'), 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    return f'jcom.js_systeminfo.js ({version}, {rev})'



def is_own_package(folder, name):
    """True if FOLDER is missing, empty, or a package whose package-info.json carries NAME (every Max 9 package
    has a package-info.json, so the file alone proves nothing; its name does). Guards the deletes below."""
    if not os.path.isdir(folder) or not os.listdir(folder):
        return True
    try:
        with open(os.path.join(folder, 'package-info.json'), encoding='utf-8') as f:
            return json.load(f).get('name') == name
    except (OSError, ValueError, AttributeError):
        return False

def fix_midi_in_help(pkg):
    """The jcom.midi.in# help sent its output to jcom.log#, which never existed (user test 7: a print at the
    outlet showed nothing, as Graph objects pass dictionaries, not Max messages). In the copy, jcom.iter#
    takes its place, as in the help's own "p Look_Whats_Inside": it turns each dictionary into Max messages
    for the print. Returns 1 if changed (check: check_patchers.py own)."""
    path = os.path.join(pkg, 'help', 'jcom.midi.in#.maxhelp')
    if not os.path.isfile(path):
        return 0
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    p = data['patcher']
    for b in p['boxes']:
        box = b['box']
        if box.get('text') == 'jcom.log#':
            box['text'] = 'jcom.iter#'
            x, y = box['patching_rect'][:2]
            p['boxes'].append({'box': {
                'id': 'obj-jamoma057-iter', 'maxclass': 'comment', 'numinlets': 1, 'numoutlets': 0,
                'patching_rect': [x + 130.0, y, 260.0, 47.0],
                'text': 'jcom.iter# turns the graph\'s dictionaries into Max messages: play notes and watch '
                        'the Max Console (a print at jcom.midi.in# itself gets nothing)'}})
            with open(path, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(data, f, indent='\t', ensure_ascii=False)
                f.write('\n')
            return 1
    return 0


SEARCHED = ('patchers', 'help', 'examples', 'extras')       # folders with patchers (and, rebuilt, emptied first)
LAUNCHER = 'Jamoma057.maxpat'


def make_launcher(pkg):
    """Launch patcher (Extras menu, Package Manager) and icon: port-tools/package_layout.py."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('package_layout',
                                                  os.path.join(ROOT, 'port-tools', 'package_layout.py'))
    layout = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(layout)
    layout.write(pkg, LAUNCHER, layout.launch(
        'Jamoma 0.5.7', 'Modular framework for Max, ported to 64-bit Max 9',
        'Runs patchers written for Jamoma 0.5 (jcom.* objects, jmod.* modules) unchanged. Needs the Microsoft Visual '
        'C++ Redistributable (x64), 2015-2022.', 'jmodular.icon.png', [
            ('Start', [('Overview', 'jamoma-overview.maxpat'), ('Tutorials', 'jamoma-tutorials.maxpat')]),
            ('Examples', [('Big Jamoma patch', 'BigJamomaPatch.maxpat'), ('Video', 'Video_Example.maxpat'),
                          ('Teatrix', 'teatrix.maxpat'),
                          ('Simple recorder', 'simpleRecorder~.maxpat'),
                          ('Scripting', 'Scripting_Example.maxpat')]),
            ('Help for the main objects', [(f, f + '.maxhelp') for f in (
                'jcom.hub', 'jcom.parameter', 'jcom.message', 'jcom.return', 'jcom.ui')]),
            ('Help for modules', [(f, f + '.maxhelp') for f in (
                'jmod.filter~', 'jmod.degrade~', 'jmod.multidelay~', 'jmod.cueManager')])]))
    shutil.copy2(os.path.join(ROOT, 'Modular', 'Resources', 'Icons', 'jamoma-icons-modular-128x128.png'),
                 os.path.join(pkg, 'icon.png'))


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith('-'):
        sys.exit(__doc__)
    pkg = os.path.abspath(sys.argv[1])
    # subfolders of PKG are deleted and rebuilt: only in a Jamoma057 package (CMake writes its package-info.json
    # first); a wrong argument must not lose someone's patchers/ or help/
    if not is_own_package(pkg, 'Jamoma057'):
        sys.exit(f'{pkg} is not a Jamoma057 package (package-info.json with "name": "Jamoma057"): nothing changed')
    os.makedirs(pkg, exist_ok=True)
    for sub in SEARCHED + ('media', 'default-definitions', 'default-settings', 'init', 'interfaces'):
        shutil.rmtree(os.path.join(pkg, sub), ignore_errors=True)

    for sub in ('library', 'modules', 'documentation'):
        n = copy_tree(os.path.join(MAX, sub), os.path.join(pkg, 'patchers', sub))
        print(f'patchers/{sub}: {n} files')
    n = copy_tree(os.path.join(ROOT, 'Modular', 'Resources', 'Tutorials', 'Patches'),
                  os.path.join(pkg, 'patchers', 'documentation', 'tutorials'))
    print(f'patchers/documentation/tutorials: {n} files')
    print('patchers/library/javascript: ' + make_systeminfo_js(pkg))
    # Max 9's places for demos and media, as in Cycling '74's own packages (port-tools/package_layout.py). Everything
    # refers to these files by name only (2026-12-13); templates, html and graphics use paths and stay
    for sub, dst in (('examples', 'examples'), ('media', 'media')):
        shutil.move(os.path.join(pkg, 'patchers', 'documentation', sub), os.path.join(pkg, dst))
        print(f'{dst}: {len(os.listdir(os.path.join(pkg, dst)))} files')

    # The unit-test runner is built into support/ (it needs the DLLs beside it) but is not part of the package.
    for f in os.listdir(os.path.join(pkg, 'support')) if os.path.isdir(os.path.join(pkg, 'support')) else []:
        if f.startswith(('jamoma057_unit_tests', 'jamoma057_wacom_test')):
            os.remove(os.path.join(pkg, 'support', f))
            print(f'support: removed {f} (test runner)')

    names = built_names(pkg)
    helps = help_files(names)
    os.makedirs(os.path.join(pkg, 'help'), exist_ok=True)
    for name, p in sorted(helps.items()):
        shutil.copy2(p, os.path.join(pkg, 'help', os.path.basename(p)))
    # Help of the library's own classes (jcom.send~, jcom.receive~, jcom.send, jcom.receive) and of two
    # JavaScript objects lives in documentation/jamoma-help in 0.5.7; Max 9 packages keep help in help/.
    # Moved, not copied: two files of the same name on the search path make Max warn.
    jhelp = os.path.join(pkg, 'patchers', 'documentation', 'jamoma-help')
    moved = []
    for f in sorted(os.listdir(jhelp)) if os.path.isdir(jhelp) else []:
        if f.endswith('.maxhelp') and not os.path.exists(os.path.join(pkg, 'help', f)):
            shutil.move(os.path.join(jhelp, f), os.path.join(pkg, 'help', f))
            moved.append(f[:-len('.maxhelp')])
    if moved:
        print(f'help: moved from documentation/jamoma-help: {" ".join(moved)}')
    # jcom.loader is no object for patchers: an extension Max loads at startup, without messages or inlets
    missing = [n for n in names if n not in helps and n != 'jcom.loader']
    print(f'help: {len(helps)} of {len(names)} externals (jcom.loader needs none: loaded at startup, no object)')
    if missing:
        sys.exit(f'externals without a help file: {" ".join(missing)}')
    if not names:
        print('warning: no .mxe64 in externals/ or extensions/ (build first, or this is not a Windows build)')

    make_launcher(pkg)
    cleaned = files = 0
    for sub in SEARCHED:
        for d, _, fs in os.walk(os.path.join(pkg, sub)):
            for f in fs:
                if f.endswith(('.maxpat', '.maxhelp')):
                    n = clean_patcher(os.path.join(d, f))
                    cleaned += n
                    files += 1 if n else 0
    print(f'patchers and help: dependency caches emptied, {cleaned} machine paths removed in {files} files')

    searched = [os.path.join(pkg, sub) for sub in SEARCHED]
    # Module labels on jcom.ui: background behind them + Jamoma's black text (Max 9 themes): check_label_colors.py
    import importlib.util
    spec = importlib.util.spec_from_file_location('check_label_colors',
                                                  os.path.join(ROOT, 'port-tools', 'check_label_colors.py'))
    labels = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(labels)
    n, files = labels.run(searched, fix=True)
    print(f'patchers and help: {n} module labels on jcom.ui given background and text colour in {files} files')

    # Jamoma's own help abstractions: ramp addresses, overlapping rows, the cut title: fix_help.py
    spec = importlib.util.spec_from_file_location('fix_help', os.path.join(ROOT, 'port-tools', 'fix_help.py'))
    helpfix = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helpfix)
    print(f'help abstractions: {len(helpfix.run(pkg, fix=True))} problems fixed, {len(helpfix.run(pkg))} left')

    # Single modules: the playback speed of jmod.input~ limited (crash in Max's sfplay~, test 10): fix_modules.py
    spec = importlib.util.spec_from_file_location('fix_modules', os.path.join(ROOT, 'port-tools', 'fix_modules.py'))
    modules = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modules)
    print(f'modules: {len(modules.run(pkg, fix=True))} problems fixed, {len(modules.run(pkg))} left')

    print(f'help: jcom.midi.in# output through jcom.iter# instead of the never existing jcom.log#: '
          f'{fix_midi_in_help(pkg)}')

    # Help files after the design guideline (Arial 13, no overlaps): help_design.py; before the window check
    spec = importlib.util.spec_from_file_location('help_design', os.path.join(ROOT, 'port-tools', 'help_design.py'))
    hdesign = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hdesign)
    n, left = hdesign.run(pkg, fix=True)
    print(f'help design: {n} help files laid out, {len(left)} problems left' + ''.join('\n  ' + x for x in left[:20]))

    # Number boxes of the help files show the value the object starts with: help_defaults.py, after the layout
    spec = importlib.util.spec_from_file_location('help_defaults', os.path.join(ROOT, 'port-tools', 'help_defaults.py'))
    defaults = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(defaults)
    print(f'help number boxes: {len(defaults.run(pkg, fix=True))} start values set, {len(defaults.run(pkg))} problems left')

    # Windows off the screen on Windows (Mac window positions, saved thispatcher window states): check_windows.py
    spec = importlib.util.spec_from_file_location('check_windows', os.path.join(ROOT, 'port-tools', 'check_windows.py'))
    windows = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(windows)
    counts, files = windows.run(searched, do_fix=True)
    print(f"patchers and help: {counts['rect']} windows moved on screen, {counts['thispatcher']} saved window "
          f"states removed, in {files} files")

    # The fixed light look: page, object boxes and text the same in every Max theme, as the authors drew them
    # (style styles/Jamoma057.maxstyle, patcher colours): check_light_style.py
    spec = importlib.util.spec_from_file_location('check_light_style',
                                                  os.path.join(ROOT, 'port-tools', 'check_light_style.py'))
    light = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(light)
    _, c = light.run(pkg, do_fix=True)
    print(f'patchers and help, fixed light look: {light.summary(c)}')

    # Text in presentation views readable in every Max 9 theme (WCAG 4.5:1; user test 7): check_contrast.py,
    # after the style, which it takes into account
    spec = importlib.util.spec_from_file_location('check_contrast', os.path.join(ROOT, 'port-tools', 'check_contrast.py'))
    contrast = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(contrast)
    contrast.main(['--fix', pkg])

    # Fonts only macOS has -> Arial / Verdana / Tahoma, so Windows and macOS draw the same text: check_fonts.py
    spec = importlib.util.spec_from_file_location('check_fonts', os.path.join(ROOT, 'port-tools', 'check_fonts.py'))
    fonts = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fonts)
    out, files = fonts.run(searched, do_fix=True)
    print(f'patchers and help: {sum(1 for x in out if x[4])} Mac-only fonts replaced in {files} files'
          + (f', {sum(1 for x in out if not x[4])} unknown left' if any(not x[4] for x in out) else ''))

    # Windows opened with thispatcher "front" go to their parent window's display (jcom.place):
    # check_window_place.py
    spec = importlib.util.spec_from_file_location('check_window_place',
                                                  os.path.join(ROOT, 'port-tools', 'check_window_place.py'))
    place = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(place)
    n, files = place.run(searched, do_fix=True)
    print(f'patchers and help: jcom.place beside {n} thispatcher front cords in {files} files')

    # Cords these scripts added: right-angled bends around the boxes, the hidden ones too; last, as boxes move before: route_cords.py
    spec = importlib.util.spec_from_file_location('route_cords', os.path.join(ROOT, 'port-tools', 'route_cords.py'))
    cords = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cords)
    cords.run(ROOT, pkg, True)

    support = os.path.join(MAX, 'support')
    for sub, ext in (('default-definitions', '.maxdefines'), ('default-settings', '.maxdefaults')):
        os.makedirs(os.path.join(pkg, sub), exist_ok=True)
        files = sorted(f for f in os.listdir(support) if f.endswith(ext))
        for f in files:
            shutil.copy2(os.path.join(support, f), os.path.join(pkg, sub, f))
        print(f'{sub}: {len(files)} files')

    n = copy_tree(os.path.join(ROOT, 'port-tools', 'package', 'init'), os.path.join(pkg, 'init'))
    print(f'init: {n} files')

    # Reference pages of the jcom.* objects (port-tools/make_refpages.py; committed, so CI needs no PyYAML)
    n = copy_tree(os.path.join(ROOT, 'port-tools', 'package', 'docs'), os.path.join(pkg, 'docs'))
    print(f'docs: {n} reference pages')

    # Max 9's object lookup (autocomplete, object browser): port-tools/make_qlookup.py, committed (user, 2026-12-11)
    n = copy_tree(os.path.join(ROOT, 'port-tools', 'package', 'interfaces'), os.path.join(pkg, 'interfaces'))
    print(f'interfaces: {n} file')

    shutil.copy2(os.path.join(ROOT, 'Modular', 'License.txt'), os.path.join(pkg, 'License.txt'))
    with open(os.path.join(pkg, 'ReadMe.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(README)
    info = {
        'name': 'Jamoma057',
        'displayname': 'Jamoma 0.5.7 (64-bit port)',
        'version': '0.5.7',
        'author': 'The contributors to Jamoma',
        'authors': ['The contributors to Jamoma'],
        'description': 'Jamoma 0.5.7 (2012) built for 64-bit Max 9, to run patchers that use its jcom.* '
                       'objects and jmod.* modules unchanged.',
        'tags': ['jamoma', 'modular', 'legacy'],
        'homepatcher': LAUNCHER,
        'extends': '',
        'extensible': 0,
        'package_extra': {'copyright': 'Copyright (c) the contributors to Jamoma', 'forcerestart': 1},
        'max_version_min': '9.0',
        'max_version_max': 'none',
        'os': {'windows': {'platform': ['x64'], 'min_version': '10'}},
        'filetype': 'package',
        'website': 'https://github.com/jamoma/JamomaCore',
    }
    with open(os.path.join(pkg, 'package-info.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(info, f, indent='\t', ensure_ascii=False)
        f.write('\n')


README = """Jamoma057: Jamoma 0.5.7 for 64-bit Max 9 (Windows x64)

A port of Jamoma 0.5.7 (JamomaCore a3a4e3a2, JamomaModular 99c36245) to 64-bit Max 9, so that
patchers written for it (jcom.* objects, jmod.* modules) open unchanged. It is not the current
Jamoma (j.* objects) and must not be installed together with an old 32-bit Jamoma 0.5.

Install: copy this folder into Documents/Max 9/Packages and restart Max.
Needs the Microsoft Visual C++ Redistributable (x64), 2015-2022.

externals/   jcom.* objects (.mxe64)
extensions/  jcom.loader, loaded when Max starts
support/     Jamoma057 libraries (.dll), run-time extensions (.ttdll), libsndfile and codec DLLs
licenses/    licences of the third-party DLLs
extras/      Jamoma057.maxpat, the start page (Max's Extras menu)
examples/    Jamoma's example patchers
media/       pictures and sounds of the help files
patchers/    Jamoma's library components and jmod.* modules
help/        help patchers

Licence: BSD, see License.txt. Source and build: branch jamoma057 of the JamomaCore fork.

Third-party libraries in support/ (used by jcom.soundfile.player≈ and jcom.soundfile.recorder≈ through
SoundfileLib.ttdll): libsndfile (GNU LGPL 2.1 or later) and the codec libraries it loads (FLAC, Ogg,
Vorbis, Opus, mpg123, LAME), unmodified DLL builds from vcpkg, dynamically linked. Their licences are in
licenses/. You may replace these DLLs with other compatible builds; sources: https://libsndfile.github.io/libsndfile/
and the projects named in licenses/.
"""

if __name__ == '__main__':
    sys.stdout.reconfigure(errors='replace')   # Windows console: names with ≈
    main()
