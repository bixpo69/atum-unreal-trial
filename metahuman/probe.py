"""What can MetaHuman Creator do on a machine with no screen and no sign-in? Asks nothing of Epic's servers."""
import unreal
def say(*a): unreal.log("PROBE " + " ".join(str(x) for x in a))
def attempt(name, f):
    try: r = f(); say("OK", name, "->", str(r)[:300]); return r
    except Exception as e: say("NO", name, "->", repr(e)[:300])
say("started", unreal.SystemLibrary.get_engine_version())
names = [n for n in dir(unreal) if n.startswith("MetaHumanCharacter")]
say("classes", len(names))
sub = attempt("subsystem", lambda: unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem))
if sub: say("calls", [n for n in dir(sub) if not n.startswith("_")][:150])
reg = unreal.AssetRegistryHelpers.get_asset_registry()
attempt("scan", lambda: reg.search_all_assets(True))
kinds = {}
for a in reg.get_all_assets():
    p = str(a.package_name)
    if "MetaHuman" in p:
        k = str(a.asset_class_path.asset_name); kinds.setdefault(k, []).append(p)
for k, v in sorted(kinds.items(), key=lambda x: -len(x[1]))[:40]: say("assets", k, len(v), v[:3])
tools = unreal.AssetToolsHelpers.get_asset_tools()
ch = attempt("make a character", lambda: tools.create_asset("Trial", "/Game/People", unreal.MetaHumanCharacter, unreal.MetaHumanCharacterFactoryNew()))
if ch and sub:
    attempt("open it for editing", lambda: sub.try_add_object_to_edit(ch))
    attempt("rig state", lambda: sub.get_rigging_state(ch))
say("finished")
