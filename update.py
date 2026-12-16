import datetime
import json
import os
import urllib.request

token = os.getenv('GITHUB_TOKEN', '')
SHANGHAI_TZ = datetime.timezone(datetime.timedelta(hours=8))
current_time = datetime.datetime.now(SHANGHAI_TZ).strftime('%Y-%m-%d %H:%M:%S')

TOP_PROJECTS = [
    'QuantumNous/new-api',
    'Claude-Guardian/Claude-Guardian',
    'DUNHKpcc/ocs-ai',
    'DUNHKpcc/dpcc-harness',
    'router-for-me/CLIProxyAPI',
]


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


def fetcher(username: str):
    user = fetch_json(f'https://api.github.com/users/{username}')
    top_repos = [format_repo(fetch_json(f'https://api.github.com/repos/{full_name}')) for full_name in TOP_PROJECTS]
    top_repos.sort(key=lambda x: x['star'], reverse=True)
    return {
        'name': user.get('name') or username,
        'top_repos': top_repos,
    }


abstract_tpl = """# Hi, I'm {github_name} (@{github_username})

> Building AI Coding Agents, LLM Gateways & Developer Tools · [DPCC API](https://api.dpccgaming.xyz) · [Claude-Guardian](https://api.dpccgaming.xyz/guardian)

## Abstract
<p>
  <img src="./profile/stats.svg" alt="{github_name}'s Github Stats" width="58%" />
  <img src="./profile/top-langs.svg" alt="{github_name}'s Top Langs" width="37%" />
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
    )
    top_section = top_repos_header
    for repo in github_data['top_repos']:
        top_section += '|[{name}]({link})|{description}|`{star}⭐`|\n'.format(**repo)
    markdown += top_section
    markdown += footer_tpl
    return markdown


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
    writer(markdown)


if __name__ == '__main__':
    main()
