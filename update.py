import datetime
import json
import os
import re
import urllib.request

token = os.getenv('GITHUB_TOKEN', '')
SHANGHAI_TZ = datetime.timezone(datetime.timedelta(hours=8))
now_shanghai = datetime.datetime.now(SHANGHAI_TZ)
current_time = now_shanghai.strftime('%Y-%m-%d %H:%M:%S')
cache_bust = now_shanghai.strftime('%Y%m%d%H%M%S')

TOP_PROJECTS = [
    'QuantumNous/new-api',
    'Claude-Guardian/Claude-Guardian',
    'DUNHKpcc/ocs-ai',
    'DUNHKpcc/dpcc-harness',
    'router-for-me/CLIProxyAPI',
]
TOTAL_STARS_LABEL = '30k+'


def fetch_json(url: str):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'DUNHKpcc-profile-updater'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode('utf-8'))


def format_repo(repo: dict) -> dict:
    desc = (repo.get('description') or '-').replace('|', '\\|').strip()
    return {
        'star': repo['stargazers_count'],
        'link': repo['html_url'],
        'name': repo['name'],
        'description': desc,
    }


def format_star_count(total: int) -> str:
    if total >= 1000:
        return f'{total / 1000:.1f}k'
    return str(total)


def fetcher(username: str):
    user = fetch_json(f'https://api.github.com/users/{username}')
    top_repos = [format_repo(fetch_json(f'https://api.github.com/repos/{full_name}')) for full_name in TOP_PROJECTS]
    top_repos.sort(key=lambda x: x['star'], reverse=True)
    return {
        'name': user.get('name') or username,
        'top_repos': top_repos,
        'total_stars': sum(repo['star'] for repo in top_repos),
    }


abstract_tpl = """# Hi, I'm {github_name} (@{github_username})

> Building AI Coding Agents, LLM Gateways & Developer Tools · [DPCC API](https://api.dpccgaming.xyz) · [Claude-Guardian](https://api.dpccgaming.xyz/guardian)

## Abstract
<p>
  <img src="./profile/stats.svg?v={cache_bust}" alt="{github_name}'s Github Stats" width="58%" />
  <img src="./profile/top-langs.svg?v={cache_bust}" alt="{github_name}'s Top Langs" width="37%" />
</p>

![skills](https://skillicons.dev/icons?i=go,ts,js,py,rust,react,nodejs,tailwind,docker,linux,nginx,mysql,redis,sqlite,git,githubactions,vscode)

"""

top_repos_header = """
## Top Projects
|Project|Description|Stars|
|:--|:--|:--|
"""

footer_tpl = f"""

*Last updated on: {current_time}*
"""


def render(github_username: str, github_data: dict) -> str:
    markdown = abstract_tpl.format(
        github_username=github_username,
        github_name=github_data['name'],
        cache_bust=cache_bust,
    )
    top_section = top_repos_header
    for repo in github_data['top_repos']:
        top_section += '|[{name}]({link})|{description}|`{star}⭐`|\n'.format(**repo)
    markdown += top_section
    markdown += footer_tpl
    return markdown


def update_stats_svg_stars(total_stars: int, stats_path: str = './profile/stats.svg') -> None:
    if not os.path.exists(stats_path):
        return
    with open(stats_path, 'r', encoding='utf-8') as f:
        svg = f.read()
    star_text = TOTAL_STARS_LABEL or format_star_count(total_stars)
    svg = re.sub(
        r'(Total Stars Earned:\s*)([^,<]+)',
        rf'\g<1>{star_text}',
        svg,
        count=1,
    )
    svg = re.sub(
        r'(<text\b[^>]*data-testid="stars"[^>]*>)([^<]*)(</text>)',
        rf'\g<1>{star_text}\g<3>',
        svg,
        count=1,
    )
    with open(stats_path, 'w', encoding='utf-8') as f:
        f.write(svg)


def writer(markdown: str) -> bool:
    try:
        with open('./README.md', 'w', encoding='utf-8') as f:
            f.write(markdown)
        return True
    except IOError:
        print('unable to write to file')
        return False


def main():
    github_username = os.getenv('GITHUB_USERNAME') or 'DUNHKpcc'
    github_data = fetcher(github_username)
    markdown = render(github_username, github_data)
    if writer(markdown):
        update_stats_svg_stars(github_data['total_stars'])


if __name__ == '__main__':
    main()
