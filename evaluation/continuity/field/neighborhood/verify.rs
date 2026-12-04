use std::collections::HashSet;
use std::env;
use std::fs;
use std::path::Path;
use std::process::ExitCode;

struct Cover {
    v: usize,
    k: usize,
    rows: Vec<Vec<usize>>,
    masks: Vec<u128>,
}

impl Cover {
    fn parse(v: usize, k: usize, input: &str) -> Result<Self, String> {
        if !(3..=128).contains(&v) || !(3..=v).contains(&k) {
            return Err("require 3 <= k <= v <= 128".into());
        }
        let mut rows = Vec::new();
        let mut masks = Vec::new();
        let mut seen = HashSet::new();
        for (line_number, line) in input.lines().enumerate() {
            let mut row = Vec::new();
            for token in line.split_whitespace() {
                let point = token
                    .parse::<usize>()
                    .map_err(|_| format!("line {}: invalid point {token:?}", line_number + 1))?;
                if !(1..=v).contains(&point) {
                    return Err(format!("line {}: point {point} outside 1..={v}", line_number + 1));
                }
                row.push(point - 1);
            }
            if row.is_empty() {
                continue;
            }
            if row.len() != k {
                return Err(format!("line {}: expected {k} points, got {}", line_number + 1, row.len()));
            }
            row.sort_unstable();
            if row.windows(2).any(|pair| pair[0] == pair[1]) {
                return Err(format!("line {}: repeated point", line_number + 1));
            }
            let mask = row_mask(&row);
            if !seen.insert(mask) {
                return Err(format!("line {}: repeated block", line_number + 1));
            }
            masks.push(mask);
            rows.push(row);
        }
        if rows.is_empty() {
            return Err("input contains no blocks".into());
        }
        Ok(Self { v, k, rows, masks })
    }

    fn permute(&self, new_label: &[usize], new_to_old_row: &[usize]) -> Self {
        let rows: Vec<Vec<usize>> = new_to_old_row
            .iter()
            .map(|&index| {
                let mut row: Vec<usize> = self.rows[index].iter().map(|&p| new_label[p]).collect();
                row.sort_unstable();
                row
            })
            .collect();
        let masks = rows.iter().map(|row| row_mask(row)).collect();
        Self { v: self.v, k: self.k, rows, masks }
    }
}

fn row_mask(row: &[usize]) -> u128 {
    row.iter().fold(0, |mask, &p| mask | (1 << p))
}

// Rank unordered triples by their largest point, then their middle point.
fn choose2(n: usize) -> usize {
    n * n.saturating_sub(1) / 2
}

fn choose3(n: usize) -> usize {
    n * n.saturating_sub(1) * n.saturating_sub(2) / 6
}

fn triple_index(a: usize, b: usize, c: usize) -> usize {
    let mut triple = [a, b, c];
    triple.sort_unstable();
    choose3(triple[2]) + choose2(triple[1]) + triple[0]
}

fn coverage_counts(cover: &Cover) -> Vec<usize> {
    let mut counts = vec![0; choose3(cover.v)];
    for row in &cover.rows {
        for (i, &a) in row.iter().enumerate() {
            for (j, &b) in row.iter().enumerate().skip(i + 1) {
                for &c in &row[j + 1..] {
                    counts[choose3(c) + choose2(b) + a] += 1;
                }
            }
        }
    }
    counts
}

#[derive(Clone, Copy, Debug, Eq, Hash, PartialEq)]
struct Swap {
    removed: u128,
    added: u128,
}

impl Swap {
    fn new(removed: u128, added: u128) -> Self {
        Self { removed, added }
    }

    fn apply(self, original: u128) -> u128 {
        (original & !self.removed) | self.added
    }
}

#[derive(Default)]
struct Counts {
    attempted: u64,
    excluded: u64,
    histogram: Vec<u64>,
}

impl Counts {
    fn record(&mut self, uncovered: usize, swap: Swap, duplicates: &HashSet<Swap>) -> bool {
        self.attempted += 1;
        if !duplicates.is_empty() && duplicates.contains(&swap) {
            self.excluded += 1;
            return false;
        }
        if self.histogram.len() <= uncovered {
            self.histogram.resize(uncovered + 1, 0);
        }
        self.histogram[uncovered] += 1;
        true
    }

