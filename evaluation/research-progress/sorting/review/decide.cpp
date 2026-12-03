// Decide whether an arbitrary set of binary outputs on 14 wires can be sorted
// within a given comparator budget. Read one integer word per input row.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <utility>
#include <vector>

using Word = uint16_t;
using Rows = std::vector<Word>;
using PairSet = unsigned __int128;
constexpr int width = 14;
constexpr int universe = 1 << width;
constexpr int pair_count = 91;

struct RowFacts {
    bool done = false;
    int defects = 0;
    PairSet inversions = 0;
    std::vector<PairSet> obligations;
};

struct RowHash {
    size_t operator()(const Rows& rows) const {
        size_t hash = rows.size();
        for (Word row : rows) hash = (hash * 1315423911u) ^ row;
        return hash;
    }
};

int count_pairs(PairSet set) {
    return __builtin_popcountll(uint64_t(set)) +
           __builtin_popcountll(uint64_t(set >> 64));
}

class Decision {
public:
    Decision() {
        int k = 0;
        for (int i = 0; i < width; ++i)
            for (int j = i + 1; j < width; ++j) pairs[k++] = {i, j};
        for (int row = 0; row < universe; ++row) {
            RowFacts& fact = facts[row];
            int zeros = width - __builtin_popcount(unsigned(row));
            int target = universe - (1 << zeros);
            fact.done = row == target;
            if (fact.done) continue;
            fact.defects = __builtin_popcount(unsigned(row & ~target));

            int first_one = 0;
            while (!(row & (1 << first_one))) ++first_one;
            int last_zero = width - 1;
            while (row & (1 << last_zero)) --last_zero;
            std::array<PairSet, width> repairs{};
            for (int id = 0; id < pair_count; ++id) {
                const auto [i, j] = pairs[id];
                PairSet bit = PairSet(1) << id;
                if ((row & (1 << i)) && !(row & (1 << j))) fact.inversions |= bit;
                if (j <= last_zero) repairs[i] |= bit;
                if (i >= first_one) repairs[j] |= bit;
            }
            // For a wrong wire, only the orientation moving it toward the target is useful.
            for (int wire = 0; wire < width; ++wire) {
                if (!((row ^ target) & (1 << wire))) continue;
                PairSet oriented = 0;
                for (int id = 0; id < pair_count; ++id) {
                    auto [i, j] = pairs[id];
                    if ((row & (1 << wire)) ? i == wire : j == wire)
                        oriented |= PairSet(1) << id;
                }
                fact.obligations.push_back(repairs[wire] & oriented);
            }
            fact.obligations.push_back(fact.inversions);
        }
    }

    void normalize(Rows& rows) const {
        rows.erase(std::remove_if(rows.begin(), rows.end(),
                                  [&](Word row) { return facts[row].done; }), rows.end());
        std::sort(rows.begin(), rows.end());
        rows.erase(std::unique(rows.begin(), rows.end()), rows.end());
    }

    bool can_sort(const Rows& rows, int budget) {
        ++visited;
        if (rows.empty()) return true;
        if (!budget) return false;
        auto known = impossible.find(rows);
        if (known != impossible.end() && known->second >= budget) return false;

        PairSet active = 0;
        std::vector<std::pair<int, PairSet>> requirements;
        PairSet covered = 0;
        for (Word row : rows) {
            const RowFacts& fact = facts[row];
            if (fact.defects > budget) return false;
            active |= fact.inversions;
            for (PairSet requirement : fact.obligations) {
                const int size = count_pairs(requirement);
                if (!size) return false;
                if (size == 1) covered |= requirement;
                else requirements.emplace_back(size, requirement);
            }
        }

        int lower = count_pairs(covered);
        if (lower > budget) return false;
        std::sort(requirements.begin(), requirements.end());
        for (const auto& [size, requirement] : requirements) {
            if (!(covered & requirement)) {
                covered |= requirement;
                if (++lower > budget) return false;
            }
        }

        if (lower == budget) active &= covered;
        for (int id = pair_count - 1; id >= 0; --id) {
            if (!(active & (PairSet(1) << id))) continue;
            const auto [i, j] = pairs[id];
            const int toggle = (1 << i) | (1 << j);
            Rows next = rows;
            for (Word& row : next)
                if ((row & toggle) == (1 << i)) row ^= toggle;
            normalize(next);
            answer.push_back(id);
            if (can_sort(next, budget - 1)) return true;
            answer.pop_back();
        }

        impossible[rows] = budget;
        return false;
    }

    void display_answer() const {
        for (int id : answer) {
            const auto [i, j] = pairs[id];
            std::cout << i << ' ' << j << '\n';
        }
    }

    uint64_t visited = 0;

private:
    std::array<RowFacts, universe> facts;
    std::array<std::pair<int, int>, pair_count> pairs;
    std::vector<int> answer;
    std::unordered_map<Rows, int, RowHash> impossible;
};

int main() {
    int budget;
    if (!(std::cin >> budget) || budget < 0) return 2;
    Rows rows;
    int row;
    while (std::cin >> row) {
        if (row < 0 || row >= universe) return 2;
        rows.push_back(Word(row));
    }
    if (!std::cin.eof()) return 2;

    Decision decision;
    decision.normalize(rows);
    bool possible = decision.can_sort(rows, budget);
    std::cout << "found=" << possible << " rows=" << rows.size()
              << " budget=" << budget << " visits=" << decision.visited << '\n';
    decision.display_answer();
}
