"""Third look: take presets out as models with no sign-in, mix two people into a new one, then see where the sign-in wall stands."""
import unreal, os, time
def say(*a): unreal.log("PROBE " + " ".join(str(x) for x in a))
def attempt(name, f):
    try: r = f(); say("OK", name, "->", str(r)[:500]); return r
    except Exception as e: say("NO", name, "->", repr(e)[:400])
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
lib = unreal.MetaHumanCharacterExportBlueprintLibrary
unreal.AssetRegistryHelpers.get_asset_registry().search_all_assets(True)
for c in ("MetaHumanGeometryExportParams", "MetaHumanDCCExportParams", "MetaHumanDNAExportParams", "MetaHumanMaterialsExportParams"):
    attempt(c, lambda: " ".join((getattr(unreal, c).__doc__ or "").split())[:1500])
def fill(p, want):
    for n in dir(p):
        for k, v in want.items():
            if n.startswith(k) and not callable(getattr(p, n)): attempt("set " + n, lambda: p.set_editor_property(n, v))
    return p
for name in ("Lorenzo", "Zuri", "Sook-ja"):
    c = unreal.EditorAssetLibrary.duplicate_asset("/MetaHumanCharacter/Optional/Presets/" + name, "/Game/People/" + name.replace("-", ""))
    attempt("edit " + name, lambda: sub.try_add_object_to_edit(c))
    attempt("can build " + name, lambda: sub.can_build_meta_human(c, True))
    p = unreal.MetaHumanGeometryExportParams()
    say("fields", [n for n in dir(p) if not n.startswith("_")])
    for n in dir(p):
        try: v = p.get_editor_property(n)
        except Exception: continue
        if isinstance(v, bool): p.set_editor_property(n, True)
        elif isinstance(v, str) and "path" in n: p.set_editor_property(n, "/Game/Out/" + name.replace("-", ""))
        say("field", n, type(v).__name__, v)
    attempt("geometry " + name, lambda: lib.export_geometry(c, p))
made = [a for a in unreal.EditorAssetLibrary.list_assets("/Game/Out", True)]
say("made", len(made), made[:60])
os.makedirs("/work/out", exist_ok=True)
for a in made:
    m = unreal.load_asset(a)
    if not isinstance(m, unreal.SkeletalMesh): continue
    sm = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
    attempt("size " + m.get_name(), lambda: [(l, sm.get_num_verts(m, l)) for l in range(sm.get_lod_count(m))])
    t = unreal.AssetExportTask(); t.object = m; t.filename = "/work/out/" + m.get_name() + "_" + str(len(os.listdir("/work/out"))) + ".fbx"; t.automated = True; t.prompt = False; t.replace_identical = True
    attempt("fbx " + m.get_name(), lambda: unreal.Exporter.run_asset_export_task(t))
for f in sorted(os.listdir("/work/out")): say("file", f, os.path.getsize("/work/out/" + f))
say("now the sign-in wall")
r = unreal.MetaHumanCharacterAutoRiggingRequestParams(); r.blocking = True; r.report_progress = False
attempt("rig request", lambda: sub.request_auto_rigging(c, r))
say("can build after", sub.can_build_meta_human(c, True))
say("all done")
