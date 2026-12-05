import argparse
import json
import sys
from . import inspect

def main(argv=None):
    p = argparse.ArgumentParser(description='Check raster image metadata for print placement.')
    p.add_argument('files', nargs='+')
    p.add_argument('--width-mm', required=True, type=float)
    p.add_argument('--height-mm', required=True, type=float)
    p.add_argument('--min-ppi', default=150, type=float)
    p.add_argument('--aspect-tolerance', default=1.0, type=float)
    p.add_argument('--require-cmyk', action='store_true')
    p.add_argument('--json', action='store_true', help='machine-readable output')
    a = p.parse_args(argv)
    results, failed = [], False
    for path in a.files:
        try:
            r = inspect(path, a.width_mm, a.height_mm, a.min_ppi, a.aspect_tolerance, a.require_cmyk)
            results.append(r.to_dict())
        except Exception as e:
            results.append({'path':path, 'error':str(e)})
            failed = True
    if a.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            if 'error' in r:
                print(f"{r['path']}: ERROR: {r['error']}", file=sys.stderr)
            else:
                print(f"{r['path']}: {r['pixels'][0]} x {r['pixels'][1]} px | {r['effective_ppi'][0]} x {r['effective_ppi'][1]} PPI | {r['color_mode']}")
                print('  ' + (', '.join(r['warnings']) or 'No metadata warnings'))
    return 2 if failed else 1 if any(r.get('warnings') for r in results) else 0

if __name__ == '__main__':
    sys.exit(main())
