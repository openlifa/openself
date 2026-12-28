// The words of the specification, and that its check finds what is wrong with an implementation. That the vectors say
// what the specification does is held by an implementation of its own (luban-os/oself) and by tools/vectors.py.
import std;
import openself;
import openself.conformance;
import openself.vectors;
import mcpplibs.mtest;

using namespace mcpplibs::mtest;

namespace {

// One that knows the answers; `wrong` names the one it gets wrong.
struct Knows final : openself::conformance::Implementation {
    std::string_view wrong;
    bool             selves { true };

    static const openself::Vector& the(std::string_view what, auto is) {
        return *std::ranges::find_if(openself::vectors, [&](const auto& v) { return v.what == what && is(v); });
    }
    openself::conformance::Result<std::string> answer(const openself::Vector& v) const {
        if (v.id == wrong) return "something else";
        if (!v.expected.starts_with('!')) return std::string{v.expected};
        const auto fault = std::ranges::find(openself::faults, v.expected.substr(1));
        return std::unexpected(static_cast<openself::Fault>(fault - std::begin(openself::faults)));
    }
    std::string sign(std::string_view line, std::span<const unsigned char, 32>) override { return answer(the("sign", [&](const auto& v) { return v.text == line; })).value(); }
    openself::conformance::Result<std::string> keys(std::string_view text) override { return answer(the("keys", [&](const auto& v) { return v.text == text; })); }
    openself::conformance::Result<std::string> statement(std::string_view text, std::string_view keys, std::int64_t now) override {
        return answer(the("statement", [&](const auto& v) { return v.text == text && v.keys == keys && v.now == now; }));
    }
    openself::conformance::Result<std::string> card(std::string_view text, std::int64_t now) override { return answer(the("card", [&](const auto& v) { return v.text == text && v.now == now; })); }
    bool split(std::string_view one, std::string_view other) override { return the("split", [&](const auto& v) { return v.text == one && v.other == other; }).expected == "split"; }
    bool has_selves() const override { return selves; }
    openself::conformance::Result<std::string> history(std::string_view self, std::string_view text) override {
        return answer(the("history", [&](const auto& v) { return v.text == text && v.self == self; }));
    }
};

}  // namespace

UTest Openself__AWordIsReadAsItIsWritten{"Openself.AWordIsReadAsItIsWritten", [] {
    for (const auto word : openself::subjects) expect(eq(openself::name_of(openself::subject(word).value()), word));
    expect(!openself::subject("robot"));
    expect(openself::is_name(std::string(64, 'a')) && !openself::is_name(std::string(64, 'A')) && !openself::is_name(std::string(63, 'a')));
}};

UTest Openself__TheCheckHoldsWhatItSays{"Openself.TheCheckHoldsWhatItSays", [] {
    Knows      knows;
    const auto all = openself::conformance::check(knows);
    expect(all.ok()) << (all.failed.empty() ? "" : all.failed.front());
    expect(eq(all.held, static_cast<int>(std::size(openself::vectors))) && eq(all.left_out, 0));
    knows.selves = false;
    const auto without = openself::conformance::check(knows);
    expect(without.ok() && without.left_out > 0 && without.held + without.left_out == all.held);
}};

UTest Openself__TheCheckFindsWhatIsWrong{"Openself.TheCheckFindsWhatIsWrong", [] {
    for (const auto* id : {"keys.left-out", "statement.replaced-key", "card.old-key", "history.changed", "sign.1"}) {
        Knows knows;
        knows.wrong = id;
        const auto report = openself::conformance::check(knows);
        expect(eq(report.failed.size(), 1u) && report.failed.front().starts_with(id)) << id;
    }
}};