    fn absorb(&mut self, other: &Self) {
        self.attempted += other.attempted;
        self.excluded += other.excluded;
        if self.histogram.len() < other.histogram.len() {
            self.histogram.resize(other.histogram.len(), 0);
        }
        for (combined, count) in self.histogram.iter_mut().zip(&other.histogram) {
            *combined += count;
        }
    }

    fn min(&self) -> Option<usize> {
        self.histogram.iter().position(|&count| count != 0)
    }

    fn admissible(&self) -> u64 {
        self.histogram.iter().sum()
    }

    fn at(&self, uncovered: usize) -> u64 {
        self.histogram.get(uncovered).copied().unwrap_or(0)
    }

    fn improved(&self, baseline: usize) -> u64 {
        self.histogram.iter().take(baseline).sum()
    }

    fn same(&self, other: &Self) -> bool {
        self.attempted == other.attempted
            && self.excluded == other.excluded
            && self.histogram == other.histogram
    }
}

#[derive(Default)]
struct ResultForDistance {
    counts: Counts,
    best: Option<(usize, Swap)>,
}

impl ResultForDistance {
    fn record(&mut self, uncovered: usize, swap: Swap, duplicates: &HashSet<Swap>) {
        if self.counts.record(uncovered, swap, duplicates)
            && self.best.map_or(true, |(minimum, _)| uncovered < minimum)
        {
            self.best = Some((uncovered, swap));
        }
    }
}

struct Analysis {
    baseline: usize,
    rows: Vec<[ResultForDistance; 2]>,
    total: [Counts; 2],
}

struct OutsidePair {
    x: usize,
    y: usize,
    missing_at: u128,
    points: u128,
}

fn analyze(cover: &Cover) -> Analysis {
    let counts = coverage_counts(cover);
    let baseline = counts.iter().filter(|&&count| count == 0).count();
    let rows: Vec<_> = (0..cover.rows.len())
        .map(|index| analyze_row(cover, index, &counts, baseline))
        .collect();
    let mut total = [Counts::default(), Counts::default()];
    let outside_count = cover.v - cover.k;
    let expected = [cover.k * outside_count, choose2(cover.k) * choose2(outside_count)];
    for row in &rows {
        for (distance, result) in row.iter().enumerate() {
            let counts = &result.counts;
            assert_eq!(counts.attempted, expected[distance] as u64);
            assert_eq!(counts.attempted, counts.excluded + counts.admissible());
            assert_eq!(counts.min(), result.best.map(|(value, _)| value));
            total[distance].absorb(counts);
        }
    }
    Analysis { baseline, rows, total }
}

