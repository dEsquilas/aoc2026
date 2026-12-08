use std::collections::{HashMap, HashSet};
use std::fs;
use std::thread;

type Point = (i64, i64);
type Fixed = HashMap<String, Point>;

struct Input {
    fixed: Fixed,
    between: Vec<(String, String, String)>,
    froms: Vec<(String, i64, i64, String)>,
}

// How a step computes current from the coords of nxt (n) and extra (e)
enum Rule {
    // n + (dx, dy)
    Offset(i64, i64),
    // midpoint of n and e
    Mid,
    // 2 * n - e
    Mirror,
}

impl Rule {
    fn compute(&self, n: Point, e: Option<Point>) -> Point {
        match *self {
            Rule::Offset(dx, dy) => (n.0 + dx, n.1 + dy),
            Rule::Mid => half(n, e.unwrap()),
            Rule::Mirror => {
                let e = e.unwrap();
                (2 * n.0 - e.0, 2 * n.1 - e.1)
            }
        }
    }
}

// current = rule(coords of nxt, coords of extra)
struct Step {
    current: String,
    text: String,
    nxt: String,
    extra: Option<String>,
    rule: Rule,
}

// Split lines into fixed coords ("is at"), betweens ("is between X and Y") and froms ("is +dx,+dy from X")
fn read_input(path: &str) -> Input {
    let text = fs::read_to_string(path).unwrap_or_else(|e| panic!("{path}: {e}"));
    let mut fixed = HashMap::new();
    let mut between = Vec::new();
    let mut froms = Vec::new();

    for line in text.lines().map(str::trim) {
        if let Some((name, coords)) = line.split_once(" is at ") {
            let (x, y) = coords.split_once(',').unwrap();
            fixed.insert(name.to_string(), (x.parse().unwrap(), y.parse().unwrap()));
        } else if let Some((name, right)) = line.split_once(" is between ") {
            let (a, b) = right.split_once(" and ").unwrap();
            between.push((name.to_string(), a.to_string(), b.to_string()));
        } else if line.contains(" from ") {
            let (name, right) = line.split_once(" is ").unwrap();
            let (offset, r) = right.split_once(" from ").unwrap();
            let (dx, dy) = offset.split_once(',').unwrap();
            froms.push((name.to_string(), dx.parse().unwrap(), dy.parse().unwrap(), r.to_string()));
        }
    }

    Input { fixed, between, froms }
}

fn half(a: Point, b: Point) -> Point {
    ((a.0 + b.0).div_euclid(2), (a.1 + b.1).div_euclid(2))
}

// Backtracking: try every definition of current and every item that references it, handing each path to a known point,
// one by one, to on_path. Stops as soon as on_path accepts one (returns true).
fn walk_back(
    current: &str,
    inp: &Input,
    fixed: &mut Fixed,
    seen: &mut HashSet<String>,
    blocked: &HashSet<String>,
    path: &mut Vec<Step>,
    on_path: &mut dyn FnMut(&mut Fixed, &[Step]) -> bool,
) -> bool {
    if fixed.contains_key(current) {
        return on_path(fixed, path);
    }

    let step = |text: String, nxt: &String, extra: Option<&String>, rule: Rule| Step {
        current: current.to_string(),
        text,
        nxt: nxt.clone(),
        extra: extra.cloned(),
        rule,
    };

    let mut options = Vec::new();
    for (name, dx, dy, r) in &inp.froms {
        if name == current {
            options.push(step(format!("{current} is {dx:+},{dy:+} from {r}"), r, None, Rule::Offset(*dx, *dy)));
        }
    }
    for (name, a, b) in &inp.between {
        if name == current {
            for (nxt, extra) in [(a, b), (b, a)] {
                options.push(step(format!("{current} is between {a} and {b}"), nxt, Some(extra), Rule::Mid));
            }
        }
    }
    for (name, dx, dy, r) in &inp.froms {
        if r == current {
            options.push(step(format!("{current} is {:+},{:+} from {name}", -dx, -dy), name, None, Rule::Offset(-dx, -dy)));
        }
    }
    for (name, a, b) in &inp.between {
        if a == current || b == current {
            let other = if a == current { b } else { a };
            options.push(step(format!("{current} is {other} mirrored across {name}"), name, Some(other), Rule::Mirror));
        }
    }

    for option in options {
        if seen.contains(&option.nxt) || option.extra.as_ref().is_some_and(|e| blocked.contains(e)) {
            continue;
        }
        let nxt = option.nxt.clone();
        seen.insert(nxt.clone());
        path.push(option);
        let done = walk_back(&nxt, inp, fixed, seen, blocked, path, on_path);
        path.pop();
        // nxt is free again for the other paths
        seen.remove(&nxt);
        if done {
            return true;
        }
    }

    false
}

// Find a path from point to a known one, then rebuild it backwards; any extra point a step needs is located the same way.
// blocked holds the points being located higher up, so a nested search never goes through them.
// If an extra point can't be located, go back and try the next path
fn locate(point: &str, inp: &Input, fixed: &mut Fixed, blocked: &HashSet<String>) -> Option<Point> {
    if let Some(&p) = fixed.get(point) {
        return Some(p);
    }
    if blocked.contains(point) {
        return None;
    }

    let mut blocked = blocked.clone();
    blocked.insert(point.to_string());
    let mut seen = blocked.clone();

    let mut rebuild = |fixed: &mut Fixed, path: &[Step]| -> bool {
        for step in path {
            println!("{}", step.text);
        }
        let end = &path.last().unwrap().nxt;
        println!("{end} is at {:?}", fixed[end]);

        for step in path.iter().rev() {
            let mut e = None;
            if let Some(extra) = &step.extra {
                e = locate(extra, inp, fixed, &blocked);
                if e.is_none() {
                    println!("{extra} can't be located, trying another path for {point}");
                    return false;
                }
            }
            let p = step.rule.compute(fixed[&step.nxt], e);
            fixed.insert(step.current.clone(), p);
        }
        true
    };

    if walk_back(point, inp, fixed, &mut seen, &blocked, &mut Vec::new(), &mut rebuild) {
        return fixed.get(point).copied();
    }

    println!("No known point found going back from {point}");
    None
}

fn day_07(path: &str) -> (Point, Option<Point>) {
    let inp = read_input(path);
    let mut fixed = inp.fixed.clone();

    // Resolve froms and betweens until an iteration adds nothing new
    loop {
        let before = fixed.len();

        for (name, dx, dy, r) in &inp.froms {
            if !fixed.contains_key(name) {
                if let Some(&(x, y)) = fixed.get(r) {
                    fixed.insert(name.clone(), (x + dx, y + dy));
                }
            }
        }

        for (name, a, b) in &inp.between {
            if !fixed.contains_key(name) {
                if let (Some(&pa), Some(&pb)) = (fixed.get(a), fixed.get(b)) {
                    fixed.insert(name.clone(), half(pa, pb));
                }
            }
        }

        if fixed.len() == before {
            break;
        }
    }

    let x = locate("X", &inp, &mut fixed, &HashSet::new());

    (fixed["SHOVEL"], x)
}

fn run() {
    assert_eq!(day_07("test.txt"), ((10185, 13797), None));

    let (p1, p2) = day_07("input.txt");

    println!("Part 1:  {p1:?}");
    println!("Part 2:  {}", p2.map_or("0".to_string(), |p| format!("{p:?}")));
}

fn main() {
    // Deep recursion in walk_back/locate: run on a thread with a big stack
    thread::Builder::new()
        .stack_size(1 << 30)
        .spawn(run)
        .unwrap()
        .join()
        .unwrap();
}
