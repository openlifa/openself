#!/usr/bin/env python3
"""tools/vectors.py [--check]: writes the vectors of openself's conformance (SPEC.md §8) into vectors.jsonl, for any
language, and into src/vectors.cppm, for `openself.conformance`; --check: says whether both are what this writes.

Shares no code with an implementation: Ed25519 is written here from RFC 8032 §6, for clarity and not for keeping secrets.
"""
import hashlib, json, pathlib, sys

P = 2**255 - 19
Q = 2**252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, P - 2, P) % P
I = pow(2, (P - 1) // 4, P)


def add(a, b):
    x = (a[1] - a[0]) * (b[1] - b[0]) % P
    y = (a[1] + a[0]) * (b[1] + b[0]) % P
    z = 2 * a[3] * b[3] * D % P
    t = 2 * a[2] * b[2] % P
    e, f, g, h = y - x, t - z, t + z, y + x
    return e * f % P, g * h % P, f * g % P, e * h % P


def times(n, point):
    out = (0, 1, 1, 0)
    while n:
        if n & 1:
            out = add(out, point)
        point = add(point, point)
        n >>= 1
    return out


def x_of(y):
    xx = (y * y - 1) * pow(D * y * y + 1, P - 2, P) % P
    x = pow(xx, (P + 3) // 8, P)
    if (x * x - xx) % P:
        x = x * I % P
    return P - x if x & 1 else x


BY = 4 * pow(5, P - 2, P) % P
B = (x_of(BY), BY, 1, x_of(BY) * BY % P)


def packed(point):
    z = pow(point[2], P - 2, P)
    x, y = point[0] * z % P, point[1] * z % P
    return (y | (x & 1) << 255).to_bytes(32, 'little')


def halves(seed):
    h = hashlib.sha512(seed).digest()
    a = int.from_bytes(h[:32], 'little')
    return (a & (1 << 254) - 8) | 1 << 254, h[32:]


def public(seed):
    return packed(times(halves(seed)[0], B))


def signature(seed, text):
    a, prefix = halves(seed)
    key = packed(times(a, B))
    r = int.from_bytes(hashlib.sha512(prefix + text).digest(), 'little') % Q
    point = packed(times(r, B))
    h = int.from_bytes(hashlib.sha512(point + key + text).digest(), 'little') % Q
    return point + ((r + h * a) % Q).to_bytes(32, 'little')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def seed(name):
    return hashlib.sha256(b'openself vectors: ' + name.encode()).digest()


def key(name):
    return public(seed(name)).hex()


def promised(name):
    return digest(public(seed(name)))


def line(**members):
    return json.dumps(members, ensure_ascii=False, separators=(',', ':'))


def signed(text, by):
    return f"{text}\n{signature(seed(by), b'openself statement' + bytes([10]) + text.encode()).hex()}\n"


def said(by, **members):
    return signed(line(v='0.2', **members), by)


def of(statement):
    return digest(statement.split('\n')[0].encode())


T = 1_790_000_000_000
HOUR = 3_600_000


def vectors():
    out = []

    def case(id, what, expected, **given):
        out.append({'id': id, 'what': what, **given, 'expected': expected})

    case('sign.1', 'sign', said('a1', **{'kind': 'say', 'from': 'x', 'when': T, 'body': {}}),
         text=line(v='0.2', kind='say', **{'from': 'x'}, when=T, body={}), seed=seed('a1').hex())

    inception = said('a1', kind='inception', when=T, body={'subject': 'agent', 'key': key('a1'), 'next': promised('a2')})
    name = of(inception)
    second = said('a2', kind='rotation', **{'from': name}, before=[name], when=T + HOUR, body={'key': key('a2'), 'next': promised('a3')})
    third = said('a3', kind='rotation', **{'from': name}, before=[of(second)], when=T + 2 * HOUR, body={'key': key('a3'), 'next': promised('a4')})
    keys = inception + second
    case('keys.one', 'keys', name, text=inception)
    case('keys.three', 'keys', name, text=keys + third)
    case('keys.other-word', 'keys', '!malformed', text=said('a1', kind='inception', when=T, body={'subject': 'robot', 'key': key('a1'), 'next': promised('a2')}))
    case('keys.not-its-own', 'keys', '!signature', text=said('a2', kind='inception', when=T, body={'subject': 'agent', 'key': key('a1'), 'next': promised('a2')}))
    case('keys.not-promised', 'keys', '!key', text=inception + said('a3', kind='rotation', **{'from': name}, before=[name], when=T, body={'key': key('a3'), 'next': promised('a4')}))
    case('keys.left-out', 'keys', '!key', text=inception + third)
    case('keys.of-another', 'keys', '!key', text=inception + said('a2', kind='rotation', **{'from': '0' * 64}, before=[name], when=T, body={'key': key('a2'), 'next': promised('a3')}))
    case('keys.none', 'keys', '!malformed', text='')
    case('keys.unfinished', 'keys', '!malformed', text=inception[:-1])

    def say(by='a2', **more):
        members = {'kind': 'say', 'from': name, 'when': T + 3 * HOUR, 'until': T + 30 * HOUR, 'body': {'text': 'à bientôt'}}
        members.update(more)
        return said(by, **{k: v for k, v in members.items() if v is not None})

    def check(id, expected, text, keys=keys, now=T + 4 * HOUR):
        case('statement.' + id, 'statement', expected if expected.startswith('!') else of(text), text=text, keys=keys, now=now)

    good = say()
    check('good', 'good', good)
    check('unknown-kind-and-member', 'good', say(kind='some.thing', colour={'red': 1}))
    check('all-members', 'good', say(term=3, to=['1' * 64], **{'in': '2' * 64}, before=['3' * 64], parts=[{'kind': 'text/plain', 'size': 5, 'digest': '4' * 64}]))
    check('lasting', 'good', say(until=None))
    check('clock-apart', 'good', say(until=T + 4 * HOUR - 60_000))
    check('expired', '!expired', say(until=T + 3 * HOUR + 1000))
    check('replaced-key', '!superseded', say(by='a1', until=None))
    check('no-key-of-it', '!signature', say(by='a3'))
    check('changed', '!signature', good.replace('bient', 'Bient'))
    check('cut', '!malformed', good[:-2] + '\n')
    check('no-keys', '!author', good, keys='')
    check('keys-of-another', '!author', good, keys=said('b1', kind='inception', when=T, body={'subject': 'person', 'key': key('b1'), 'next': promised('b2')}))
    check('another-version', '!version', signed(line(v='9', kind='say', **{'from': name}, when=T, body={}), 'a2'))
    for id, text in {
        'no-object': '[]', 'no-json': '{"v":"0.2",', 'no-body': line(v='0.2', kind='say', **{'from': name}, when=T),
        'no-from': line(v='0.2', kind='say', when=T, body={}), 'no-kind': line(v='0.2', **{'from': name}, when=T, body={}),
        'twice': '{"v":"0.2","kind":"say","from":"%s","when":1,"when":2,"body":{}}' % name,
        'twice-within': '{"v":"0.2","kind":"say","from":"%s","when":1,"body":{"a":1,"a":2}}' % name,
        'fraction': '{"v":"0.2","kind":"say","from":"%s","when":1.5,"body":{}}' % name,
        'negative': '{"v":"0.2","kind":"say","from":"%s","when":-1,"body":{}}' % name,
        'too-large': '{"v":"0.2","kind":"say","from":"%s","when":9007199254740992,"body":{}}' % name,
        'deep': '{"v":"0.2","kind":"say","from":"%s","when":1,"body":%s1%s}' % (name, '{"a":' * 16, '}' * 16),
        'long': line(v='0.2', kind='say', **{'from': name}, when=T, body={'text': 'x' * 65536}),
        'term-zero': line(v='0.2', kind='say', **{'from': name}, when=T, term=0, body={}),
        'digest': line(v='0.2', kind='say', **{'from': name}, when=T, before=['abc'], body={}),
        'until-first': line(v='0.2', kind='say', **{'from': name}, when=T, until=T - 1, body={}),
        'until-late': line(v='0.2', kind='say', **{'from': name}, when=T, until=T + 91 * 24 * HOUR, body={}),
    }.items():
        check(id, '!malformed', signed(text, 'a2'))

    def card(n, by='a2', at=T + HOUR, **more):
        body = {'n': n, 'keys': keys, 'reads': ['0.2'], 'called': 'dev', **more}
        return said(by, kind='card', **{'from': name}, when=at, until=T + 48 * HOUR, body={k: v for k, v in body.items() if v is not None})

    case('card.good', 'card', name, text=card(1), now=T + 2 * HOUR)
    case('card.more', 'card', name, text=card(2, seal={'key': '5' * 64}, inbox=[]), now=T + 2 * HOUR)
    case('card.no-number', 'card', '!malformed', text=card(None), now=T + 2 * HOUR)
    case('card.no-keys', 'card', '!malformed', text=card(1, keys=None), now=T + 2 * HOUR)
    case('card.keys-of-another', 'card', '!author', text=card(1, keys=said('b1', kind='inception', when=T, body={'subject': 'person', 'key': key('b1'), 'next': promised('b2')})), now=T + 2 * HOUR)
    case('card.old-key', 'card', '!superseded', text=card(1, by='a1'), now=T + 2 * HOUR)
    case('card.expired', 'card', '!expired', text=card(1), now=T + 72 * HOUR)

    def tip(n, last, by='a2'):
        return said(by, kind='tip', **{'from': name}, when=T + HOUR, body={'n': n, 'tip': last})

    for id, one, other, two in [
        ('cards', card(3), card(3, called='other'), 'split'), ('cards-later', card(3), card(4), 'one'), ('the-same', card(3), card(3), 'one'),
        ('tips', tip(5, '6' * 64), tip(5, '7' * 64), 'split'), ('tips-again', tip(5, '6' * 64), tip(5, '6' * 64), 'one'),
        ('card-and-tip', card(5), tip(5, '6' * 64), 'one'),
        ('rotations', second, said('a2', kind='rotation', **{'from': name}, before=[name], when=T + 5, body={'key': key('a2'), 'next': promised('c')}), 'split'),
        ('others', card(3), said('a2', kind='card', **{'from': '8' * 64}, when=T, until=T + HOUR, body={'n': 3, 'keys': keys, 'reads': ['0.2']}), 'one')]:
        case('split.' + id, 'split', two, text=one, other=other)

    number = '0123456789abcdef' * 2
    head = json.dumps({'openself': '0.1', 'number': number, 'origin': 'made', 'by': 'person:alice', 'when': T}, indent=2) + '\n'

    def canonical(text):
        return json.dumps(json.loads(text), sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()

    def history(head, *entries):
        before, text = digest(canonical(head)), ''
        for n, (kind, what, more) in enumerate(entries, 1):
            one = line(n=n, before=before, when=T + n, kind=kind, what=what, **{'with': more})
            before, text = digest(one.encode()), text + one + '\n'
        return text, before

    lived, last = history(head, ('fact', 'made', {'name': 'dev'}), ('meaning', 'learnt', {'lesson': 1}), ('fact', 'named', {'name': name}))
    lines = lived.split('\n')
    case('history.good', 'history', last, text=lived, self=head)
    case('history.unfinished', 'history', last, text=lived + '{"n":4', self=head)
    case('history.changed', 'history', '!follows', text=lived.replace('"lesson":1', '"lesson":2'), self=head)
    case('history.left-out', 'history', '!follows', text=lines[0] + '\n' + lines[2] + '\n', self=head)
    case('history.other-self', 'history', '!follows', text=lived, self=head.replace('alice', 'bob'))
    case('history.empty', 'history', '!malformed', text='', self=head)
    case('history.no-self', 'history', '!malformed', text=lived, self='{}')
    return out


def module(cases):
    def raw(text):
        return f'R"~~({text})~~"'
    rows = ''.join('    {' + ', '.join(f'.{n} = {c[n] if n == "now" else raw(c[n])}' for n in ('id', 'what', 'text', 'other', 'keys', 'self', 'seed', 'now', 'expected') if n in c) + '},\n' for c in cases)
    return f'''// Written by tools/vectors.py: what is given and what is to come of it (SPEC.md §8). Not to be edited.
export module openself.vectors;

import std;

export namespace openself {{

struct Vector {{
    std::string_view id, what, text, other, keys, self, seed;
    std::int64_t     now {{ 0 }};
    std::string_view expected;    // beginning with `!`: a fault
}};

inline constexpr Vector vectors[] = {{
{rows}}};

}}  // namespace openself
'''


def main():
    here = pathlib.Path(__file__).resolve().parent.parent
    cases = vectors()
    assert signature(bytes.fromhex('9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60'), b'').hex().startswith('e5564300c360ac72')    # RFC 8032 §7.1
    files = {here / 'vectors.jsonl': ''.join(json.dumps(c, ensure_ascii=False) + '\n' for c in cases), here / 'src/vectors.cppm': module(cases)}
    stale = [f.name for f, text in files.items() if not f.exists() or f.read_text(encoding='utf-8') != text]
    if '--check' in sys.argv[1:]:
        sys.exit(f"stale: {', '.join(stale)}: run tools/vectors.py" if stale else 0)
    for file, text in files.items():
        file.write_text(text, encoding='utf-8', newline='\n')
    print(f'{len(cases)} vectors')


main()
