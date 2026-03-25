#!/usr/bin/env python3
"""
LILA BLACK Player Journey Visualizer — Data Extraction Script
Run this when new parquet data is available to regenerate lila_viz.html

Usage:
    pip install pyarrow pillow
    python3 extract.py player_data/
"""
import sys, os, json, base64, io, struct, re

DATA_DIR = sys.argv[1] if len(sys.argv) > 1 else 'player_data'
MINIMAP_DIR = os.path.join(DATA_DIR, 'minimaps')
OUTPUT_HTML = 'lila_viz.html'
TEMPLATE_HTML = 'index.html'

# ─── Try pyarrow first, fall back to binary scanner ───
try:
    import pyarrow.parquet as pq
    HAS_PYARROW = True
    print("✓ pyarrow available — using full parquet decode")
except ImportError:
    HAS_PYARROW = False
    print("⚠ pyarrow not available — using binary scanner (event positions approximate)")

def read_parquet_pyarrow(filepath):
    """Full parquet decode with pyarrow"""
    table = pq.read_table(filepath)
    df = table.to_pandas()
    df['event'] = df['event'].apply(lambda x: x.decode('utf-8') if isinstance(x, bytes) else x)
    return df

def read_parquet_binary(filepath):
    """Fallback: extract coords and events via binary scan"""
    with open(filepath, 'rb') as f:
        data = f.read()
    if data[:4] != b'PAR1':
        return None
    
    filename = os.path.basename(filepath)
    parts = filename.replace('.nakama-0', '').split('_', 1)
    user_id = parts[0]
    match_id = parts[1] if len(parts) > 1 else ''
    
    map_name = None
    for m in [b'AmbroseValley', b'GrandRift', b'Lockdown']:
        if m in data: map_name = m.decode(); break
    
    events = [ev for ev in ['Position','BotPosition','Kill','Killed','BotKill','BotKilled','KilledByStorm','Loot'] if ev.encode() in data]
    
    # Extract coordinate triples
    coords = []
    i = 4
    while i < len(data) - 11:
        try:
            x = struct.unpack_from('<f', data, i)[0]
            y = struct.unpack_from('<f', data, i+4)[0]
            z = struct.unpack_from('<f', data, i+8)[0]
            if -600 < x < 700 and 0 <= y < 600 and -600 < z < 700 and abs(x)>5:
                coords.append({'x': round(x,2), 'y': round(y,2), 'z': round(z,2)})
                i += 12; continue
        except: pass
        i += 4
    
    if not coords: return None
    return {'user_id': user_id, 'match_id': match_id, 'map_id': map_name, 'events': events, 'coords': coords}

def process_file(filepath):
    filename = os.path.basename(filepath)
    parts = filename.replace('.nakama-0', '').split('_', 1)
    user_id = parts[0]
    match_id = parts[1] if len(parts) > 1 else ''
    is_bot = bool(re.match(r'^\d+$', user_id))
    date = os.path.basename(os.path.dirname(filepath)).replace('_', ' ')
    
    if HAS_PYARROW:
        try:
            df = read_parquet_pyarrow(filepath)
            if df.empty: return None
            map_name = df['map_id'].iloc[0] if 'map_id' in df.columns else None
            events = list(df['event'].unique()) if 'event' in df.columns else []
            # Extract path (position events only, sorted by time)
            pos_df = df[df['event'].isin(['Position', 'BotPosition'])].sort_values('ts')
            coords = [{'x': round(float(row['x']),2), 'z': round(float(row['z']),2)} for _, row in pos_df.iterrows()]
            # Event positions
            ev_rows = df[~df['event'].isin(['Position', 'BotPosition'])]
            # Add t (timestamps normalized to 0-900s)
            if len(coords) > 0:
                min_t = df['ts'].min(); max_t = df['ts'].max()
                for i, c in enumerate(coords):
                    c['t'] = int(i * 900 / max(len(coords), 1))
            return {'user_id': user_id, 'match_id': match_id, 'map': map_name, 'is_bot': is_bot, 'date': date, 'events': events, 'coords': coords[:100], 'num_coords': len(coords)}
        except Exception as e:
            print(f"  pyarrow error {filename}: {e}")
            return None
    else:
        result = read_parquet_binary(filepath)
        if not result or not result.get('map_id'): return None
        coords = [{'x': c['x'], 'z': c['z'], 't': int(i*900/max(len(result['coords']),1))} for i, c in enumerate(result['coords'][:100])]
        return {'user_id': user_id, 'match_id': match_id, 'map': result['map_id'], 'is_bot': is_bot, 'date': date, 'events': result['events'], 'coords': coords, 'num_coords': len(result['coords'])}

