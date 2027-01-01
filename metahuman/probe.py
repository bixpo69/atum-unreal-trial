"""Sixth look: take three people, their skin and a few hairstyles out as plain files. What comes out is sealed before it leaves the machine."""
import unreal, os
def say(*a): unreal.log("PROBE " + " ".join(str(x) for x in a))
def attempt(name, f):
    try: r = f(); say("OK", name, "->", str(r)[:400]); return r
    except Exception as e: say("NO", name, "->", repr(e)[:400])
OUT = "/work/out"
os.makedirs(OUT, exist_ok=True)
sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
lib = unreal.MetaHumanCharacterExportBlueprintLibrary
reg = unreal.AssetRegistryHelpers.get_asset_registry()
reg.search_all_assets(True)
def kind(p): return str(unreal.EditorAssetLibrary.find_asset_data(p).asset_class_path.asset_name)
def out(obj, rel, ext):
    f = f"{OUT}/{rel}.{ext}"
    os.makedirs(os.path.dirname(f), exist_ok=True)
    t = unreal.AssetExportTask(); t.object = obj; t.filename = f; t.automated = True; t.prompt = False; t.replace_identical = True
    if ext == "fbx":
        o = unreal.FbxExportOption(); o.level_of_detail = True; o.collision = False; o.vertex_color = True; t.options = o
    ok = unreal.Exporter.run_asset_export_task(t)
    return ok and os.path.exists(f)
def picture(obj, rel):
    for ext in ("png", "tga", "exr"):
        try:
            if out(obj, rel, ext): return ext
        except Exception: pass
say("character calls", [n for n in dir(sub) if not n.startswith("_")])
say("export calls", [n for n in dir(lib) if not n.startswith("_")])
for name in ("Lorenzo", "Zuri", "Sook-ja"):
    short = name.replace("-", "")
    c = unreal.EditorAssetLibrary.duplicate_asset("/MetaHumanCharacter/Optional/Presets/" + name, "/Game/People/" + short)
    attempt("edit " + name, lambda: sub.try_add_object_to_edit(c))
    def props(label):
        for n in dir(c):
            if n.startswith("_") or callable(getattr(c, n, None)): continue
            try: val = c.get_editor_property(n)
            except Exception: continue
            if label: say(label, n, type(val).__name__, str(val)[:260])
            if isinstance(val, unreal.Map):
                for k, t in val.items():
                    if isinstance(t, unreal.Texture2D): yield n, str(k).split(".")[-1].split(":")[0].strip("<> "), t
    for n, k, t in list(props("before" if name == "Lorenzo" else "")):
        attempt(f"map {n} {k} {t.blueprint_get_size_x()} {t.get_path_name()}", lambda: picture(t, f"people/{short}/map_{n}_{k}"))
    p = unreal.MetaHumanGeometryExportParams()
    for n in ("body_skeletal_mesh", "full_body_skeletal_mesh", "head_skeletal_mesh", "overwrite_existing_assets"): p.set_editor_property(n, True)
    p.set_editor_property("project_path", "/Game/Out/" + short)
    attempt("geometry " + name, lambda: lib.export_geometry(c, p))
    q = unreal.MetaHumanMaterialsExportParams(); q.set_editor_property("project_path", "/Game/Out/" + short + "/Skin")
    if name == "Lorenzo": say("how", " ".join((lib.export_materials.__doc__ or "").split())[:900])
    attempt("skin " + name, lambda: lib.export_materials(c, q))
    say("anywhere", [a for a in unreal.EditorAssetLibrary.list_assets("/Game", True) if "/Out/" not in a or "Skin" in a][:40])
    try: say("skin settings", str(c.get_editor_property("skin_settings"))[:1500])
    except Exception as e: say(repr(e))
for a in unreal.EditorAssetLibrary.list_assets("/Game/Out", True):
    k, rel = kind(a), "people/" + a.split(".")[0][len("/Game/Out/"):]
    o = unreal.load_asset(a)
    say("made", k, rel, (o.blueprint_get_size_x(), o.blueprint_get_size_y()) if k == "Texture2D" else "")
    if k == "SkeletalMesh": attempt("fbx " + rel, lambda: out(o, rel, "fbx"))
    elif k == "Texture2D": attempt("picture " + rel, lambda: picture(o, rel))
    elif k == "MaterialInstanceConstant":
        mel = unreal.MaterialEditingLibrary
        say("  parent", o.get_editor_property("parent").get_path_name())
        say("  pictures", [(str(t.parameter_info.name), t.parameter_value.get_path_name() if t.parameter_value else None) for t in o.get_editor_property("texture_parameter_values")])
        say("  numbers", [(str(t.parameter_info.name), round(t.parameter_value, 4)) for t in o.get_editor_property("scalar_parameter_values")])
        say("  colours", [(str(t.parameter_info.name), [round(x, 3) for x in t.parameter_value.to_tuple()]) for t in o.get_editor_property("vector_parameter_values")])
G = "/MetaHumanCharacter/Optional/Grooms/GroomAssets"
for style in ("Hair/Hair_S_Pixie", "Hair/Hair_L_AfroCurly", "Hair/Hair_M_BobBangs", "Eyebrows/Eyebrows_M_Natural", "Eyelashes/Eyelashes_L_Curl", "Beards/Beard_M_Curly"):
    found = unreal.EditorAssetLibrary.list_assets(G + "/" + style, True)
    say("style", style, len(found))
    for a in found:
        k, rel = kind(a), "hair/" + a.split(".")[0][len(G) + 1:]
        o = unreal.load_asset(a)
        if k == "StaticMesh": attempt("card " + rel + " " + str(o.get_num_vertices(0) if hasattr(o, "get_num_vertices") else ""), lambda: out(o, rel, "fbx"))
        elif k == "Texture2D": attempt(f"picture {rel} {o.blueprint_get_size_x()} {o.get_editor_property('compression_settings')}", lambda: picture(o, rel))
        elif k == "GroomAsset": attempt("groups", lambda: [(str(g.get_editor_property("group_name")) if hasattr(g, "group_name") else str(g)[:200]) for g in o.get_editor_property("hair_groups_info")])
for a in list(unreal.EditorAssetLibrary.list_assets("/MetaHumanCharacter/Optional/BodyTextures", True)) + list(unreal.EditorAssetLibrary.list_assets("/MetaHumanCharacter/Lookdev_UHM", True)):
    if kind(a) == "Texture2D": say("body picture", a.split(".")[0], unreal.load_asset(a).blueprint_get_size_x())
b = unreal.load_asset("/MetaHumanCharacter/Optional/Grooms/Bindings/Hair/Hair_S_Pixie_Binding")
for n in ("source_skeletal_mesh", "target_skeletal_mesh", "groom"):
    m = attempt("binding " + n, lambda: b.get_editor_property(n))
    if isinstance(m, unreal.SkeletalMesh): attempt("fbx binding " + n, lambda: out(m, "hair/" + n, "fbx"))
total = 0
for d, _, fs in os.walk(OUT):
    for f in fs: total += os.path.getsize(os.path.join(d, f))
say("files total MB", total >> 20)
say("all done")
