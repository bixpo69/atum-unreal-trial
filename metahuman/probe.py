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
# --- second look: what is in the presets, and how far can one be taken with no sign-in
import os, time
for c in ("MetaHumanCharacterEditorBuildParameters", "MetaHumanCharacterAutoRiggingRequestParams", "MetaHumanCharacterTextureRequestParams"):
    attempt(c, lambda: [n for n in dir(getattr(unreal, c)) if not n.startswith("_")])
lib = attempt("export library", lambda: unreal.MetaHumanCharacterExportBlueprintLibrary)
if lib: say("exports", [n for n in dir(lib) if "export" in n.lower()]); [say("DOC", n, " ".join((getattr(lib, n).__doc__ or "").split())[:600]) for n in dir(lib) if n.startswith("export")]
if sub:
    for n in ("build_meta_human", "can_build_meta_human", "get_rigging_state", "request_texture_sources", "initialize_from_preset", "apply_face_state"):
        if hasattr(sub, n): say("DOC", n, " ".join((getattr(sub, n).__doc__ or "").split())[:600])
people = [a for a in reg.get_all_assets() if str(a.asset_class_path.asset_name) == "MetaHumanCharacter"]
say("people", len(people), [str(a.package_name) for a in people][:80])
for a in [x for x in people if "Trial" not in str(x.package_name)][:2]:
    src = str(a.package_name); name = src.split("/")[-1]; t0 = time.time()
    c = attempt("copy " + name, lambda: unreal.EditorAssetLibrary.duplicate_asset(src, "/Game/People/" + name))
    if not c: continue
    attempt("state " + name, lambda: dict(rig=str(sub.get_rigging_state(c)) if hasattr(sub, "get_rigging_state") else "?", high=getattr(c, "has_high_resolution_textures", "?"), props=[n for n in dir(c) if not n.startswith("_")][:70]))
    attempt("edit " + name, lambda: sub.try_add_object_to_edit(c))
    os.makedirs("/work/out/" + name, exist_ok=True)
    if lib:
        for f in ("export_geometry", "export_dna", "export_dcc"):
            fn = getattr(lib, f, None)
            if fn: attempt("plain " + f, lambda: fn(c))
    def build():
        p = unreal.MetaHumanCharacterEditorBuildParameters()
        for k, v in (("absolute_build_path", "/Game/Built"), ("common_folder_path", "/Game/Built/Common")):
            try: p.set_editor_property(k, v)
            except Exception as e: say("no property", k)
        return sub.build_meta_human(c, p)
    attempt("build " + name, build)
    say("took", name, round(time.time() - t0))
made = [a for a in unreal.EditorAssetLibrary.list_assets("/Game", True)]
say("made", len(made), made[:60])
say("all done")
