// openself.conformance: what an implementation of openself makes of the vectors of the specification (SPEC.md §8).
export module openself.conformance;

import std;
import openself;

export namespace openself::conformance {

template <class T>
using Result = std::expected<T, Fault>;

class Implementation {
public:
    virtual ~Implementation() = default;
    // The statement whose first line is `line`, signed with the key of this seed (RFC 8032: 32 bytes): its text.
    virtual std::string sign(std::string_view line, std::span<const unsigned char, 32> seed) = 0;
    // The name of the subject whose key line this is.
    virtual Result<std::string> keys(std::string_view text) = 0;
    // The digest of a good statement, by the key line of its author (empty: not known), at a time.
    virtual Result<std::string> statement(std::string_view text, std::string_view keys, std::int64_t now) = 0;
    // The name of the subject whose card this is.
    virtual Result<std::string> card(std::string_view text, std::int64_t now) = 0;
    // Whether two good statements claim one place (§6.1).
    virtual bool split(std::string_view one, std::string_view other) = 0;
    // The tip of a history. One without a self (§8.2) says that it has none.
    virtual bool has_selves() const { return true; }
    virtual Result<std::string> history(std::string_view self, std::string_view history) = 0;
};

struct Report {
    int                      held { 0 }, left_out { 0 };
    std::vector<std::string> failed;    // "keys.left-out: !key was to come of it, and `…` did"

    bool ok() const { return failed.empty(); }
};

Report check(Implementation& it);

}  // namespace openself::conformance

module :private;

import openself.vectors;

namespace openself::conformance {

namespace {

std::string told(const Result<std::string>& result) { return result ? *result : std::format("!{}", name_of(result.error())); }

std::array<unsigned char, 32> bytes_of(std::string_view hex) {
    std::array<unsigned char, 32> out {};
    for (std::size_t i = 0; i < out.size() && 2 * i + 1 < hex.size(); ++i) std::from_chars(hex.data() + 2 * i, hex.data() + 2 * i + 2, out[i], 16);
    return out;
}

std::string answer(Implementation& it, const Vector& v) {
    if (v.what == "sign") return it.sign(v.text, bytes_of(v.seed));
    if (v.what == "keys") return told(it.keys(v.text));
    if (v.what == "statement") return told(it.statement(v.text, v.keys, v.now));
    if (v.what == "card") return told(it.card(v.text, v.now));
    if (v.what == "split") return it.split(v.text, v.other) ? "split" : "one";
    return told(it.history(v.self, v.text));
}

}  // namespace

Report check(Implementation& it) {
    Report out;
    for (const auto& v : vectors) {
        if (v.what == "history" && !it.has_selves()) {
            ++out.left_out;
            continue;
        }
        if (const auto came = answer(it, v); came == v.expected) ++out.held;
        else out.failed.push_back(std::format("{}: `{}` was to come of it, and `{}` did", v.id, v.expected.substr(0, 80), came.substr(0, 80)));
    }
    return out;
}

}  // namespace openself::conformance
