"""The full take: every preset person rigged and with their own face, then the clothing, then every head of hair. What comes out is sealed before it leaves the machine."""
import unreal, os, time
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
P = "/MetaHumanCharacter/Optional/Presets"
G = "/MetaHumanCharacter/Optional/Grooms"
DONE = set("Ada Aera Aoi Asha Bo Bruce Cameron Lorenzo Zuri Sookja".lower().split())
MODE, BATCH = os.environ.get("MODE", "people"), int(os.environ.get("BATCH", "0"))
names = sorted(a.split(".")[-1] for a in unreal.EditorAssetLibrary.list_assets(P, False) if kind(a) == "MetaHumanCharacter")
say("presets", len(names), names)
start = time.time()

def export_made(root, prefix):
    for a in unreal.EditorAssetLibrary.list_assets(root, True):
        k, rel = kind(a), prefix + a.split(".")[0][len(root):]
        if any(x in rel for x in ("Animated", "Cavity", "Chest")): continue
        o = unreal.load_asset(a)
        if k in ("SkeletalMesh", "StaticMesh"): attempt("fbx " + rel, lambda: out(o, rel, "fbx"))
        elif k == "Texture2D": attempt("picture " + rel, lambda: picture(o, rel))
        elif k == "MaterialInstanceConstant":
            say("  colours", rel, [(str(t.parameter_info.name), [round(x, 3) for x in t.parameter_value.to_tuple()]) for t in o.get_editor_property("vector_parameter_values")])
            say("  numbers", rel, [(str(t.parameter_info.name), round(t.parameter_value, 4)) for t in o.get_editor_property("scalar_parameter_values")])

def person(name):
    short = name.replace("-", "").replace(" ", "")
    c = unreal.EditorAssetLibrary.duplicate_asset(P + "/" + name, "/Game/People/" + short)
    attempt("edit " + name, lambda: sub.try_add_object_to_edit(c))
    r = unreal.MetaHumanCharacterAutoRiggingRequestParams(); r.blocking = True; r.report_progress = False
    attempt("rig " + name, lambda: sub.request_auto_rigging(c, r))
    t = unreal.MetaHumanCharacterTextureRequestParams()
    t.set_editor_property("blocking", True); t.set_editor_property("report_progress", False)
    attempt("textures " + name, lambda: sub.request_texture_sources(c, t))
    for label in ("body_type", "skin_settings", "head_model_settings"):
        try: say(label, name, str(c.get_editor_property(label))[:300])
        except Exception: pass
    p = unreal.MetaHumanGeometryExportParams()
    for n, v in (("body_skeletal_mesh", False), ("full_body_skeletal_mesh", True), ("head_skeletal_mesh", True), ("overwrite_existing_assets", True)): p.set_editor_property(n, v)
    p.set_editor_property("project_path", "/Game/Out/" + short)
    attempt("geometry " + name, lambda: lib.export_geometry(c, p))
    q = unreal.MetaHumanMaterialsExportParams(); q.set_editor_property("project_path", "/Game/Out/" + short + "/Skin")
    attempt("skin " + name, lambda: lib.export_materials(c, q))
    export_made("/Game/Out/" + short, "people/" + short)
    attempt("done with " + name, lambda: sub.remove_object_to_edit(c))
    attempt("clear " + name, lambda: unreal.EditorAssetLibrary.delete_directory("/Game/Out/" + short))
    unreal.SystemLibrary.collect_garbage()

# a few people to a run of the editor: it holds on to memory from each, and one long run was killed at the eighth
left = [n for n in names if n.replace("-", "").replace(" ", "").lower() not in DONE]
mine = left[BATCH * 4:BATCH * 4 + 4] if MODE == "people" else []
say("left", len(left), "this run", mine)
for name in mine:
    say("person", name, int(time.time() - start), "s")
    attempt("person " + name, lambda: person(name))

if MODE == "other":
    # clothing: everything the plugin holds, and whatever meshes and pictures its cloth assets are made from
    seen = set()
    def take(a, prefix):
        package = a.split(".")[0]
        if package in seen or not package.startswith("/MetaHumanCharacter/"): return
        seen.add(package)
        k = kind(package)
        rel = prefix + package[len("/MetaHumanCharacter/"):]
        say("cloth", k, package)
        if k in ("SkeletalMesh", "StaticMesh"): attempt("fbx " + rel, lambda: out(unreal.load_asset(package), rel, "fbx"))
        elif k == "Texture2D": attempt("picture " + rel, lambda: picture(unreal.load_asset(package), rel))
        for d in reg.get_dependencies(package, unreal.AssetRegistryDependencyOptions()) or []: take(str(d), prefix)
    for root in ("/MetaHumanCharacter/Optional/Clothing", "/MetaHumanCharacter/Clothing", "/MetaHumanCharacter/Female", "/MetaHumanCharacter/Male"):
        for a in unreal.EditorAssetLibrary.list_assets(root, True): attempt("take " + a, lambda: take(a, "clothing/"))

    # every head of hair, beard, brow and lash as card meshes
    for a in unreal.EditorAssetLibrary.list_assets(G + "/GroomAssets", True):
        k, rel = kind(a), "hair/" + a.split(".")[0][len(G + "/GroomAssets/"):]
        if any(x in rel for x in ("Helmet", "LOD4", "LOD5", "LOD6", "LOD7")): continue
        if k == "StaticMesh": attempt("card " + rel, lambda: out(unreal.load_asset(a), rel, "fbx"))
        elif k == "Texture2D": attempt("picture " + rel, lambda: picture(unreal.load_asset(a), rel))
    b = unreal.load_asset(G + "/Bindings/Hair/Hair_S_Pixie_Binding")
    for n in ("source_skeletal_mesh", "target_skeletal_mesh"):
        m = attempt("binding " + n, lambda: b.get_editor_property(n))
        if isinstance(m, unreal.SkeletalMesh): attempt("fbx binding " + n, lambda: out(m, "hair/" + n, "fbx"))
total = 0
for d, _, fs in os.walk(OUT):
    for f in fs: total += os.path.getsize(os.path.join(d, f))
say("files total MB", total >> 20)
say("all done")
