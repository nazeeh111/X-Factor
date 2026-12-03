#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <string>
#include <vector>
using Mask = __uint128_t;
constexpr int MaxBays = 10;
constexpr int MaxPairs = 32;

struct Sensor {
    int bay, family, cost, fast;
    std::array<int, MaxPairs> margins{};
};

struct Trio {
    std::array<int, 3> names{};
    int cost = 0, fast = 0;
    std::array<int, MaxPairs> margins{};
};

int bayCount, pairCount, costLimit, fastLimit, target;
std::vector<Sensor> sensors;
std::vector<std::vector<bool>> conflicts;
std::array<std::vector<Trio>, MaxBays> trios;
std::array<std::vector<Mask>, MaxBays> costAtMost, fastAtMost;
std::array<std::array<std::vector<Mask>, MaxPairs>, MaxBays> marginAtLeast;
std::array<std::array<std::vector<Mask>, MaxBays>, MaxBays> compatible;
std::array<std::vector<int>, MaxBays> neighbors, preference;
std::array<int, MaxBays> solution{};
uint64_t nodeCount = 0;
uint64_t rejectedDomain = 0, rejectedCapacity = 0, rejectedScenario = 0;
uint64_t arcRemovals = 0, thresholdRemovals = 0;

int first(Mask mask) {
    auto low = static_cast<uint64_t>(mask);
    if (low != 0) return __builtin_ctzll(low);
    return 64 + __builtin_ctzll(static_cast<uint64_t>(mask >> 64));
}

int size(Mask mask) {
    return __builtin_popcountll(static_cast<uint64_t>(mask))
        + __builtin_popcountll(static_cast<uint64_t>(mask >> 64));
}

Mask single(int position) {
    return Mask(1) << position;
}

Mask minCapacityMask(const std::vector<Mask>& array, int capacity) {
    if (capacity < 0) return 0;
    return array[std::min(capacity, int(array.size()) - 1)];
}

Mask marginMask(int bay, int pair, int minimum) {
    const auto& lookup = marginAtLeast[bay][pair];
    if (minimum >= int(lookup.size())) return 0;
    return lookup[std::max(0, minimum)];
}

int minimumResource(Mask domain, const std::vector<Mask>& lookup) {
    int lo = 0, hi = int(lookup.size()) - 1;
    while (lo < hi) {
        int mid = (lo + hi) / 2;
        if ((domain & lookup[mid]) != 0) hi = mid;
        else lo = mid + 1;
    }
    return lo;
}

int maximumMargin(Mask domain, const std::vector<Mask>& lookup) {
    int lo = 0, hi = int(lookup.size()) - 1;
    while (lo < hi) {
        int mid = (lo + hi + 1) / 2;
        if ((domain & lookup[mid]) != 0) lo = mid;
        else hi = mid - 1;
    }
    return lo;
}

using Domains = std::array<Mask, MaxBays>;

bool propagate(Domains& domains) {
    for (;;) {
        Domains starting = domains;
        std::array<int, MaxBays> minCost{}, minFast{};
        int totalCost = 0, totalFast = 0;
        for (int bay = 0; bay < bayCount; ++bay) {
            for (int other : neighbors[bay]) {
                Mask removed = 0;
                for (Mask scan = domains[bay]; scan; scan &= scan - 1) {
                    int index = first(scan);
                    if (!(compatible[bay][other][index] & domains[other])) {
                        removed |= single(index);
                    }
                }
                if (removed) {
                    arcRemovals += size(removed);
                    domains[bay] &= ~removed;
                    if (!domains[bay]) { ++rejectedDomain; return false; }
                }
            }
            minCost[bay] = minimumResource(domains[bay], costAtMost[bay]);
            minFast[bay] = minimumResource(domains[bay], fastAtMost[bay]);
            totalCost += minCost[bay];
            totalFast += minFast[bay];
        }
        if (totalCost > costLimit || totalFast > fastLimit) {
            ++rejectedCapacity;
            return false;
        }
        for (int bay = 0; bay < bayCount; ++bay) {
            domains[bay] &= minCapacityMask(costAtMost[bay], costLimit - totalCost + minCost[bay]);
            domains[bay] &= minCapacityMask(fastAtMost[bay], fastLimit - totalFast + minFast[bay]);
            if (!domains[bay]) { ++rejectedCapacity; return false; }
        }

        for (int pair = 0; pair < pairCount; ++pair) {
            std::array<int, MaxBays> maxima{};
            int sum = 0, highest = -1, second = -1, highestBay = -1;
            for (int bay = 0; bay < bayCount; ++bay) {
                int value = maximumMargin(domains[bay], marginAtLeast[bay][pair]);
                maxima[bay] = value;
                sum += value;
                if (value > highest) {
                    second = highest;
                    highest = value;
                    highestBay = bay;
                } else if (value > second) {
                    second = value;
                }
            }
            if (sum - highest < target) { ++rejectedScenario; return false; }
            for (int bay = 0; bay < bayCount; ++bay) {
                // If this bay survives, an outage can still remove the strongest other bay.
                int strongestOther = bay == highestBay ? second : highest;
                int needed = target - (sum - maxima[bay] - strongestOther);
                Mask narrowed = domains[bay] & marginMask(bay, pair, needed);
                if (!narrowed) { ++rejectedScenario; return false; }
                if (narrowed != domains[bay]) {
                    thresholdRemovals += size(domains[bay] ^ narrowed);
                    domains[bay] = narrowed;
                }
            }
        }
        if (domains == starting) return true;
    }
}

