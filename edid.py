import struct
import hashlib
import binascii


_edidMinLength = 128


def info2edid(info):
    """extract EDID for given output info"""
    try:
        edid = bytes(info["properties"]["EDID"]["value"]._data["value"])
    except (IndexError, ValueError, KeyError):
        return None
    # a valid EDID has at least a full base block; treat anything else as
    # absent
    return edid if len(edid) >= _edidMinLength else None


_edidDescriptorSlots = ((54, 72), (72, 90), (90, 108), (108, 126))
_edidTextFields = {0xFC: "Name", 0xFE: "Text", 0xFF: "SerTxt"}


def _text_for_field(field):
    for encoding in ("utf-8", "ascii"):
        try:
            decoded = field.decode(encoding)
            text = decoded.split("\n")[0].rstrip().replace(" ", "_")
            # never pass control characters on to the terminal
            return "".join(c if c.isprintable() else "?" for c in text)
        except UnicodeDecodeError:
            pass
    return binascii.hexlify(field).decode("ascii")


def edid2ident(edid):
    """extract identifiers for given EDID"""
    if edid is None or len(edid) < _edidMinLength:
        return None
    identifiers = []
    for slot in _edidDescriptorSlots:
        desc = edid[slot[0]:slot[1]]
        if desc[0:3] == b"\x00\x00\x00" and desc[3] in _edidTextFields:
            identifiers.append(f"{_edidTextFields[desc[3]]}"
                               f":{_text_for_field(desc[5:])}")
    identifiers.append("SerNr:%08x" % (struct.unpack("<I", edid[12:16])[0]))
    identifiers.append(f"Md5:{hashlib.md5(edid).hexdigest()}")

    # sort such that 'Name' is always prioritized:
    return sorted(identifiers,
                  key=lambda x: "\0" if x.startswith("Name:") else
                                "\1" if x.startswith("Text:") else x)


def edid2size(edid):
    """extract physical display size (width, height) in cm, or None"""
    if edid is None or len(edid) < _edidMinLength:
        return None
    width = edid[21]
    height = edid[22]
    if 0 == width:
        return None
    return width, height
