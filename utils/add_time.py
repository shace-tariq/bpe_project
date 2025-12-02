import xml.etree.ElementTree as ET
import random

def get_namespace(tag):
    if tag.startswith("{"):
        return tag[1:].split("}")[0]
    return ""

def addActivityTime(xpdl_in, xpdl_out):
    tree = ET.parse(xpdl_in)
    root = tree.getroot()

    ns = {"xpdl": get_namespace(root.tag)}

    count = 0
    for act in root.findall(".//xpdl:Activity", ns):
        duration = random.randint(5, 15)
        act.set("Duration", str(duration))
        count += 1

    tree.write(xpdl_out, encoding="utf-8", xml_declaration=True)
    return count