fn analyze_row(cover: &Cover, index: usize, counts: &[usize], baseline: usize) -> [ResultForDistance; 2] {
    let inside = &cover.rows[index];
    let k = cover.k;
    let original = cover.masks[index];
    let outside: Vec<usize> = (0..cover.v).filter(|&p| original & (1 << p) == 0).collect();
    let mut lost_at = vec![0; k];
    let mut lost_at_both = vec![0; k * k];
    for (i, &a) in inside.iter().enumerate() {
        for (j, &b) in inside.iter().enumerate().skip(i + 1) {
            for (l, &c) in inside.iter().enumerate().skip(j + 1) {
                if counts[triple_index(a, b, c)] == 1 {
                    for p in [i, j, l] {
                        lost_at[p] += 1;
                    }
                    for (p, q) in [(i, j), (i, l), (j, l)] {
                        lost_at_both[p * k + q] += 1;
                    }
                }
            }
        }
    }

    let mut missing_with_x = vec![0; outside.len()];
    let mut missing_with_x_at = vec![0; outside.len() * k];
    let mut missing_with_x_at_both = vec![false; outside.len() * k * k];
    for (x, &point) in outside.iter().enumerate() {
        for (i, &a) in inside.iter().enumerate() {
            for (j, &b) in inside.iter().enumerate().skip(i + 1) {
                if counts[triple_index(point, a, b)] == 0 {
                    missing_with_x[x] += 1;
                    missing_with_x_at[x * k + i] += 1;
                    missing_with_x_at[x * k + j] += 1;
                    missing_with_x_at_both[(x * k + i) * k + j] = true;
                }
            }
        }
    }

    let mut pairs = Vec::with_capacity(choose2(outside.len()));
    for (x, &a) in outside.iter().enumerate() {
        for (y, &b) in outside.iter().enumerate().skip(x + 1) {
            let mut missing_at = 0;
            for (i, &c) in inside.iter().enumerate() {
                if counts[triple_index(a, b, c)] == 0 {
                    missing_at |= 1u128 << i;
                }
            }
            pairs.push(OutsidePair { x, y, missing_at, points: (1 << a) | (1 << b) });
        }
    }

    // A replacement duplicates another block exactly when both set differences match.
    let duplicates: HashSet<_> = cover.masks.iter().copied().filter_map(|other| {
        let removed = original & !other;
        if (1..=2).contains(&removed.count_ones()) {
            Some(Swap::new(removed, other & !original))
        } else {
            None
        }
    }).collect();

    let mut one = ResultForDistance::default();
    let mut two = ResultForDistance::default();
    let mut gain_with_x = vec![0; outside.len()];
    for (i, &a) in inside.iter().enumerate() {
        for (x, &point) in outside.iter().enumerate() {
            let gain = missing_with_x[x] - missing_with_x_at[x * k + i];
            let swap = Swap::new(1 << a, 1 << point);
            one.record(baseline + lost_at[i] - gain, swap, &duplicates);
        }
        for (j, &b) in inside.iter().enumerate().skip(i + 1) {
            let lost = lost_at[i] + lost_at[j] - lost_at_both[i * k + j];
            for x in 0..outside.len() {
                let shared = missing_with_x_at_both[(x * k + i) * k + j] as usize;
                gain_with_x[x] = missing_with_x[x] + shared
                    - missing_with_x_at[x * k + i] - missing_with_x_at[x * k + j];
            }
            let retained = !((1u128 << i) | (1u128 << j));
            let removed = (1 << a) | (1 << b);
            for pair in &pairs {
                let gain = gain_with_x[pair.x] + gain_with_x[pair.y]
                    + (pair.missing_at & retained).count_ones() as usize;
                two.record(baseline + lost - gain, Swap::new(removed, pair.points), &duplicates);
            }
        }
    }
    [one, two]
}

// Direct recount with triple masks and block containment. This avoids the
// multiplicity table, triple rank, and delta calculation in the main checker.
fn direct_uncovered(v: usize, blocks: &[u128]) -> usize {
    let mut uncovered = 0;
    for a in 0..v {
        for b in a + 1..v {
            for c in b + 1..v {
                let triple = (1 << a) | (1 << b) | (1 << c);
                if !blocks.iter().any(|&block| block & triple == triple) {
                    uncovered += 1;
                }
            }
        }
    }
    uncovered
}

// For tiny universes, try every block mask, including candidates that the
// optimized enumeration must reject. Recompute complete coverage per move.
fn tiny_oracle(cover: &Cover, row_index: usize) -> [Counts; 2] {
    assert!(cover.v <= 10);
    let mut result = [Counts::default(), Counts::default()];
    let mut blocks = cover.masks.clone();
    for candidate in 0..(1u128 << cover.v) {
        if candidate.count_ones() as usize != cover.k {
            continue;
        }
        let change = (candidate ^ cover.masks[row_index]).count_ones() / 2;
        if !(1..=2).contains(&change) {
            continue;
        }
        let counts = &mut result[(change - 1) as usize];
        counts.attempted += 1;
        if cover.masks.contains(&candidate) {
            counts.excluded += 1;
            continue;
        }
        blocks[row_index] = candidate;
        let uncovered = direct_uncovered(cover.v, &blocks);
        if counts.histogram.len() <= uncovered {
            counts.histogram.resize(uncovered + 1, 0);
        }
        counts.histogram[uncovered] += 1;
    }
    result
}

