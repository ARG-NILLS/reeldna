// Generate a portable particle preset. All sampling uses integer arithmetic.
#include <charconv>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <string_view>

namespace {
using U = std::uint32_t;
bool parse(std::string_view token, U& result) {
    auto end = token.data() + token.size();
    auto status = std::from_chars(token.data(), end, result);
    return status.ec == std::errc{} && status.ptr == end;
}

// Printing tenths of a thousandth directly avoids differences between math libraries.
void decimal(std::ostream& out, int value) {
    if (value < 0) {
        out << '-';
        value = -value;
    }
    out << value / 10000 << '.' << std::setw(4) << std::setfill('0') << value % 10000;
}

void generate(std::ostream& out, U seed, U count) {
    std::mt19937 rng(seed);
    auto sample = [&](int low, int high) {
        return low + static_cast<int>(rng() % static_cast<U>(high - low + 1));
    };
    const U phase = rng() % 62832u;
    out << "{\n  \"seed\": " << seed << ",\n  \"count\": " << count
        << ",\n  \"particles\": [\n";
    for (U i = 0; i < count; ++i) {
        // Golden-angle emission with a small jitter distributes the first few
        // streamers evenly as well as the complete cloud.
        U angle = (phase + 24000u * i + 62832u + sample(-1300, 1300)) % 62832u;
        int delay = i < 8 ? 800 : sample(800, 4950);
        int spin = sample(34000, 92000);
        if (rng() & 1u) spin = -spin;
        out << "    [";
        decimal(out, static_cast<int>(angle));
        out << ','; decimal(out, sample(16700, 35800));
        out << ','; decimal(out, delay);
        out << ','; decimal(out, sample(340, 1030));
        out << ','; decimal(out, spin);
        out << ','; decimal(out, sample(-4400, 4400));
        out << ',' << (rng() % 4u) << ']';
        if (i + 1 < count) out << ',';
        out << '\n';
    }
    out << "  ]\n}\n";
}
} // namespace

int main(int argc, char** argv) {
    U seed{}, count{};
    if ((argc != 3 && argc != 4) || !parse(argv[1], seed)
        || !parse(argv[2], count) || count < 1 || count > 10000) {
        std::cerr << "Usage: preset SEED COUNT [OUTPUT.json]\n"
                     "SEED must be an unsigned 32-bit integer, COUNT must be 1..10000.\n";
        return 2;
    }
    std::ofstream file;
    if (argc == 4) {
        file.open(argv[3], std::ios::binary);
        if (!file) {
            std::cerr << "Cannot open output file.\n";
            return 1;
        }
    }
    std::ostream& out = argc == 4 ? static_cast<std::ostream&>(file) : std::cout;
    generate(out, seed, count);
    out.flush();
    return out ? 0 : 1;
}
