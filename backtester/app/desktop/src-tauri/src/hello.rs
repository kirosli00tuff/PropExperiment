//! The API child's first stdout line: exactly `{"schema": "pfb.api.hello/1", "port": <1..65535>,
//! "pid": <positive>}` (src/pfb/api/__main__.py). Anything else is refused.

use serde::Deserialize;

pub const HELLO_SCHEMA: &str = "pfb.api.hello/1";
pub const MAX_LINE: usize = 512;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Hello {
    pub port: u16,
    pub pid: u32,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Wire {
    schema: String,
    port: u64,
    pid: u64,
}

pub fn parse(line: &str) -> Result<Hello, String> {
    let line = line.trim_end_matches(['\n', '\r']);
    if line.len() > MAX_LINE {
        return Err("the API's first line is too long to be its hello".into());
    }
    let wire: Wire = serde_json::from_str(line)
        .map_err(|_| "the API's first line is not its hello".to_string())?;
    if wire.schema != HELLO_SCHEMA {
        return Err(format!(
            "the API's hello has an unknown schema ({})",
            wire.schema
        ));
    }
    let port = u16::try_from(wire.port)
        .ok()
        .filter(|p| *p > 0)
        .ok_or("the API's hello names no valid port")?;
    let pid = u32::try_from(wire.pid)
        .ok()
        .filter(|p| *p > 1 && i32::try_from(*p).is_ok())
        .ok_or("the API's hello names no valid pid")?;
    Ok(Hello { port, pid })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn accepts_the_exact_hello() {
        let h =
            parse("{\"schema\": \"pfb.api.hello/1\", \"port\": 43123, \"pid\": 4242}\n").unwrap();
        assert_eq!(
            h,
            Hello {
                port: 43123,
                pid: 4242
            }
        );
    }

    #[test]
    fn refuses_anything_else() {
        for bad in [
            "",
            "hello",
            "WORLD_URL http://127.0.0.1:1/",
            "{\"schema\": \"pfb.api.hello/2\", \"port\": 1, \"pid\": 2}",
            "{\"schema\": \"pfb.api.hello/1\", \"port\": 0, \"pid\": 2}",
            "{\"schema\": \"pfb.api.hello/1\", \"port\": 65536, \"pid\": 2}",
            "{\"schema\": \"pfb.api.hello/1\", \"port\": -1, \"pid\": 2}",
            "{\"schema\": \"pfb.api.hello/1\", \"port\": 80, \"pid\": 1}",
            "{\"schema\": \"pfb.api.hello/1\", \"port\": 80, \"pid\": 4294967295}",
            "{\"schema\": \"pfb.api.hello/1\", \"port\": \"80\", \"pid\": 2}",
            "{\"schema\": \"pfb.api.hello/1\", \"port\": 80}",
            "{\"schema\": \"pfb.api.hello/1\", \"port\": 80, \"pid\": 2, \"token\": \"x\"}",
            "[1, 2]",
        ] {
            assert!(parse(bad).is_err(), "accepted {bad:?}");
        }
        assert!(parse(&format!("{{\"schema\": \"{}\"}}", "x".repeat(600))).is_err());
    }
}
