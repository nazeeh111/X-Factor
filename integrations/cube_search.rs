//! Ordered bounded search for the cube_search research capability.
use std::{env, process::ExitCode};

fn search(target: i64, radius: i64) -> (Option<[i64; 3]>, usize) {
    let cubes: Vec<i64> = (-radius..=radius).map(|x| x.pow(3)).collect();
    let mut pairs = 0;
    for (a, &first) in cubes.iter().enumerate() {
        let mut c = cubes.len() - 1;
        for (b, &second) in cubes.iter().enumerate().skip(a) {
            pairs += 1;
            // For a fixed a, the required third cube only decreases as b rises.
            let needed = target - first - second;
            while c > b && cubes[c] > needed {
                c -= 1;
            }
            if c >= b && cubes[c] == needed {
                let triple = [a, b, c].map(|i| i as i64 - radius);
                return (Some(triple), pairs);
            }
        }
    }
    (None, pairs)
}

fn main() -> ExitCode {
    let mut args = env::args().skip(1);
    let n = args.next().and_then(|arg| arg.parse::<i64>().ok());
    let radius = args.next().and_then(|arg| arg.parse::<i64>().ok());
    if let (Some(n), Some(r @ 0..=500), None) = (n, radius, args.next()) {
        // Python handles arbitrary precision targets outside this feasible interval.
        if (-3 * r.pow(3)..=3 * r.pow(3)).contains(&n) {
            let (witness, pairs) = search(n, r);
            match witness {
                Some([a, b, c]) => println!("[[{a},{b},{c}],{pairs}]"),
                None => println!("[null,{pairs}]"),
            }
            return ExitCode::SUCCESS;
        }
    }
    eprintln!("expected a target within ±3r³ and an integer radius r from 0 through 500");
    ExitCode::from(2)
}