# ─── Main extraction ───
print(f"\nScanning {DATA_DIR}...")
all_records = []
days = sorted([d for d in os.listdir(DATA_DIR) if d.startswith('February_')])
for day in days:
    folder = os.path.join(DATA_DIR, day)
    files = [f for f in os.listdir(folder) if f.endswith('.nakama-0')]
    for fname in files:
        result = process_file(os.path.join(folder, fname))
        if result and result.get('coords'):
            all_records.append(result)
    print(f"  {day}: {len(files)} files → {len(all_records)} total records")

# ─── Group into matches ───
matches_dict = {}
for d in all_records:
    mid = d['match_id']
    if mid not in matches_dict:
        matches_dict[mid] = {'id': mid, 'map': d['map'], 'date': d['date'], 'players': []}
    matches_dict[mid]['players'].append({
        'uid': d['user_id'], 'bot': d['is_bot'], 'ev': d['events'],
        'path': d['coords'], 'lx': d['coords'][-1]['x'], 'lz': d['coords'][-1]['z'],
    })
matches_list = list(matches_dict.values())
print(f"\n✓ {len(matches_list)} matches, {len(all_records)} player-match records")

# ─── Minimaps ───
try:
    from PIL import Image
    def resize_minimap(path, size=512):
        img = Image.open(path).resize((size, size))
        buf = io.BytesIO()
        fmt = 'JPEG' if path.endswith('.jpg') else 'PNG'
        img.save(buf, format=fmt, quality=75)
        mime = 'jpeg' if fmt == 'JPEG' else 'png'
        return f"data:image/{mime};base64,{base64.b64encode(buf.getvalue()).decode()}"
except ImportError:
    import cv2
    def resize_minimap(path, size=512):
        img = cv2.imread(path)
        img = cv2.resize(img, (size, size))
        ext = 'jpg' if path.endswith('.jpg') else 'png'
        _, buf = cv2.imencode(f'.{ext}', img)
        mime = 'jpeg' if ext=='jpg' else 'png'
        return f"data:image/{mime};base64,{base64.b64encode(buf.tobytes()).decode()}"

minimaps = {}
for name, fname in [('AmbroseValley','AmbroseValley_Minimap.png'), ('GrandRift','GrandRift_Minimap.png'), ('Lockdown','Lockdown_Minimap.jpg')]:
    path = os.path.join(MINIMAP_DIR, fname)
    if os.path.exists(path):
        minimaps[name] = resize_minimap(path)
        print(f"✓ {name} minimap: {len(minimaps[name])//1024} KB")

# ─── Build HTML ───
data_js = f"const MATCHES={json.dumps(matches_list, separators=(',',':'))};\nconst MINIMAPS={json.dumps(minimaps, separators=(',',':'))};\n"

template = TEMPLATE_HTML if os.path.exists(TEMPLATE_HTML) else OUTPUT_HTML
with open(template) as f:
    html = f.read()

if 'GAMEDATA_PLACEHOLDER' in html:
    html = html.replace('GAMEDATA_PLACEHOLDER', data_js)
    html = html.replace('<script src="gamedata.js"></script>', '')
else:
    # Replace inline data
    import re as re2
    html = re2.sub(r'const MATCHES=\[.*?\];', '', html, flags=re2.DOTALL)
    html = re2.sub(r'const MINIMAPS=\{.*?\};', '', html, flags=re2.DOTALL)
    html = html.replace('// ═══════════════════════════════════════════════════════════════\n// DATA (injected)', data_js)

with open(OUTPUT_HTML, 'w') as f:
    f.write(html)
print(f"\n✓ Written {OUTPUT_HTML} ({os.path.getsize(OUTPUT_HTML)//1024} KB)")
print("  Open in any browser — no server needed!")
