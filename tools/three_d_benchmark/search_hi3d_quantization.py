"""Read public release metadata; never download weights or install a runtime."""
from datetime import datetime, timezone
import json
from pathlib import Path
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

OUT = Path(__file__).resolve().parents[2] / 'evidence/limbless-pilot-v1/hi3d-v1-followup/quantization-search.json'


def fetch(url):
    try:
        request = Request(url, headers={'User-Agent': 'RimQud-benchmark-release-research'})
        with urlopen(request) as response:
            raw = response.read().decode('utf-8')
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return raw
    except Exception as error:
        return {'error': str(error), 'url': url}


def main():
    record = {'checked_utc': datetime.now(timezone.utc).isoformat(), 'scope': 'Public metadata and model cards only; no weights downloaded',
              'hf_queries': {}, 'model_repositories': {}, 'github': {}}
    ids = set()
    for query in ('Hi3D', 'Hi3Dv1.0', 'Sparc3D'):
        result = fetch('https://huggingface.co/api/models?' + urlencode({'search': query, 'limit': 100, 'full': 'true'}))
        record['hf_queries'][query] = result
        if isinstance(result, list):
            ids.update(row['id'] for row in result)
    for repo_id in sorted(ids):
        info = fetch('https://huggingface.co/api/models/' + repo_id)
        card = fetch('https://huggingface.co/' + repo_id + '/raw/main/README.md')
        record['model_repositories'][repo_id] = {'info': info, 'readme': card}
    for name, url in {
        'official_forks': 'https://api.github.com/repos/hi3d-official/Hi3Dv1.0/forks?per_page=100&sort=newest',
        'official_issues': 'https://api.github.com/repos/hi3d-official/Hi3Dv1.0/issues?state=all&per_page=100',
        'related_repositories': 'https://api.github.com/search/repositories?' + urlencode({'q': 'Hi3D in:name,description', 'per_page': 100}),
    }.items():
        record['github'][name] = fetch(url)
    OUT.write_text(json.dumps(record, indent=2), encoding='utf-8')
    print(json.dumps({'saved': str(OUT), 'hf_repositories': sorted(ids),
                      'github': {k: {'error': v['error']} if isinstance(v, dict) and 'error' in v else
                                 [row['full_name'] if 'full_name' in row else row.get('title') for row in (v.get('items', []) if isinstance(v, dict) else v)]
                                 for k, v in record['github'].items()}}, indent=2))


if __name__ == '__main__':
    main()
