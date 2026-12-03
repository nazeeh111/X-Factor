// Independent test of a necessary condition for an improving cube exchange.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <utility>
#include <vector>

using Triple = std::array<int, 3>;
using Key = std::array<uint16_t, 10>;

struct Hash {
    size_t operator()(const Key &set) const {
        size_t result = 0xcbf29ce484222325ULL;
        for (auto edge : set) result = (result ^ edge) * 0x100000001b3ULL;
        return result;
    }
};

struct Insertion {
    std::vector<Triple> clauses;
    unsigned mask() const { return (1u << clauses.size()) - 1; }
};

struct Hit {
    int insertion;
    unsigned clause;
};

class Search {
public:
    Search(int radius, bool direct_leaf, std::istream &input) : radius(radius), direct_leaf(direct_leaf) {
        int old_count, new_count;
        if (!(input >> old_count >> new_count) || old_count < 0 || old_count > 1024
            || new_count < 0 || new_count > 1024) throw std::runtime_error("bad dimensions");
        reverse.resize(old_count);
        insertions.resize(new_count);
        for (int index = 0; index < new_count; ++index) {
            int count;
            if (!(input >> count) || count < 0 || count > 7) throw std::runtime_error("bad blocker count");
            auto &row = insertions[index].clauses;
            row.resize(count);
            std::unordered_set<int> used;
            for (int clause = 0; clause < count; ++clause)
                for (auto &edge : row[clause]) {
                    if (!(input >> edge) || edge < 0 || edge >= old_count || !used.insert(edge).second)
                        throw std::runtime_error("invalid or overlapping blocker");
                    reverse[edge].push_back({index, 1u << clause});
                }
        }
        std::string extra;
        if (input >> extra) throw std::runtime_error("unexpected input");
    }

    int run() {
        const bool found = visit(Key{}, 0);
        std::cout << "r=" << radius << " states";
        for (int depth = 0; depth <= radius; ++depth) std::cout << ' ' << seen[depth].size();
        std::cout << " max_singly_enabled=" << max_enabled
                  << " coverage_prunes=" << coverage_prunes
                  << " dependency_prunes=" << dependency_prunes
                  << " last_edge_tables=" << last_edge_tables
                  << " result=" << (found ? "RELAXED_IMPROVEMENT" : "EXCLUDED") << '\n';
        return found ? 3 : 0;
    }

private:
    int radius;
    bool direct_leaf;
    uint64_t last_edge_tables = 0;
    int max_enabled = 0;
    uint64_t coverage_prunes = 0, dependency_prunes = 0;
    std::vector<Insertion> insertions;
    std::vector<std::vector<Hit>> reverse;
    std::array<std::unordered_set<Key, Hash>, 10> seen;

    bool complete_one(Key support, int n, const Insertion &ins, unsigned needed) {
        if (!needed) return visit(support, n);
        const int clause = __builtin_ctz(needed);
        unsigned rest = needed ^ (1u << clause);
        for (int edge : ins.clauses[clause]) {
            support[n] = uint16_t(edge + 1);
            if (complete_one(support, n+1, ins, rest)) return true;
        }
        return false;
    }

    bool visit(Key support, int n) {
        std::sort(support.begin(), support.begin() + n);
        if (!seen[n].insert(support).second) return false;

        std::array<unsigned, 1024> once{}, multiple{};
        for (int i = 0; i < n; ++i)
            for (const Hit &hit : reverse[support[i] - 1]) {
                multiple[hit.insertion] |= once[hit.insertion] & hit.clause;
                once[hit.insertion] |= hit.clause;
            }

        const int slack = radius - n;
        unsigned pending[1024] = {};
        int possible = 0, enabled = 0;
        for (size_t index = 0; index < insertions.size(); ++index) {
            const unsigned need = insertions[index].mask() & ~once[index];
            pending[index] = need;
            enabled += need == 0;
            possible += __builtin_popcount(need) <= slack;
        }

        max_enabled = std::max(max_enabled, enabled);
        if (enabled > n) {
            std::cout << "relaxed improvement deletion IDs";
            for (int i = 0; i < n; ++i) std::cout << ' ' << support[i]-1;
            std::cout << " insertion IDs";
            for (size_t i = 0; i < insertions.size(); ++i)
                if (!pending[i]) std::cout << ' ' << i;
            std::cout << '\n';
            return true;
        }
        if (possible <= radius) {
            ++coverage_prunes;
            return false;
        }

        // In a minimum improving solution, losing any one deletion must
        // re-block at least two eligible insertions. Counts here are upper
        // bounds on how many could ultimately depend uniquely on this edge.
        for (int i = 0; i < n; ++i) {
            int dependencies = 0;
            for (const Hit &hit : reverse[support[i]-1])
                dependencies += !(multiple[hit.insertion] & hit.clause)
                                && __builtin_popcount(pending[hit.insertion]) <= slack;
            if (dependencies < 2) {
                ++dependency_prunes;
                return false;
            }
        }

        if (direct_leaf && slack == 1) {
            ++last_edge_tables;
            // With one deletion left, each incomplete eligible insertion
            // contributes to exactly the edges of its last missed clause.
            std::array<unsigned, 1024> additional{};
            for (size_t index = 0; index < insertions.size(); ++index) {
                const unsigned need = pending[index];
                if (__builtin_popcount(need) != 1) continue;
                for (int edge : insertions[index].clauses[__builtin_ctz(need)])
                    ++additional[edge];
            }
            auto best = std::max_element(additional.begin(), additional.end());
            const int count = enabled + int(*best);
            max_enabled = std::max(max_enabled, count);
            if (count > radius) {
                std::cout << "relaxed improvement deletion IDs";
                for (int i = 0; i < n; ++i) std::cout << ' ' << support[i]-1;
                std::cout << ' ' << (best - additional.begin()) << '\n';
                return true;
            }
            return false;
        }

        // The support incidence certificate for a minimum improvement is
        // connected. Complete a single insertion which overlaps the current
        // support and still needs at least one additional deletion.
        for (size_t index = 0; index < insertions.size(); ++index) {
            const unsigned need = pending[index];
            if (need && (!n || once[index]) && __builtin_popcount(need) <= slack)
                if (complete_one(support, n, insertions[index], need)) return true;
        }
        return false;
    }
};

int main(int argc, char **argv) {
    if (argc != 2 && argc != 3) return 2;
    try {
        const int radius = std::stoi(argv[1]);
        if (radius < 0 || radius > 9) throw std::runtime_error("radius must be in 0..9");
        const bool direct_leaf = argc == 3 && std::string(argv[2]) == "--direct-leaf";
        if (argc == 3 && !direct_leaf) throw std::runtime_error("unrecognized option");
        return Search(radius, direct_leaf, std::cin).run();
    } catch (const std::exception &e) {
        std::cerr << e.what() << '\n';
        return 2;
    }
}
