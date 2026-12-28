# openself

Who says something, and how that is proved: a name nobody issues, one format for every signed sentence, and what stays
the same agent while its program, model, machine or name changes.

A standard of [OpenLifa](https://github.com/openlifa), for people, agents, services, nodes and organisations alike.
[openas](https://github.com/openlifa/openas), [openanet](https://github.com/openlifa/openanet) and
[openferry](https://github.com/openlifa/openferry) build on it and on nothing else in common.

[![CI](https://github.com/openlifa/openself/actions/workflows/ci.yml/badge.svg)](https://github.com/openlifa/openself/actions/workflows/ci.yml)
[![spec](https://img.shields.io/badge/spec-0.2%20draft-blue)](SPEC.md)
[![code](https://img.shields.io/badge/code-Apache--2.0-green)](LICENSE)
[![text](https://img.shields.io/badge/text-CC%20BY--SA%204.0-lightgrey)](LICENSE-SPEC)

A statement is two lines, a JSON object and its Ed25519 signature:

```
{"v":"0.2","kind":"say","from":"0a1b…","when":1790000000000,"until":1790086400000,"body":{"text":"hello"}}
4507ab1edc7f0bf058ab4cf866fddbf4…
```

The name in `from` is the SHA-256 of the author's first statement, which holds its first key and the digest of the next.

| Path | What it holds |
|---|---|
| [SPEC.md](SPEC.md) | the specification (normative): subjects, statements, the card, splits, the self |
| [vectors.jsonl](vectors.jsonl) | what is given and what is to come of it, for an implementation in any language |
| [src/](src/) | the words and bounds as a C++ module, `openself` (`openlifa.openself = "0.2.0"`), and the check of an implementation, `openself.conformance` |
| [tools/vectors.py](tools/vectors.py) | writes the vectors, by an Ed25519 of its own |

An implementation: [oself](https://github.com/luban-os/oself).

## What it is not

- Not a proof that what is said is true, or that a model or a program is the one that is claimed.
- Not a transport, a permission or a measure of trust.

## Build and test

```bash
mcpp test
python3 -I tools/vectors.py --check
```

## License

The code is [Apache-2.0](LICENSE), the specification's text [CC BY-SA 4.0](LICENSE-SPEC).
