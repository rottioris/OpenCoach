"""Consultar únicamente metadatos públicos, sin importar código ni usar credenciales."""
import urllib.request,json,concurrent.futures
repos="""vercel-labs/agent-browser microsoft/playwright rohitg00/agentmemory K-Dense-AI/scientific-agent-skills mukul975/Anthropic-Cybersecurity-Skills volcengine/OpenViking ai-boost/awesome-harness-engineering cathrynlavery/diagram-design unclebob/ub-mode android/skills google-ai-edge/mediapipe cutemo0953/open-rehab-exercises hitmanrepo/open-exercise-illustrations tashfeenahmed/freellmapi gymcoach-app/gymcoach nitishmalpotra/LoadProgress wger-project/wger astashov/liftosaur""".split()
def metadata(repo):
    base='https://api.github.com/repos/'+repo
    def get(suffix):
        with urllib.request.urlopen(base+suffix,timeout=12) as response:
            return json.load(response)
    try:
        info=get('')
        sha=get('/commits/'+info['default_branch'])['sha']
        return [info['full_name'],sha,(info.get('license') or {}).get('spdx_id','?')]
    except OSError as e:
        return [repo,None,getattr(e,'code','red')]
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        print(json.dumps(list(pool.map(metadata,repos))))
