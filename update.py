import datetime
import json
import os
import urllib.request

token = os.getenv('GITHUB_TOKEN', '')
SHANGHAI_TZ = datetime.timezone(datetime.timedelta(hours=8))
current_time = datetime.datetime.now(SHANGHAI_TZ).strftime('%Y-%m-%d %H:%M:%S')
top_repo_num = 10
recent_repo_num = 10


def fetch_json(url: str):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'DUNHKpcc-profile-updater'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode('utf-8'))


def fetcher(username: str):
    result = {
        'name': username,
        'public_repos': 0,
        'top_repos': [],
        'recent_repos': [],
    }
    user = fetch_json(f'https://api.github.com/users/{username}')
    result['name'] = user.get('name') or username

    repos = []
    for i in range(1, 2 + user.get('public_repos', 0) // 100):
        repos.extend(fetch_json(f'https://api.github.com/users/{username}/repos?per_page=100&page={i}'))

    processed_repos = []
    for repo in repos:
        if repo.get('fork'):
            continue
        desc = (repo.get('description') or '-').replace('|', '\\|').strip()
        pushed_dt = datetime.datetime.strptime(repo['pushed_at'], '%Y-%m-%dT%H:%M:%SZ').replace(
            tzinfo=datetime.timezone.utc
        ).astimezone(SHANGHAI_TZ)
        processed_repos.append({
            'score': repo['stargazers_count'] + repo['watchers_count'] + repo['forks_count'],
            'star': repo['stargazers_count'],
            'link': repo['html_url'],
            'created_at': repo['created_at'],
            'updated_at': repo['updated_at'],
            'pushed_at': pushed_dt.strftime('%Y-%m-%d %H:%M:%S'),
            'name': repo['name'],
            'description': desc,
        })

    result['top_repos'] = sorted(processed_repos, key=lambda x: x['star'], reverse=True)[:top_repo_num]
    result['recent_repos'] = sorted(processed_repos, key=lambda x: x['pushed_at'], reverse=True)[:recent_repo_num]
    return result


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

recent_repos_header = """
## Recent Updates
|Project|Description|Last Update|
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

    recent_section = recent_repos_header
    for repo in github_data['recent_repos']:
        repo['date'] = repo['pushed_at'].replace('-', '--').replace(' ', '-').replace(':', '%3A')
        recent_section += '|[{name}]({link})|{description}|![{pushed_at}](https://img.shields.io/badge/{date}-brightgreen?style=flat-square)|\n'.format(**repo)
    markdown += recent_section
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
