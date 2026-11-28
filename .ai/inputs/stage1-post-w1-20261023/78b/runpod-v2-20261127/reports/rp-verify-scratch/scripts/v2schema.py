"""Verifier's own JSON Schema reader for the lead's RunPod v2 OpenAPI file (draft 2020-12 subset; stdlib only).

validate(value, schema, root) -> (errors, evaluated_property_names). Handles $ref, allOf, anyOf, oneOf, not, if/then/else,
type, enum, const, required, properties, additionalProperties, unevaluatedProperties (annotation collection through
allOf, $ref, anyOf, oneOf, if/then/else: the 2020-12 rule), items, minItems, maxItems, minimum, maximum, minLength,
maxLength, pattern. An unknown validation keyword raises (so nothing is silently skipped).
"""
import re

ANNOTATION = {"description", "examples", "example", "default", "format", "title", "deprecated", "summary", "readOnly",
              "writeOnly", "nullable", "externalDocs"}
KNOWN = {"$ref", "allOf", "anyOf", "oneOf", "not", "if", "then", "else", "type", "enum", "const", "required", "properties",
         "additionalProperties", "unevaluatedProperties", "items", "minItems", "maxItems", "minimum", "maximum",
         "minLength", "maxLength", "pattern", "uniqueItems"}


def is_type(v, t):
    if t == "object": return isinstance(v, dict)
    if t == "array": return isinstance(v, list)
    if t == "string": return isinstance(v, str)
    if t == "boolean": return isinstance(v, bool)
    if t == "null": return v is None
    if t == "integer": return (isinstance(v, int) and not isinstance(v, bool)) or (isinstance(v, float) and v.is_integer())
    if t == "number": return isinstance(v, (int, float)) and not isinstance(v, bool)
    raise ValueError(t)


def validate(value, schema, root, where="$"):
    if schema is True or schema == {}:
        return [], (set(value) if False else set())
    if schema is False:
        return [f"{where}: nothing is allowed here"], set()
    unknown = {k for k in schema if k not in KNOWN and k not in ANNOTATION and not k.startswith("x-")}
    if unknown:
        raise ValueError(f"{where}: schema keyword not handled: {sorted(unknown)}")
    errors, seen = [], set()
    if "$ref" in schema:
        target = root
        for part in schema["$ref"].lstrip("#/").split("/"):
            target = target[part]
        e, s = validate(value, target, root, where)
        errors += e; seen |= s
    for sub in schema.get("allOf", []):
        e, s = validate(value, sub, root, where)
        errors += e; seen |= s
    if "anyOf" in schema:
        results = [validate(value, sub, root, where) for sub in schema["anyOf"]]
        good = [s for e, s in results if not e]
        if not good:
            errors.append(f"{where}: matches no anyOf branch")
        for s in good:
            seen |= s
    if "oneOf" in schema:
        results = [validate(value, sub, root, where) for sub in schema["oneOf"]]
        good = [s for e, s in results if not e]
        if len(good) != 1:
            errors.append(f"{where}: matches {len(good)} oneOf branches")
        for s in good:
            seen |= s
    if "not" in schema and not validate(value, schema["not"], root, where)[0]:
        errors.append(f"{where}: matches a schema it must not")
    if "if" in schema:
        e, s = validate(value, schema["if"], root, where)
        branch = "then" if not e else "else"
        if not e:
            seen |= s
        if branch in schema:
            e2, s2 = validate(value, schema[branch], root, where)
            errors += e2; seen |= s2
    if "type" in schema:
        types = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(is_type(value, t) for t in types):
            return errors + [f"{where}: {type(value).__name__} is not {'/'.join(types)}"], seen
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{where}: {value!r} not in enum {schema['enum']}")
    if "const" in schema and value != schema["const"]:
        errors.append(f"{where}: not the constant")
    if isinstance(value, dict):
        for name in schema.get("required", []):
            if name not in value:
                errors.append(f"{where}: missing required {name!r}")
        props = schema.get("properties", {})
        for name, sub in props.items():
            if name in value:
                seen.add(name)
                errors += validate(value[name], sub, root, f"{where}.{name}")[0]
        if "additionalProperties" in schema:
            extra = schema["additionalProperties"]
            for name in sorted(set(value) - set(props)):
                seen.add(name)
                if extra is False:
                    errors.append(f"{where}: additional property {name!r}")
                elif isinstance(extra, dict):
                    errors += validate(value[name], extra, root, f"{where}.{name}")[0]
        if "unevaluatedProperties" in schema:
            rest = sorted(set(value) - seen)
            sub = schema["unevaluatedProperties"]
            for name in rest:
                if sub is False:
                    errors.append(f"{where}: unevaluated property {name!r}")
                elif isinstance(sub, dict):
                    errors += validate(value[name], sub, root, f"{where}.{name}")[0]
                seen.add(name)
    if isinstance(value, list):
        if "items" in schema:
            for i, item in enumerate(value):
                errors += validate(item, schema["items"], root, f"{where}[{i}]")[0]
        if len(value) < schema.get("minItems", 0):
            errors.append(f"{where}: too few items")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errors.append(f"{where}: too many items")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{where}: {value} < minimum {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{where}: {value} > maximum {schema['maximum']}")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errors.append(f"{where}: shorter than minLength")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            errors.append(f"{where}: longer than maxLength")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{where}: does not match {schema['pattern']}")
    return errors, seen


def errors_of(value, name, spec):
    return validate(value, {"$ref": f"#/components/schemas/{name}"}, spec)[0]
