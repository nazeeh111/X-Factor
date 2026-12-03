use std::collections::BTreeMap;
use std::env;
use std::fs;
use std::time::Instant;

type Triple = [usize; 3];
type Witness = (Vec<usize>, Vec<usize>);

fn edge_id(vertex: usize, axis: usize, dimension: usize) -> usize {
    (vertex & !(1 << axis)) * dimension + axis
}

fn read_edges(path: &str, dimension: usize) -> Result<Vec<bool>, String> {
    let vertices = 1 << dimension;
    let mut present = vec![false; vertices * dimension];
    let text = fs::read_to_string(path).map_err(|err| err.to_string())?;
    for line in text.lines() {
        let entries: Vec<_> = line.split_whitespace().collect();
        if entries.len() != 2
            || entries
                .iter()
                .any(|entry| !entry.bytes().all(|byte| byte.is_ascii_digit()))
        {
            return Err("edge lines require two unsigned integer endpoints".into());
        }
        let u = entries[0].parse::<usize>().map_err(|err| err.to_string())?;
        let v = entries[1].parse::<usize>().map_err(|err| err.to_string())?;
        let difference = u ^ v;
        if u.max(v) >= vertices || difference.count_ones() != 1 {
            return Err("endpoints must be adjacent cube vertices".into());
        }
        let edge = edge_id(u, difference.trailing_zeros() as usize, dimension);
        if present[edge] {
            return Err("duplicate edge".into());
        }
        present[edge] = true;
    }
    Ok(present)
}

fn cube(dimension: usize) -> Vec<Vec<Triple>> {
    let vertices = 1 << dimension;
    let mut incident = vec![Vec::new(); vertices * dimension];
    for vertex in 0..vertices {
        for axis in 0..dimension {
            let step = 1 << axis;
            if vertex & step != 0 {
                continue;
            }
            incident[edge_id(vertex, axis, dimension)] = (0..dimension)
                .filter(|&side| side != axis)
                .map(|side| {
                    [
                        edge_id(vertex, side, dimension),
                        edge_id(vertex ^ step, side, dimension),
                        edge_id(vertex ^ (1 << side), axis, dimension),
                    ]
                })
                .collect();
        }
    }
    incident
}

fn group_patterns(
    groups: &mut BTreeMap<Vec<usize>, Vec<usize>>,
    blockers: &[Triple],
    pattern: &mut Vec<usize>,
    addition: usize,
) {
    if let Some((blocker, remaining)) = blockers.split_first() {
        for &edge in blocker {
            pattern.push(edge);
            group_patterns(groups, remaining, pattern, addition);
            pattern.pop();
        }
    } else {
        let mut key = pattern.clone();
        key.sort_unstable();
        groups.entry(key).or_default().push(addition);
    }
}

fn combinations(
    edges: &[usize],
    remaining: usize,
    selected: &mut Vec<usize>,
    visit: &mut impl FnMut(&[usize]),
) {
    if remaining == 0 {
        visit(selected);
    } else if remaining <= edges.len() {
        for index in 0..=edges.len() - remaining {
            selected.push(edges[index]);
            combinations(&edges[index + 1..], remaining - 1, selected, visit);
            selected.pop();
        }
    }
}

#[derive(Default)]
struct ResultClass {
    checked: usize,
    valid: usize,
    first: Option<Witness>,
}

impl ResultClass {
    fn witness_json(&self) -> String {
        match &self.first {
            Some((removed, added)) => format!("[{removed:?}, {added:?}]"),
            None => "null".into(),
        }
    }
}

fn solve(dimension: usize, radius: usize, present: &[bool]) -> Result<String, String> {
    let incident = cube(dimension);
    let mut groups = BTreeMap::new();
    let mut min_blockers = dimension;
    for (edge, squares) in incident.iter().enumerate() {
        if squares.is_empty() {
            continue;
        }
        let blockers: Vec<_> = squares
            .iter()
            .copied()
            .filter(|triple| triple.iter().all(|&other| present[other]))
            .collect();
        if present[edge] {
            if !blockers.is_empty() {
                return Err("input contains a square".into());
            }
            continue;
        }
        min_blockers = min_blockers.min(blockers.len());
        if blockers.len() == radius {
            group_patterns(&mut groups, &blockers, &mut Vec::with_capacity(radius), edge);
        }
    }
    if min_blockers < radius {
        return Err("some absent edge has fewer blockers than the requested radius".into());
    }

    let mut equal = ResultClass::default();
    let mut improving = ResultClass::default();
    let present_edges = present.iter().filter(|&&contains| contains).count();
    let mut working = present.to_vec();
    for (removed, available) in &groups {
        if available.len() < radius {
            continue;
        }
        for &edge in removed {
            working[edge] = false;
        }
        for (added_count, class) in [(radius, &mut equal), (radius + 1, &mut improving)] {
            combinations(
                available,
                added_count,
                &mut Vec::with_capacity(added_count),
                &mut |added| {
                    class.checked += 1;
                    for &edge in added {
                        working[edge] = true;
                    }
                    let formed_square = added.iter().any(|&edge| {
                        incident[edge]
                            .iter()
                            .any(|triple| triple.iter().all(|&other| working[other]))
                    });
                    for &edge in added {
                        working[edge] = false;
                    }
                    if !formed_square {
                        class.valid += 1;
                        if class.first.is_none() {
                            class.first = Some((removed.clone(), added.to_vec()));
                        }
                    }
                },
            );
        }
        for &edge in removed {
            working[edge] = true;
        }
    }

    Ok(format!(
        concat!(
            "{{\"dimension\":{},\"radius\":{},\"present_edges\":{},\"min_blockers\":{},",
            "\"deletion_patterns\":{},\"checked_equal_subsets\":{},\"checked_improving_subsets\":{},",
            "\"equal_subsets\":{},\"improving_subsets\":{},\"first_equal\":{},\"first_improving\":{}}}"
        ),
        dimension,
        radius,
        present_edges,
        min_blockers,
        groups.len(),
        equal.checked,
        improving.checked,
        equal.valid,
        improving.valid,
        equal.witness_json(),
        improving.witness_json()
    ))
}

fn run() -> Result<(), String> {
    let args: Vec<_> = env::args().collect();
    if !(4..=5).contains(&args.len()) {
        return Err("usage: exchange DIMENSION RADIUS EDGEFILE [REPETITIONS]".into());
    }
    let parse = |value: &str| value.parse::<usize>().map_err(|err| err.to_string());
    let dimension = parse(&args[1])?;
    let radius = parse(&args[2])?;
    let repetitions = args.get(4).map_or(Ok(1), |value| parse(value))?;
    if !(2..=8).contains(&dimension) || !(1..=3).contains(&radius) || repetitions == 0 {
        return Err("require dimension 2–8, radius 1–3, and positive repetitions".into());
    }

    let present = read_edges(&args[3], dimension)?;
    let mut result = String::new();
    let mut timings = Vec::with_capacity(repetitions);
    for _ in 0..repetitions {
        let started = Instant::now();
        result = solve(dimension, radius, &present)?;
        timings.push(started.elapsed().as_secs_f64() * 1000.0);
    }
    println!("{{\"result\":{result},\"solve_ms\":{timings:?}}}");
    Ok(())
}

fn main() {
    if let Err(err) = run() {
        eprintln!("{err}");
        std::process::exit(1);
    }
}