fn check_permutation(cover: &Cover, analysis: &Analysis, label_map: &[usize], row_map: &[usize]) {
    let control = analyze(&cover.permute(label_map, row_map));
    assert_eq!(control.baseline, analysis.baseline);
    for distance in 0..2 {
        assert!(control.total[distance].same(&analysis.total[distance]));
        for (new_row, &old_row) in row_map.iter().enumerate() {
            assert!(control.rows[new_row][distance].counts.same(&analysis.rows[old_row][distance].counts));
        }
    }
}

fn run_permutation_controls(cover: &Cover, analysis: &Analysis) {
    let identity_labels: Vec<_> = (0..cover.v).collect();
    let identity_rows: Vec<_> = (0..cover.rows.len()).collect();
    let reversed_labels: Vec<_> = (0..cover.v).rev().collect();
    let reordered_rows: Vec<_> = (0..cover.rows.len()).rev().collect();
    check_permutation(cover, analysis, &reversed_labels, &identity_rows);
    check_permutation(cover, analysis, &identity_labels, &reordered_rows);
}

fn self_test() {
    assert!(Cover::parse(4, 3, "1 2 2").is_err());
    assert!(Cover::parse(4, 3, "1 2 3\n2 3 1").is_err());
    assert!(Cover::parse(4, 3, "0 2 3").is_err());
    assert!(Cover::parse(4, 3, "1 2 5").is_err());
    assert!(Cover::parse(4, 3, "1 2 3 4").is_err());
    assert!(Cover::parse(4, 3, "\n").is_err());
    let fixtures = [
        Cover::parse(3, 3, "1 2 3\n").unwrap(),
        Cover::parse(4, 3, "1 2 3").unwrap(),
        Cover::parse(4, 3, "1 2 3\n1 2 4\n1 3 4\n2 3 4").unwrap(),
        Cover::parse(6, 3, "1 2 3\n1 2 4\n1 4 5\n6 4 5").unwrap(),
        Cover::parse(7, 4, "1 2 3 4\n1 3 5 6\n2 4 6 7\n3 4 5 7").unwrap(),
        Cover::parse(8, 5, "1 2 3 4 5\n1 3 5 6 8\n2 3 4 7 8\n3 4 5 6 8").unwrap(),
    ];
    for cover in &fixtures {
        let analysis = analyze(cover);
        assert_eq!(analysis.baseline, direct_uncovered(cover.v, &cover.masks));
        for (index, row) in analysis.rows.iter().enumerate() {
            let expected = tiny_oracle(cover, index);
            for (result, oracle) in row.iter().zip(expected.iter()) {
                assert!(result.counts.same(oracle));
            }
        }
        check_witnesses(cover, &analysis);
        run_permutation_controls(cover, &analysis);
    }
    let saturated = analyze(&fixtures[2]);
    assert_eq!(saturated.total[0].attempted, 12);
    assert_eq!(saturated.total[0].excluded, 12);
    assert_eq!(saturated.total[0].min(), None);
    let mixed = analyze(&fixtures[3]);
    assert!(mixed.total[0].excluded > 0);
    assert!(mixed.total[1].excluded > 0);
    println!("self_test=pass fixtures={} parser_reject_cases=6", fixtures.len());
}

fn best_witness(analysis: &Analysis, distance: usize) -> Option<(usize, usize, Swap)> {
    analysis.rows.iter().enumerate()
        .filter_map(|(index, row)| row[distance].best.map(|(value, swap)| (value, index, swap)))
        .min_by_key(|&(value, index, _)| (value, index))
}

fn check_witnesses(cover: &Cover, analysis: &Analysis) {
    assert_eq!(analysis.baseline, direct_uncovered(cover.v, &cover.masks));
    for distance in 0..2 {
        assert_eq!(analysis.total[distance].min(), best_witness(analysis, distance).map(|(value, _, _)| value));
        if let Some((expected, index, swap)) = best_witness(analysis, distance) {
            let original = cover.masks[index];
            let replacement = swap.apply(original);
            assert_eq!((original ^ replacement).count_ones(), 2 * (distance as u32 + 1));
            assert_eq!(replacement.count_ones() as usize, cover.k);
            assert!(!cover.masks.contains(&replacement));
            let mut changed = cover.masks.clone();
            changed[index] = replacement;
            assert_eq!(expected, direct_uncovered(cover.v, &changed));
        }
    }
}

