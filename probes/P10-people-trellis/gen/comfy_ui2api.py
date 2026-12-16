#!/usr/bin/env python3
"""Convert a ComfyUI UI-format workflow template to an API-format prompt, headless.
 - resolves ComfySwitchNode / PrimitiveBoolean (so the unused model branch and its missing files are pruned)
 - maps widgets_values onto input names with the server's /object_info
Usage: python3 gen/comfy_ui2api.py <template.json> <out_api.json> <output_node_id> [--set-bool NODE_ID=true] [--image name.png]"""
import json, sys, urllib.request
from pathlib import Path

def info(t):
    return json.load(urllib.request.urlopen(f"http://127.0.0.1:8188/object_info/{t}"))[t]

def convert(tpl, out_id, bools, image):
    N = {n["id"]: n for n in tpl["nodes"]}; L = {l[0]: l for l in tpl["links"]}
    def link_of(node, name):
        for x in node.get("inputs", []):
            if x["name"] == name and x.get("link") is not None: return L[x["link"]]
    def switch_val(n):
        l = link_of(n, "switch")
        if l is not None:
            src = N[l[1]]; return bools.get(src["id"], bool((src.get("widgets_values") or [False])[0]))
        return bool((n.get("widgets_values") or [True])[0])
    def resolve(oid, slot):
        while N[oid]["type"] == "ComfySwitchNode":
            n = N[oid]; l = link_of(n, "on_true" if switch_val(n) else "on_false"); oid, slot = l[1], l[2]
        return oid, slot
    api = {}; seen = set(); todo = [out_id]
    while todo:
        i = todo.pop()
        if i in seen: continue
        seen.add(i); n = N[i]; t = n["type"]; spec = info(t)["input"]
        order = [(k, v) for sect in ("required", "optional") for k, v in spec.get(sect, {}).items()]
        listed = {x["name"]: x for x in n.get("inputs", [])}; wv = list(n.get("widgets_values") or []); wi = 0; inputs = {}
        for name, s in order:
            ty = s[0]; opts = s[1] if len(s) > 1 and isinstance(s[1], dict) else {}
            is_w = isinstance(ty, list) or ty in ("INT", "FLOAT", "STRING", "BOOLEAN", "COMBO", "LOAD_3D", "COLOR", "COMFY_DYNAMICCOMBO_V3") or bool(listed.get(name, {}).get("widget"))
            l = link_of(n, name); val = None
            if is_w and wi < len(wv):
                val = wv[wi]; wi += 1
                if opts.get("control_after_generate"): wi += 1
                if ty == "COMFY_DYNAMICCOMBO_V3":              # selected option's sub-widgets follow the key; API names are '<name>.<sub>'
                    opt = next(o for o in opts["options"] if o["key"] == val)
                    for sect in ("required", "optional"):
                        for sub in opt["inputs"].get(sect, {}):
                            inputs[f"{name}.{sub}"] = wv[wi]; wi += 1
            if l is not None:
                o, sl = resolve(l[1], l[2]); inputs[name] = [str(o), sl]; todo.append(o)
            elif is_w and val is not None:
                inputs[name] = val
        if t == "LoadImage" and image: inputs["image"] = image
        api[str(i)] = {"class_type": t, "inputs": inputs}
    return api

if __name__ == "__main__":
    tpl = json.load(open(sys.argv[1])); bools = {}; image = None
    for a in sys.argv[4:]:
        if a.startswith("--set-bool"): k, v = sys.argv[sys.argv.index(a) + 1].split("="); bools[int(k)] = v == "true"
    if "--image" in sys.argv: image = sys.argv[sys.argv.index("--image") + 1]
    api = convert(tpl, int(sys.argv[3]), bools, image)
    Path(sys.argv[2]).write_text(json.dumps(api, indent=1)); print(len(api), "nodes:", sorted({v["class_type"] for v in api.values()}))
