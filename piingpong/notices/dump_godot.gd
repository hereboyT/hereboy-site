extends SceneTree
## Writes the licence notices built into this copy of Godot, for piingpong/build.py:
##   godot --headless --script piingpong/notices/dump_godot.gd -- "$PWD/piingpong/notices/godot.json"

func _init() -> void:
	var f := FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.WRITE)
	var parts: Array = []
	for c: Dictionary in Engine.get_copyright_info():
		for p: Dictionary in c.parts:
			parts.append({"name": c.name, "copyright": p.copyright, "license": p.license})
	f.store_string(JSON.stringify({"version": Engine.get_version_info().string, "license": Engine.get_license_text(),
		"components": parts, "licenses": Engine.get_license_info()}, " ", false))
	f.close()
	quit()
