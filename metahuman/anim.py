"""Every animation the MetaHuman plugin holds, out as FBX. Needs no sign-in: nothing here goes to Epic's cloud."""
import unreal, os
def say(*a): unreal.log("PROBE " + " ".join(str(x) for x in a))
OUT = "/work/out"
os.makedirs(OUT, exist_ok=True)
reg = unreal.AssetRegistryHelpers.get_asset_registry()
reg.search_all_assets(True)
done = 0
for a in unreal.EditorAssetLibrary.list_assets("/MetaHumanCharacter", True):
    package = a.split(".")[0]
    if str(unreal.EditorAssetLibrary.find_asset_data(package).asset_class_path.asset_name) != "AnimSequence": continue
    try:
        o = unreal.load_asset(package)
        f = OUT + "/anim/" + package[len("/MetaHumanCharacter/"):] + ".fbx"
        os.makedirs(os.path.dirname(f), exist_ok=True)
        t = unreal.AssetExportTask(); t.object = o; t.filename = f; t.automated = True; t.prompt = False; t.replace_identical = True
        x = unreal.FbxExportOption(); x.level_of_detail = False; x.collision = False; x.export_preview_mesh = False; t.options = x
        ok = unreal.Exporter.run_asset_export_task(t) and os.path.exists(f)
        done += ok
        say("anim", ok, package, round(o.get_play_length(), 2), os.path.getsize(f) if ok else 0)
    except Exception as e: say("NO", package, repr(e)[:300])
say("animations out", done)
say("all done")
