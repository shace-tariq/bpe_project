import xml.etree.ElementTree as ET
from collections import defaultdict

def get_namespace(tag):
    if tag.startswith("{"):
        return tag[1:].split("}")[0]
    return ""

def build_graph(root):
    ns = {"xpdl": get_namespace(root.tag)}

    durations = {}
    succ = defaultdict(list)
    pred = defaultdict(list)

    for act in root.findall(".//xpdl:Activity", ns):
        aid = act.get("Id")
        dur = act.get("Duration")
        durations[aid] = int(dur) if dur else 0

    for t in root.findall(".//xpdl:Transition", ns):
        src = t.get("From")
        tgt = t.get("To")
        if src and tgt:
            succ[src].append(tgt)
            pred[tgt].append(src)

    return durations, succ, pred


def calculateCT(modified_xpdl):
    tree = ET.parse(modified_xpdl)
    root = tree.getroot()

    durations, succ, pred = build_graph(root)

    nodes = set(durations.keys())
    starts = [n for n in nodes if len(pred[n]) == 0]
    ends = [n for n in nodes if len(succ[n]) == 0]

    paths = []

    def dfs(node, path, time):
        path = path + [node]
        time += durations[node]

        if node in ends:
            paths.append((path, time))
            return

        for nxt in succ[node]:
            dfs(nxt, path, time)

    for s in starts:
        dfs(s, [], 0)

    if not paths:
        return {"paths": [], "critical": ([], 0), "simple_sum": sum(durations.values())}

    critical = max(paths, key=lambda x: x[1])

    return {
        "paths": paths,
        "critical": critical,
        "simple_sum": sum(durations.values())
    }
