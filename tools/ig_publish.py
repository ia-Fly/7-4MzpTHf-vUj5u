#!/usr/bin/env python3
"""Publie un Reel sur @situation.douteuse via l'API Instagram (Facebook Login, utilisateur système).

Secrets : ~/.config/ig-api.env (IG_TOKEN, IG_USER_ID). Rien n'est affiché du token.

usage :
  python3 tools/ig_publish.py prepare VIDEO.mp4 --caption-file legende.txt [--thumb-ms 1500]
      -> envoie la vidéo (upload direct, pas d'hébergement public), attend le traitement Meta,
         affiche l'ID du conteneur. NE PUBLIE PAS. Un conteneur expire au bout de 24 h.
  python3 tools/ig_publish.py publish CONTAINER_ID
      -> publie le conteneur et affiche le lien du Reel.
  python3 tools/ig_publish.py post VIDEO.mp4 --caption-file legende.txt
      -> prepare + publish d'un coup.
  python3 tools/ig_publish.py quota
Option --url URL à la place de VIDEO.mp4 : Meta va chercher la vidéo à cette adresse publique.
"""
import argparse, json, os, sys, time, urllib.error, urllib.parse, urllib.request

API = 'https://graph.facebook.com/v23.0'
RUPLOAD = 'https://rupload.facebook.com/ig-api-upload/v23.0'
ENV = os.path.expanduser('~/.config/ig-api.env')


def load_env():
    env = {}
    with open(ENV) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                k, v = line.split('=', 1); env[k] = v
    for k in ('IG_TOKEN', 'IG_USER_ID'):
        if not env.get(k): sys.exit(f'{k} manquant dans {ENV}')
    return env


def call(method, url, params=None, headers=None, data=None, timeout=120):
    headers = dict(headers or {})
    if method == 'GET' and params:
        url += '?' + urllib.parse.urlencode(params)
    elif params is not None:
        data = urllib.parse.urlencode(params).encode()
        headers.setdefault('Content-Type', 'application/x-www-form-urlencoded')
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors='replace')
        try:
            j = json.loads(body); err = j.get('error') or j.get('debug_info') or j
            msg = f"{err.get('message')} (code {err.get('code')}/{err.get('error_subcode') or err.get('type')})"
            if err.get('message') is None: msg = body[:500]
        except Exception:
            msg = body[:500]
        sys.exit(f'Erreur API HTTP {e.code} : {msg}')


def prepare(env, video=None, url=None, caption='', thumb_ms=None):
    tok, ig = env['IG_TOKEN'], env['IG_USER_ID']
    p = {'media_type': 'REELS', 'caption': caption, 'share_to_feed': 'true', 'access_token': tok}
    if thumb_ms is not None: p['thumb_offset'] = str(thumb_ms)
    if url: p['video_url'] = url
    else: p['upload_type'] = 'resumable'
    cid = call('POST', f'{API}/{ig}/media', p)['id']
    print('conteneur créé :', cid, flush=True)

    if not url:
        size = os.path.getsize(video)
        with open(video, 'rb') as f: blob = f.read()
        r = call('POST', f'{RUPLOAD}/{cid}', data=blob, timeout=600, headers={
            'Authorization': f'OAuth {tok}', 'offset': '0', 'file_size': str(size)})
        if not r.get('success'): sys.exit(f'upload refusé : {r}')
        print(f'vidéo envoyée ({size / 1e6:.1f} Mo)', flush=True)

    for _ in range(90):  # ~15 min max
        s = call('GET', f'{API}/{cid}', {'fields': 'status_code,status', 'access_token': tok})
        code = s.get('status_code')
        if code == 'FINISHED': print('traitement Meta : OK'); return cid
        if code in ('ERROR', 'EXPIRED'): sys.exit(f'traitement Meta : {code} — {s.get("status")}')
        time.sleep(10)
    sys.exit(f'traitement trop long, conteneur {cid} (réessayer `publish` plus tard)')


def publish(env, cid):
    tok, ig = env['IG_TOKEN'], env['IG_USER_ID']
    mid = call('POST', f'{API}/{ig}/media_publish', {'creation_id': cid, 'access_token': tok})['id']
    m = call('GET', f'{API}/{mid}', {'fields': 'permalink,timestamp,caption', 'access_token': tok})
    print('publié :', m.get('permalink'), '| media id', mid, '|', m.get('timestamp'))
    n = len((m.get('caption') or '').strip())
    print(f'description en ligne : OK ({n} caractères)' if n else '⚠ DESCRIPTION ABSENTE en ligne : à ajouter dans l\'app Instagram')
    return mid, m.get('permalink')


def quota(env):
    r = call('GET', f"{API}/{env['IG_USER_ID']}/content_publishing_limit",
             {'fields': 'config,quota_usage', 'access_token': env['IG_TOKEN']})
    d = r['data'][0]; print(f"quota : {d['quota_usage']}/{d['config']['quota_total']} sur 24 h")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('action', choices=['prepare', 'publish', 'post', 'quota'])
    ap.add_argument('target', nargs='?', help='VIDEO.mp4 (prepare/post) ou CONTAINER_ID (publish)')
    ap.add_argument('--url'); ap.add_argument('--caption-file'); ap.add_argument('--caption', default='')
    ap.add_argument('--thumb-ms', type=int)
    a = ap.parse_args(); env = load_env()
    if a.action == 'quota': return quota(env)
    if a.action == 'publish':
        if not a.target: sys.exit('CONTAINER_ID manquant')
        return publish(env, a.target)
    if not a.target and not a.url: sys.exit('VIDEO.mp4 ou --url manquant')
    if a.target and not os.path.isfile(a.target): sys.exit(f'fichier introuvable : {a.target}')
    caption = open(a.caption_file).read().strip() if a.caption_file else a.caption
    if len(caption) > 2200: sys.exit('légende > 2200 caractères')
    cid = prepare(env, None if a.url else a.target, a.url, caption, a.thumb_ms)
    if a.action == 'post': publish(env, cid)


if __name__ == '__main__':
    main()
