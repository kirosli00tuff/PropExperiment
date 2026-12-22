//! The last lines the API child wrote (stdout after its hello, and stderr), kept in memory only and
//! shown on the error page (never written to disk).

use std::collections::VecDeque;
use std::sync::{Arc, Mutex};

pub const TAIL_LINES: usize = 40;
pub const LINE_CHARS: usize = 400;

#[derive(Clone, Default)]
pub struct Tail {
    lines: Arc<Mutex<VecDeque<String>>>,
}

impl Tail {
    pub fn new() -> Tail {
        Tail::default()
    }

    pub fn push(&self, line: &str) {
        let line = line.trim_end_matches(['\n', '\r']);
        let kept: String = if line.chars().count() > LINE_CHARS {
            line.chars().take(LINE_CHARS).chain("...".chars()).collect()
        } else {
            line.to_string()
        };
        let mut lines = self.lines.lock().unwrap_or_else(|p| p.into_inner());
        if lines.len() == TAIL_LINES {
            lines.pop_front();
        }
        lines.push_back(kept);
    }

    pub fn snapshot(&self) -> Vec<String> {
        self.lines
            .lock()
            .unwrap_or_else(|p| p.into_inner())
            .iter()
            .cloned()
            .collect()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn keeps_the_last_40_lines() {
        let tail = Tail::new();
        for i in 0..100 {
            tail.push(&format!("line {i}\n"));
        }
        let lines = tail.snapshot();
        assert_eq!(lines.len(), TAIL_LINES);
        assert_eq!(lines.first().unwrap(), "line 60");
        assert_eq!(lines.last().unwrap(), "line 99");
    }

    #[test]
    fn long_lines_are_cut() {
        let tail = Tail::new();
        tail.push(&"é".repeat(1000));
        let line = &tail.snapshot()[0];
        assert_eq!(line.chars().count(), LINE_CHARS + 3);
        assert!(line.ends_with("..."));
    }

    #[test]
    fn clones_share_lines() {
        let tail = Tail::new();
        tail.clone().push("a");
        assert_eq!(tail.snapshot(), vec!["a".to_string()]);
    }
}
