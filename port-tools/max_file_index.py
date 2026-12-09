#!/usr/bin/env python3
"""Ask Max's own file index which folders are on its search path and where Max finds a file.

Usage:  max_file_index.py MAXDB [--paths PATTERN] [--file PATTERN]

MAXDB  Max 9's file database, e.g. on the Windows drive: <WINDOWS>/Users/<user>/AppData/Roaming/
       Cycling '74/Max 9/Database/c--program files-cycling '74-max 9-max.x64.maxdb
       (an SQLite file; it is copied to a temporary file first, so Max's copy is never touched)
--paths PATTERN   folders on the search path whose path contains PATTERN (case ignored)
--file PATTERN    files whose name contains PATTERN, with the folder Max knows them in

Found with it in test 2 (2026-12-09): the suite's modules (jmod.ag.granular.*) were not on Max's search
path, because a package's own top-level folders are not searched (only externals/, patchers/, help/, media/
and the like): the demo's bpatchers printed "bpatcher: error loading patcher jmod.ag.granular.*.maxpat".
"""
import argparse
import shutil
import sqlite3
import sys
import tempfile


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('maxdb')
    ap.add_argument('--paths')
    ap.add_argument('--file')
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        db = shutil.copy(a.maxdb, tmp + '/max.db')
        c = sqlite3.connect(db)
        if a.paths:
            for (p,) in c.execute("select _fullpath from _paths where _fullpath like ? order by _fullpath",
                                  ('%' + a.paths + '%',)):
                print(p)
        if a.file:
            for r in c.execute("select _filename, _path from _things where _filename like ? order by _filename",
                               ('%' + a.file + '%',)):
                print('%-50s %s' % r)
        if not (a.paths or a.file):
            print(c.execute("select count(*) from _paths").fetchone()[0], 'folders,',
                  c.execute("select count(*) from _things").fetchone()[0], 'files')
    return 0


if __name__ == '__main__':
    sys.exit(main())
