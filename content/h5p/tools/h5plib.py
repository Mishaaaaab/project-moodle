"""Small H5P package builder.

Content parameters are written by hand (only the fields we care about) and then
completed with the defaults from each library's semantics.json, following the
same rules as the H5P editor:
  * a group with exactly one field is stored as that field's value (flattened),
  * sub-content is {"library": "Name x.y", "params": {...}, "subContentId", "metadata"},
  * sub-content versions are taken from the parent's semantics options.

Library definitions come from content/h5p/semantics/*.json (GitHub sources), or
from libs.json exported from Moodle (scripts/export_h5p_libs.php) so that the
versions match exactly what the site has installed.
"""
import copy
import glob
import json
import os
import struct
import uuid
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
H5P_DIR = os.path.dirname(HERE)

CREDIT_AUTHORS = [
    {"name": "Prof. Dr. Dukagjin Leka", "role": "Author"},
    {"name": "Dr. Sc. Berat Dermaku", "role": "Author"},
]
CREDIT_TEXT = (
    "Content: Module 3 package 'Digital Transformation and Global Governance', GDTD-501, "
    "Prof. Dr. Dukagjin Leka and Dr. Sc. Berat Dermaku, Public University \"Kadri Zeka\" (UKZ), "
    "AGILE project (Twin Green & Digital Transition). H5P adaptation built with LLM assistance "
    "(Claude) and checked against the package. Licence of the package: to be confirmed with the lecturer."
)


class Libraries:
    def __init__(self):
        self.libs = {}  # machineName -> {"major","minor","semantics"}
        libs_json = os.path.join(H5P_DIR, "libs.json")
        if os.path.exists(libs_json):
            with open(libs_json, encoding="utf-8") as f:
                for lib in json.load(f):
                    self._add(lib["machineName"], lib["majorVersion"], lib["minorVersion"], lib.get("semantics"))
            self.source = "libs.json (exported from Moodle)"
        else:
            for lj in glob.glob(os.path.join(H5P_DIR, "semantics", "*.library.json")):
                with open(lj, encoding="utf-8") as f:
                    info = json.load(f)
                sem_path = lj.replace(".library.json", ".semantics.json")
                sem = None
                if os.path.exists(sem_path):
                    with open(sem_path, encoding="utf-8") as f:
                        sem = json.load(f)
                self._add(info["machineName"], info["majorVersion"], info["minorVersion"], sem)
            self.source = "semantics/ (GitHub sources)"

    def _add(self, name, major, minor, sem):
        if isinstance(sem, str):
            sem = json.loads(sem) if sem.strip() else None
        old = self.libs.get(name)
        if old is None or (major, minor) > (old["major"], old["minor"]):
            self.libs[name] = {"major": int(major), "minor": int(minor), "semantics": sem}

    def version(self, name):
        lib = self.libs[name]
        return f"{name} {lib['major']}.{lib['minor']}"

    def semantics(self, name):
        lib = self.libs.get(name)
        return lib["semantics"] if lib else None


class Builder:
    def __init__(self, libs):
        self.libs = libs
        self.used = set()

    # ---- defaults / filling -------------------------------------------------
    def fill_fields(self, fields, value):
        """Fill a dict of values for a list of semantic fields."""
        out = {}
        value = value or {}
        for field in fields:
            name = field.get("name")
            if name in value:
                out[name] = self.fill_field(field, value[name])
            else:
                d = self.default_for(field)
                if d is not None:
                    out[name] = d
        # keep extra keys we set explicitly (e.g. subContentId) untouched
        for k, v in value.items():
            if k not in out:
                out[k] = v
        return out

    def is_flat_group(self, field):
        return field.get("type") == "group" and len(field.get("fields", [])) == 1 and not field.get("isSubContent")

    def fill_field(self, field, value):
        t = field.get("type")
        if t == "group":
            if self.is_flat_group(field):
                return self.fill_field(field["fields"][0], value)
            return self.fill_fields(field.get("fields", []), value)
        if t == "list":
            return [self.fill_field(field["field"], item) for item in (value or [])]
        if t == "library":
            return self.fill_library(field, value)
        return value

    def default_for(self, field):
        t = field.get("type")
        if t == "group":
            if self.is_flat_group(field):
                return self.default_for(field["fields"][0])
            return self.fill_fields(field.get("fields", []), {})
        if t == "list":
            d = field.get("default")
            return copy.deepcopy(d) if d is not None else []
        if t == "library":
            return None
        if "default" in field and field["default"] is not None:
            return copy.deepcopy(field["default"])
        return None

    def fill_library(self, field, value):
        if value is None:
            return None
        name = value["library"].split(" ")[0]
        # version from the parent's semantics options when available
        options = [o for o in field.get("options", []) if o.split(" ")[0] == name]
        lib_string = options[0] if options else self.libs.version(name)
        self.used.add(lib_string)
        params = value.get("params", {})
        sem = self.libs.semantics(name)
        if sem is not None:
            params = self.fill_fields(sem, params)
        meta = {"contentType": name.replace("H5P.", ""), "license": "U", "title": value.get("title", "Untitled")}
        meta.update(value.get("metadata", {}))
        return {
            "library": lib_string,
            "params": params,
            "subContentId": value.get("subContentId", str(uuid.uuid4())),
            "metadata": meta,
        }

    def build_params(self, main, params):
        self.used.add(self.libs.version(main))
        sem = self.libs.semantics(main)
        if sem is None:
            raise RuntimeError(f"No semantics for {main}")
        return self.fill_fields(sem, params)


# ---- helpers for writing content --------------------------------------------
def sub(library, params, title="Untitled"):
    return {"library": library, "params": params, "title": title}


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    w, h = struct.unpack(">II", head[16:24])
    return w, h


class Package:
    """Collects files for one .h5p and writes it."""

    def __init__(self, title, main_library, embed="iframe"):
        self.title = title
        self.main = main_library
        self.embed = embed
        self.files = {}  # path inside content/ -> local file

    def image(self, local_path, alt_name=None):
        name = alt_name or os.path.basename(local_path)
        rel = f"images/{name}"
        self.files[rel] = local_path
        w, h = png_size(local_path) if local_path.lower().endswith(".png") else (None, None)
        img = {"path": rel, "mime": "image/png" if rel.endswith(".png") else "image/jpeg",
               "copyright": {"license": "U"}}
        if w:
            img["width"], img["height"] = w, h
        return img

    def file(self, local_path, folder, mime):
        rel = f"{folder}/{os.path.basename(local_path)}"
        self.files[rel] = local_path
        return {"path": rel, "mime": mime, "copyright": {"license": "U"}}

    def write(self, out_path, libs, params, used, extra_title=None):
        deps = []
        for s in sorted(used):
            name, ver = s.split(" ")
            major, minor = ver.split(".")
            deps.append({"machineName": name, "majorVersion": int(major), "minorVersion": int(minor)})
        main_name = self.main
        h5p_json = {
            "title": self.title,
            "language": "en",
            "mainLibrary": main_name,
            "embedTypes": [self.embed],
            "license": "U",
            "authors": CREDIT_AUTHORS,
            "authorComments": CREDIT_TEXT,
            "extraTitle": extra_title or self.title,
            "defaultLanguage": "en",
            "preloadedDependencies": deps,
        }
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("h5p.json", json.dumps(h5p_json, ensure_ascii=False, indent=1))
            z.writestr("content/content.json", json.dumps(params, ensure_ascii=False))
            for rel, local in sorted(self.files.items()):
                z.write(local, f"content/{rel}")
        return h5p_json
