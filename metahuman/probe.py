"""Fourth look: what hair and clothing are made of, and whether hair cards (meshes and pictures a phone can draw) are in there.
Names and counts only; nothing of Epic's leaves the machine."""
import unreal, collections
def say(*a): unreal.log("PROBE " + " ".join(str(x) for x in a))
reg = unreal.AssetRegistryHelpers.get_asset_registry()
reg.search_all_assets(True)
assets = reg.get_assets_by_path("/MetaHumanCharacter", recursive=True)
say("assets", len(assets))
kinds = collections.Counter(str(a.asset_class_path.asset_name) for a in assets)
for k, n in kinds.most_common(40): say("kind", k, n)
folders = collections.defaultdict(list)
for a in assets:
    path = str(a.package_name)
    low = path.lower()
    if any(w in low for w in ("groom", "hair", "beard", "brow", "lash", "wardrobe", "outfit", "cloth", "garment")):
        folders[path.rsplit("/", 1)[0]].append((str(a.asset_name), str(a.asset_class_path.asset_name)))
say("hair and clothing folders", len(folders))
for f in sorted(folders)[:60]:
    c = collections.Counter(k for _, k in folders[f])
    say("folder", f, dict(c))
hair = [f for f in sorted(folders) if "hair" in f.lower() and any(k == "GroomAsset" for _, k in folders[f])]
for f in hair[:2]:
    for n, k in folders[f]: say("  in", f.rsplit("/", 1)[-1], n, k)
    for n, k in folders[f]:
        if k == "StaticMesh":
            m = unreal.load_asset(f + "/" + n)
            say("  card", n, "verts", [m.get_num_vertices(l) for l in range(m.get_num_lods())] if hasattr(m, "get_num_vertices") else m.get_num_lods())
worn = [str(a.package_name) for a in assets if str(a.asset_class_path.asset_name) == "MetaHumanWardrobeItem"]
say("wardrobe items", len(worn))
for p in worn[:100]: say("item", p)
for p in worn[:1] + [w for w in worn if "outfit" in w.lower() or "cloth" in w.lower()][:2]:
    for d in reg.get_dependencies(p, unreal.AssetRegistryDependencyOptions()) or []:
        say("  needs", p.rsplit("/", 1)[-1], d)
say("all done")
