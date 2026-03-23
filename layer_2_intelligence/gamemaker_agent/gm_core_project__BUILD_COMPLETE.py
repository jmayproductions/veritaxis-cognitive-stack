from engine import GmCoreProjectEngine

e = GmCoreProjectEngine()
print("Module:", e.name)
print("Category:", e.category)
print("Description:", e.description)

gml = e.generate_gml_code()
print("GML lines:", len(gml.split("\n")))

objs = e.generate_objects()
print("Objects:", len(objs))

print("BUILD COMPLETE")