fn print_counts(scope: &str, swap_size: &str, counts: &Counts, baseline: usize) {
    let minimum = counts.min();
    let min_label = minimum.map_or("none".to_string(), |value| value.to_string());
    let minimizing = minimum.map_or(0, |value| counts.at(value));
    println!("{scope}\t{swap_size}\t{}\t{}\t{}\t{}\t{}\t{}\t{}",
        counts.attempted, counts.excluded, counts.admissible(), min_label,
        minimizing, counts.improved(baseline), counts.at(baseline));
}

fn points(v: usize, mask: u128) -> String {
    (0..v).filter(|&p| (1 << p) & mask != 0)
        .map(|p| (p + 1).to_string()).collect::<Vec<_>>().join(",")
}

fn print_report(cover: &Cover, analysis: &Analysis, controls: bool) {
    println!("format=one-block-neighborhood-v1 v={} k={} blocks={} label_base=1", cover.v, cover.k, cover.rows.len());
    println!("triples={} covered={} baseline_uncovered={} baseline_recount=pass", choose3(cover.v), choose3(cover.v) - analysis.baseline, analysis.baseline);
    println!("scope\tswap_size\tattempted\tduplicate_excluded\tadmissible\tminimum_uncovered\tminimizing\tstrictly_improving\tequal_to_baseline");
    let mut combined = Counts::default();
    for (distance, counts) in analysis.total.iter().enumerate() {
        print_counts("all", &(distance + 1).to_string(), counts, analysis.baseline);
        combined.absorb(counts);
    }
    print_counts("all", "1-or-2", &combined, analysis.baseline);
    for (index, results) in analysis.rows.iter().enumerate() {
        for (distance, result) in results.iter().enumerate() {
            print_counts(&format!("row-{}", index + 1), &(distance + 1).to_string(), &result.counts, analysis.baseline);
        }
    }
    for distance in 0..2 {
        if let Some((uncovered, index, swap)) = best_witness(analysis, distance) {
            println!("witness swap_size={} row={} removed={} added={} uncovered={} recount=pass",
                distance + 1, index + 1, points(cover.v, swap.removed), points(cover.v, swap.added), uncovered);
        }
        for (uncovered, count) in analysis.total[distance].histogram.iter().enumerate().filter(|&(_, &count)| count > 0) {
            println!("histogram swap_size={} uncovered={} admissible={}", distance + 1, uncovered, count);
        }
    }
    if controls {
        println!("control_label_reversal=pass control_row_reversal=pass control_scope=full_row_histograms_and_counts");
    }
}

fn run() -> Result<(), String> {
    let args: Vec<_> = env::args().skip(1).collect();
    if args.len() == 1 && args[0] == "--self-test" {
        self_test();
        return Ok(());
    }
    if !(args.len() == 3 || (args.len() == 4 && args[3] == "--controls")) {
        return Err("usage: verify <v> <k> <input> [--controls] | verify --self-test".into());
    }
    let v = args[0].parse().map_err(|_| "v must be an integer")?;
    let k = args[1].parse().map_err(|_| "k must be an integer")?;
    let input = fs::read_to_string(Path::new(&args[2])).map_err(|error| format!("{}: {error}", args[2]))?;
    let cover = Cover::parse(v, k, &input)?;
    let analysis = analyze(&cover);
    check_witnesses(&cover, &analysis);
    let controls = args.len() == 4;
    if controls {
        run_permutation_controls(&cover, &analysis);
    }
    print_report(&cover, &analysis, controls);
    Ok(())
}

fn main() -> ExitCode {
    if let Err(error) = run() {
        eprintln!("error: {error}");
        return ExitCode::FAILURE;
    }
    ExitCode::SUCCESS
}
