use std::fs;
use std::sync::atomic::{AtomicBool, AtomicUsize, Ordering::Relaxed};
use std::thread;

const COLORS: &[u8] = b"roygbv";
const WILDCARD: u8 = u8::MAX;
const TOP_DIGITS: usize = 3;
const PARALLEL_FROM: usize = 9;

fn read_input(path: &str) -> Vec<Vec<u8>> {
    fs::read_to_string(path)
        .unwrap_or_else(|e| panic!("{path}: {e}"))
        .lines()
        .map(str::trim)
        .filter(|l| !l.is_empty())
        .map(|l| {
            l.bytes()
                .map(|c| match c {
                    b'?' => WILDCARD,
                    _ => COLORS.iter().position(|&x| x == c).expect("color desconocido") as u8,
                })
                .collect()
        })
        .collect()
}

fn worst_mismatch(line: &[u8], pattern: &[u8]) -> Option<usize> {
    let last = pattern.len() - 1;
    let mut worst = None;
    let mut j = 0;
    for &c in line {
        if c != WILDCARD && c != pattern[j] {
            if j == last {
                return Some(j);
            }
            if worst.map_or(true, |w| j > w) {
                worst = Some(j);
            }
        }
        j += 1;
        if j == pattern.len() {
            j = 0;
        }
    }
    worst
}

fn search_chunk(line: &[u8], length: usize, top: &[u8], stop: &AtomicBool) -> bool {
    let free = length - top.len();
    let mut pattern = vec![0u8; length];
    pattern[free..].copy_from_slice(top);

    let mut steps = 0u32;
    loop {
        steps = steps.wrapping_add(1);
        if steps % 1024 == 0 && stop.load(Relaxed) {
            return false;
        }

        let Some(j) = worst_mismatch(line, &pattern) else {
            return true;
        };
        if j >= free {
            return false;
        }

        pattern[..j].fill(0);
        let mut p = j;
        loop {
            pattern[p] += 1;
            if pattern[p] < 6 {
                break;
            }
            pattern[p] = 0;
            p += 1;
            if p == free {
                return false;
            }
        }
    }
}

fn solve(line: &[u8]) -> usize {
    let threads = thread::available_parallelism().map(|n| n.get()).unwrap_or(1);

    for length in 1..=line.len() {
        if length < PARALLEL_FROM {
            if search_chunk(line, length, &[], &AtomicBool::new(false)) {
                return length;
            }
            continue;
        }

        let chunks = 6usize.pow(TOP_DIGITS as u32);
        let next = AtomicUsize::new(0);
        let found = AtomicBool::new(false);

        thread::scope(|s| {
            for _ in 0..threads {
                s.spawn(|| {
                    let mut top = [0u8; TOP_DIGITS];
                    while !found.load(Relaxed) {
                        let chunk = next.fetch_add(1, Relaxed);
                        if chunk >= chunks {
                            break;
                        }
                        let mut n = chunk;
                        for d in top.iter_mut() {
                            *d = (n % 6) as u8;
                            n /= 6;
                        }
                        if search_chunk(line, length, &top, &found) {
                            found.store(true, Relaxed);
                        }
                    }
                });
            }
        });

        if found.load(Relaxed) {
            return length;
        }
    }

    line.len()
}

fn day_4_p1(path: &str) -> usize {
    read_input(path).iter().map(|l| solve(l)).sum()
}

fn day_4_p2(path: &str) -> usize {
    solve(&read_input(path).concat())
}

fn main() {
    assert_eq!(day_4_p1("testp1.txt"), 16);
    assert_eq!(day_4_p2("testp2.txt"), 16);

    let p1 = day_4_p1("input.txt");
    let p2 = day_4_p2("input.txt");

    println!("Part 1:  {p1}");
    println!("Part 2:  {p2}");
}