bool search(Domains domains) {
    ++nodeCount;
    if (!propagate(domains)) return false;
    int bestBay = -1, smallest = 129;
    for (int bay = 0; bay < bayCount; ++bay) {
        int count = size(domains[bay]);
        if (count > 1 && count < smallest) {
            bestBay = bay;
            smallest = count;
        }
    }
    if (bestBay < 0) {
        for (int bay = 0; bay < bayCount; ++bay) solution[bay] = first(domains[bay]);
        return true;
    }
    for (int option : preference[bestBay]) {
        Mask subset = single(option);
        if (domains[bestBay] & subset) {
            Domains child = domains;
            child[bestBay] = subset;
            if (search(child)) return true;
        }
    }
    return false;
}

int main() {
    int sensorCount, edgeCount;
    if (!(std::cin >> bayCount >> pairCount >> costLimit >> fastLimit >> target >> sensorCount >> edgeCount)) return 2;
    if (bayCount < 2 || bayCount > MaxBays || pairCount < 1 || pairCount > MaxPairs) return 2;
    sensors.resize(sensorCount);
    for (Sensor& sensor : sensors) {
        std::cin >> sensor.bay >> sensor.family >> sensor.cost >> sensor.fast;
        for (int pair = 0; pair < pairCount; ++pair) std::cin >> sensor.margins[pair];
    }
    conflicts.assign(sensorCount, std::vector<bool>(sensorCount, false));
    for (int edge = 0; edge < edgeCount; ++edge) {
        int left, right;
        std::cin >> left >> right;
        conflicts[left][right] = conflicts[right][left] = true;
    }
    if (!std::cin) return 2;

    Domains domains{};
    for (int bay = 0; bay < bayCount; ++bay) {
        std::vector<int> local;
        for (int i = 0; i < sensorCount; ++i) if (sensors[i].bay == bay) local.push_back(i);
        int n = int(local.size());
        for (int i = 0; i < n; ++i) for (int j = i + 1; j < n; ++j) for (int k = j + 1; k < n; ++k) {
            int a = local[i], b = local[j], c = local[k];
            if (conflicts[a][b] || conflicts[b][c] || conflicts[c][a]) continue;
            if (sensors[a].family == sensors[b].family && sensors[b].family == sensors[c].family) continue;
            Trio trio;
            trio.names = {a, b, c};
            for (int index : trio.names) {
                trio.cost += sensors[index].cost;
                trio.fast += sensors[index].fast;
                for (int pair = 0; pair < pairCount; ++pair) trio.margins[pair] += sensors[index].margins[pair];
            }
            if (trios[bay].size() >= 128) return 2;
            int index = int(trios[bay].size());
            trios[bay].push_back(trio);
            domains[bay] |= single(index);
            preference[bay].push_back(index);
            auto accumulate = [index](std::vector<Mask>& lookup, int key) {
                if (int(lookup.size()) <= key) lookup.resize(key + 1);
                lookup[key] |= single(index);
            };
            accumulate(costAtMost[bay], trio.cost);
            accumulate(fastAtMost[bay], trio.fast);
            for (int p = 0; p < pairCount; ++p) {
                accumulate(marginAtLeast[bay][p], trio.margins[p]);
            }
        }
        if (!domains[bay]) {
            std::cout << "INFEASIBLE " << target << "\n";
            return 0;
        }
        for (auto* lookup : {&costAtMost[bay], &fastAtMost[bay]}) {
            for (int i = 1; i < int(lookup->size()); ++i) (*lookup)[i] |= (*lookup)[i - 1];
        }
        for (int pair = 0; pair < pairCount; ++pair) {
            auto& lookup = marginAtLeast[bay][pair];
            for (int i = int(lookup.size()) - 2; i >= 0; --i) lookup[i] |= lookup[i + 1];
        }
        auto heuristic = [bay](int index) {
            const Trio& group = trios[bay][index];
            int total = 0;
            for (int p = 0; p < pairCount; ++p) total += group.margins[p];
            return total - 5 * group.cost - 3 * group.fast;
        };
        std::stable_sort(preference[bay].begin(), preference[bay].end(),
            [&](int left, int right) { return heuristic(left) > heuristic(right); });
    }

    for (int bay = 0; bay < bayCount; ++bay) for (int other = 0; other < bayCount; ++other) {
        if (bay == other) continue;
        bool restrictive = false;
        for (const Trio& a : trios[bay]) {
            Mask valid = 0;
            for (int j = 0; j < int(trios[other].size()); ++j) {
                bool conflict = false;
                for (int left : a.names) for (int right : trios[other][j].names) {
                    conflict |= conflicts[left][right];
                }
                if (conflict) restrictive = true;
                else valid |= single(j);
            }
            compatible[bay][other].push_back(valid);
        }
        if (restrictive) neighbors[bay].push_back(other);
    }

    bool found = search(domains);
    std::cout << (found ? "FEASIBLE " : "INFEASIBLE ") << target << "\n";
    if (found) {
        for (int bay = 0; bay < bayCount; ++bay) {
            for (int index : trios[bay][solution[bay]].names) std::cout << index << ' ';
        }
        std::cout << "\n";
    }
    std::cerr << "nodes=" << nodeCount << " arc_rejections=" << rejectedDomain
              << " resource_rejections=" << rejectedCapacity << " scenario_rejections=" << rejectedScenario
              << " arc_options_removed=" << arcRemovals << " threshold_options_removed=" << thresholdRemovals << "\n";
}
