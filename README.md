# Trail Members

Add direct OpenStreetMap route members to an existing GPX 1.1 file as waypoints. Filter by role to include information boards, stops or other marked nodes. Inspired by [Waymarked Trails #99](https://github.com/waymarkedtrails/waymarked-trails-site/issues/99). Independent, offline command-line tool.

## Try it

Extract the entire ZIP. Use Python 3.11+ with [lxml](https://lxml.de/) 6.x. If needed, run `python -m pip install "lxml>=6,<7"` in your environment. Run these commands in the extracted directory.

```sh
python trail_members.py example.gpx example.osm 42 all.gpx
python trail_members.py example.gpx example.osm 42 boards.gpx --role information
python -B -m unittest -v
```

The first command adds two points, matching expected.gpx. The second adds only the information board. Both preserve the original waypoint, route, track and extension. The nearby nonmember stays out. The bundled example is fictional. Delete the extracted directory to uninstall.

## Your own route

1. Export the track as GPX 1.1. Separately obtain OSM XML containing the corresponding route relation and its direct nodes with coordinates. For a public, reasonably sized route you can save the response from `https://api.openstreetmap.org/api/0.6/relation/ID/full`, replacing ID with the numeric relation ID. Respect [OSM API usage rules](https://operations.osmfoundation.org/policies/api/).
2. Replace both input paths and 42 above. Choose an unused output filename. Repeat `--role` to include multiple exact, case-sensitive roles. Omit it to include all direct nodes, even those with an empty role.
3. Check the output on a map. The tool cannot tell whether your GPX matches the relation. It does not calculate proximity, follow subrelations, add ways or infer missing points. Missing selected nodes or invalid coordinates stop conversion. Use ordinary, trusted XML files that fit in memory.

Duplicate members collapse by node ID. Existing GPX waypoints with a standard OpenStreetMap node link are preserved and skipped, even if their coordinates changed. Unlinked points at the same coordinates can coexist. XML formatting may change. Input files are never overwritten.

## Verification and licensing

Six offline tests cover preservation, filtering, repeat runs, invalid coordinates, missing members and refusal to overwrite. Tested with Python 3.11 and lxml 6.1 on Windows. Additional checks used the [GPX 1.1 schema](https://www.topografix.com/GPX/1/1/gpx.xsd) and [JOSM PT Assistant fixture](https://github.com/JOSM/pt_assistant/blob/master/test/data/route-with-platform-as-way.osm). Relation 3930279 produced five unique stop nodes with matching IDs. The fixture is not bundled. The original issue's route was unavailable for testing.

Code and synthetic examples are MIT licensed. lxml is an external dependency. Real OSM data remains subject to [© OpenStreetMap contributors, ODbL](https://www.openstreetmap.org/copyright). Preserve attribution when sharing. Check existing GPX files for private locations before sharing.

## 中文说明

将 OSM 路线关系中的直接节点补入已有 GPX 1.1，保留原有航点、路线、轨迹和扩展。离线处理，无需上传文件。完整解压后用 Python 3.11 或更新版本运行上方命令，需要 lxml 6.x。删除解压目录即可卸载。

第一条命令会增加两个航点，第二条只添加信息牌。处理真实数据时，用自己的 GPX、包含关系和节点坐标的 OSM XML、数字关系编号替换示例参数，另选新输出文件。可多次指定 --role，大小写必须一致。省略时包含所有直接节点。

只按成员身份筛选，不搜索附近设施，不展开子关系。程序无法核对轨迹和关系是否对应，请自行看图确认。已带标准 OSM 节点链接的航点不会更新，缺少链接的旧点可能重复。分享前检查隐私位置并保留数据署名。
