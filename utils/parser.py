import xml.etree.ElementTree as ET
from collections import defaultdict

def get_namespace(tag):
    if tag.startswith("{"):
        return tag[1:].split("}")[0]
    return ""

def local_name(elem):
    return elem.tag.split("}")[-1]

def parse_xpdl(file_path):
    tree = ET.parse(file_path)
    root = tree.getroot()

    ns_uri = get_namespace(root.tag)
    ns = {"xpdl": ns_uri}

    counts = defaultdict(int)

    # EVENTS
    for event in root.findall(".//xpdl:Event", ns):
        trigger = (event.get("Trigger") or "").lower()
        name = local_name(event).lower()

        if "start" in trigger or name.startswith("start"):
            counts["Start_Events"] += 1
        elif "end" in trigger or name.startswith("end"):
            counts["End_Events"] += 1
        else:
            counts["Intermediate_Events"] += 1

    counts["Total_Events"] = (
        counts["Start_Events"] +
        counts["Intermediate_Events"] +
        counts["End_Events"]
    )

    # ACTIVITIES
    for act in root.findall(".//xpdl:Activity", ns):
        counts["Activities"] += 1

        act_type = (act.get("ActivityType") or "").lower()
        if "subprocess" in act_type or "subflow" in act_type:
            counts["Subprocess_Tasks"] += 1
            continue

        impl = act.find(".//xpdl:Implementation", ns)
        if impl is not None and len(impl) > 0:
            tag = local_name(impl[0]).lower()

            if "usertask" in tag:
                counts["User_Tasks"] += 1
            elif "servicetask" in tag:
                counts["Service_Tasks"] += 1
            elif "scripttask" in tag:
                counts["Script_Tasks"] += 1
            elif "manualtask" in tag:
                counts["Manual_Tasks"] += 1
            elif "sendtask" in tag:
                counts["Send_Tasks"] += 1
            elif "receivetask" in tag:
                counts["Receive_Tasks"] += 1
            elif "businessruletask" in tag:
                counts["BusinessRule_Tasks"] += 1
            else:
                counts["Unspecified_Tasks"] += 1
        else:
            counts["Unspecified_Tasks"] += 1

    # GATEWAYS
    for gw in root.findall(".//xpdl:Route", ns):
        gtype = (gw.get("GatewayType") or "").upper()

        if gtype == "XOR":
            counts["XOR_Gateways"] += 1
        elif gtype == "AND":
            counts["AND_Gateways"] += 1
        elif gtype == "OR":
            counts["OR_Gateways"] += 1
        else:
            counts["Other_Gateways"] += 1

        counts["Total_Gateways"] += 1

    # SWIMLANES
    counts["Pools"] = len(root.findall(".//xpdl:Pool", ns))
    counts["Lanes"] = len(root.findall(".//xpdl:Lane", ns))
    counts["Total_Swimlanes"] = counts["Pools"] + counts["Lanes"]

    # CONNECTING OBJECTS
    counts["Sequence_Flows"] = len(root.findall(".//xpdl:Transition", ns))
    counts["Message_Flows"] = len(root.findall(".//xpdl:MessageFlow", ns))
    counts["Associations"] = len(root.findall(".//xpdl:Association", ns))
    counts["Total_Connecting_Objects"] = (
        counts["Sequence_Flows"] +
        counts["Message_Flows"] +
        counts["Associations"]
    )

    return counts, {}
