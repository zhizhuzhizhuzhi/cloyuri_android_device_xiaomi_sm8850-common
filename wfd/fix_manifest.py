#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Drop the spurious required .WfdService native library from the SM8850 APK."""

import hashlib
import struct
import sys
import zipfile


# Match the reviewed XML, independent of APK compression and signing. WfdSession
# loads libwfdnative.so via the existing priv-app/lib/arm64 symlink. The name
# .WfdService belongs to the Java service, whose declaration must be preserved.
MANIFEST_SHA256 = "ddb1a838a7af04cc3041a7f824ba0c1b6a4a36879f42e49bf9464e26861ca27f"


def fix_manifest(xml):
    if hashlib.sha256(xml).hexdigest() != MANIFEST_SHA256:
        raise ValueError("Unexpected WfdService manifest. Review the new APK before building.")

    # The pinned binary XML has a UTF-16 string pool followed by XML node chunks.
    pool = 8
    _, header_size, pool_size = struct.unpack_from("<HHI", xml, pool)
    strings = pool + struct.unpack_from("<I", xml, pool + 20)[0]

    def string_at(field):
        index = struct.unpack_from("<I", xml, field)[0]
        offset = struct.unpack_from("<I", xml, pool + header_size + 4 * index)[0]
        start = strings + offset
        length = struct.unpack_from("<H", xml, start)[0]
        return xml[start + 2:start + 2 + 2 * length].decode("utf-16-le")

    pos = pool + pool_size
    while pos < len(xml):
        kind, header, size = struct.unpack_from("<HHI", xml, pos)
        end = pos + size
        if kind == 0x0102 and string_at(pos + header + 4) == "uses-native-library":
            # ResXMLTree_attrExt followed by the android:name attribute.
            attr = pos + header + struct.unpack_from("<H", xml, pos + header + 8)[0]
            close, close_header, close_size = struct.unpack_from("<HHI", xml, end)
            if (string_at(attr + 4) != "name" or string_at(attr + 8) != ".WfdService"
                    or close != 0x0103 or string_at(end + close_header + 4) != "uses-native-library"):
                raise ValueError("Unexpected native library declaration")
            # Leave string IDs, resources, component declarations and DEX files untouched.
            fixed = bytearray(xml[:pos] + xml[end + close_size:])
            struct.pack_into("<I", fixed, 4, len(fixed))
            return fixed
        pos = end
    raise ValueError("Missing WfdService native library declaration")


def main(source, output):
    with zipfile.ZipFile(source) as apk:
        manifest = fix_manifest(apk.read("AndroidManifest.xml"))
        with zipfile.ZipFile(output, "w") as result:
            for entry in apk.infolist():
                name = entry.filename
                if name in ("META-INF/MANIFEST.MF", "META-INF/CERT.SF", "META-INF/CERT.RSA"):
                    continue
                result.writestr(entry, manifest if name == "AndroidManifest.xml" else apk.read(entry))


if __name__ == "__main__":
    main(*sys.argv[1:])
