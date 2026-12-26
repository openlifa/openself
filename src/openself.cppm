// openself: who says something, and how that is proved (SPEC.md): the words and the bounds of a statement, as declarations.
// Reading, checking and signing are an implementation's; `openself.conformance` holds it to the specification.
export module openself;

import std;

export namespace openself {

// The version of SPEC.md these declarations are, as a statement's `v` names it.
inline constexpr std::string_view version = "0.2";

// §2.1
enum class Subject : std::uint8_t { person, agent, service, node, organisation };
inline constexpr std::string_view subjects[] = {"person", "agent", "service", "node", "organisation"};

constexpr std::string_view name_of(Subject s) { return subjects[std::to_underlying(s)]; }
constexpr std::optional<Subject> subject(std::string_view word) {
    const auto at = std::ranges::find(subjects, word);
    return at == std::end(subjects) ? std::nullopt : std::optional{static_cast<Subject>(at - std::begin(subjects))};
}

// The kinds this document defines (§2.4, §2.5, §5, §7.4).
namespace kind {
inline constexpr std::string_view inception = "inception", rotation = "rotation", card = "card", tip = "tip";
}

// What is signed is this and the first line of a statement (§3.2).
inline constexpr std::string_view signed_as = "openself statement\n";
inline constexpr std::size_t  longest  = 65536;                       // of that line, in bytes (§3.4)
inline constexpr int          deepest  = 16;
inline constexpr std::int64_t greatest = (std::int64_t{1} << 53) - 1;
inline constexpr std::chrono::milliseconds apart = std::chrono::minutes{10};    // two clocks (§4.2)
inline constexpr std::chrono::milliseconds lasts = std::chrono::days{90};       // a statement that is delivered, at most (§4.3)

// Why a statement, a key line or a history is not taken for what it says it is.
enum class Fault : std::uint8_t {
    malformed,     // it does not read (§3.4)
    version,       // it is of a version that is not known here
    author,        // the key line of whoever says it is not known: whether it is good cannot be said (§3.5)
    key,           // a key line in which one does not follow the one before it (§2.6)
    signature,     // no key of its author signed it
    superseded,    // a key signed it that was replaced (§4.4)
    expired,       // its `until` has passed (§4.2)
    split,         // its author said two things in one place (§6)
    follows        // a line of a history that does not follow the one before it (§7.3)
};
inline constexpr std::string_view faults[] = {"malformed", "version", "author", "key", "signature", "superseded", "expired", "split", "follows"};
constexpr std::string_view name_of(Fault f) { return faults[std::to_underlying(f)]; }

// A digest, a key, a number of a self as they are written.
constexpr bool is_hex(std::string_view text, std::size_t size) {
    return text.size() == size && text.find_first_not_of("0123456789abcdef") == text.npos;
}
constexpr bool is_digest(std::string_view text) { return is_hex(text, 64); }
constexpr bool is_name(std::string_view text) { return is_digest(text); }

}  // namespace openself
