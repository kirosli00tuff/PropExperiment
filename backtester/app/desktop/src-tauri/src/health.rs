//! Is a run in progress? `GET /api/v1/health` on 127.0.0.1 with the token, by a tiny blocking
//! HTTP/1.1 client on std::net: Host 127.0.0.1:<port>, `Authorization: Bearer <token>`, Connection: close.
//! Loopback only; no TLS, no proxy, no redirect.

use std::io::{Read, Write};
use std::net::{Ipv4Addr, SocketAddr, TcpStream};
use std::time::Duration;

pub const HEALTH_PATH: &str = "/api/v1/health";
pub const TIMEOUT: Duration = Duration::from_secs(3);
const MAX_RESPONSE: u64 = 256 * 1024;

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Response {
    pub status: u16,
    pub body: Vec<u8>,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Health {
    Busy,
    Idle,
    Unknown(String),
}

/// One GET to 127.0.0.1:<port><path>, with the bearer token when given.
pub fn get(
    port: u16,
    path: &str,
    token: Option<&str>,
    timeout: Duration,
) -> Result<Response, String> {
    let addr = SocketAddr::from((Ipv4Addr::LOCALHOST, port));
    let mut stream =
        TcpStream::connect_timeout(&addr, timeout).map_err(|e| format!("connect: {e}"))?;
    stream
        .set_read_timeout(Some(timeout))
        .map_err(|e| e.to_string())?;
    stream
        .set_write_timeout(Some(timeout))
        .map_err(|e| e.to_string())?;
    let auth = token
        .map(|t| format!("Authorization: Bearer {t}\r\n"))
        .unwrap_or_default();
    let request = format!(
        "GET {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\n{auth}Accept: application/json\r\nConnection: close\r\n\r\n"
    );
    stream
        .write_all(request.as_bytes())
        .map_err(|e| format!("send: {e}"))?;
    let mut raw = Vec::new();
    stream
        .take(MAX_RESPONSE)
        .read_to_end(&mut raw)
        .map_err(|e| format!("read: {e}"))?;
    parse_response(&raw)
}

/// Status line, headers and body of an HTTP/1.1 response (Content-Length, chunked, or until close).
pub fn parse_response(raw: &[u8]) -> Result<Response, String> {
    let split = raw
        .windows(4)
        .position(|w| w == b"\r\n\r\n")
        .ok_or("no end of headers")?;
    let head = std::str::from_utf8(&raw[..split]).map_err(|_| "headers are not text")?;
    let rest = &raw[split + 4..];
    let mut lines = head.split("\r\n");
    let status_line = lines.next().ok_or("no status line")?;
    let mut parts = status_line.splitn(3, ' ');
    let version = parts.next().unwrap_or_default();
    if !version.starts_with("HTTP/1.") {
        return Err("not an HTTP/1.x response".into());
    }
    let status: u16 = parts
        .next()
        .and_then(|s| s.parse().ok())
        .ok_or("no status code")?;
    let mut length: Option<usize> = None;
    let mut chunked = false;
    for line in lines {
        let Some((name, value)) = line.split_once(':') else {
            continue;
        };
        let (name, value) = (name.trim().to_ascii_lowercase(), value.trim());
        if name == "content-length" {
            length = Some(value.parse().map_err(|_| "bad Content-Length")?);
        } else if name == "transfer-encoding" && value.eq_ignore_ascii_case("chunked") {
            chunked = true;
        }
    }
    let body = if chunked {
        dechunk(rest)?
    } else if let Some(n) = length {
        rest.get(..n)
            .ok_or("body shorter than Content-Length")?
            .to_vec()
    } else {
        rest.to_vec()
    };
    Ok(Response { status, body })
}

fn dechunk(mut data: &[u8]) -> Result<Vec<u8>, String> {
    let mut out = Vec::new();
    loop {
        let eol = data
            .windows(2)
            .position(|w| w == b"\r\n")
            .ok_or("bad chunk")?;
        let size_text = std::str::from_utf8(&data[..eol]).map_err(|_| "bad chunk size")?;
        let size_text = size_text.split(';').next().unwrap_or_default().trim();
        let size = usize::from_str_radix(size_text, 16).map_err(|_| "bad chunk size")?;
        data = &data[eol + 2..];
        if size == 0 {
            return Ok(out);
        }
        out.extend_from_slice(data.get(..size).ok_or("short chunk")?);
        data = data.get(size + 2..).ok_or("short chunk")?;
    }
}

/// The health answer read as busy / idle; anything else (no answer, 401, bad JSON) is Unknown.
pub fn interpret(response: Result<Response, String>) -> Health {
    let response = match response {
        Ok(r) => r,
        Err(err) => return Health::Unknown(err),
    };
    if response.status != 200 {
        return Health::Unknown(format!("HTTP {}", response.status));
    }
    let value: serde_json::Value = match serde_json::from_slice(&response.body) {
        Ok(v) => v,
        Err(_) => return Health::Unknown("the health answer is not JSON".into()),
    };
    match value.get("busy").and_then(|b| b.as_bool()) {
        Some(true) => Health::Busy,
        Some(false) => Health::Idle,
        None => Health::Unknown("the health answer has no busy flag".into()),
    }
}

pub fn probe(port: u16, token: &str) -> Health {
    interpret(get(port, HEALTH_PATH, Some(token), TIMEOUT))
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::BufRead;
    use std::net::TcpListener;
    use std::thread;

    /// A one-shot server that records the request head and answers with `answer`.
    fn serve_once(answer: &'static str) -> (u16, thread::JoinHandle<String>) {
        let listener = TcpListener::bind("127.0.0.1:0").unwrap();
        let port = listener.local_addr().unwrap().port();
        let handle = thread::spawn(move || {
            let (stream, _) = listener.accept().unwrap();
            let mut reader = std::io::BufReader::new(stream.try_clone().unwrap());
            let mut head = String::new();
            loop {
                let mut line = String::new();
                reader.read_line(&mut line).unwrap();
                if line == "\r\n" || line.is_empty() {
                    break;
                }
                head.push_str(&line);
            }
            (&stream).write_all(answer.as_bytes()).unwrap();
            head
        });
        (port, handle)
    }

    #[test]
    fn sends_host_and_token_and_reads_busy() {
        let (port, server) = serve_once(
            "HTTP/1.1 200 OK\r\ncontent-length: 27\r\n\r\n{\"status\":\"ok\",\"busy\":true}",
        );
        let token = "example".repeat(9);
        assert_eq!(probe(port, &token), Health::Busy);
        let head = server.join().unwrap();
        assert!(head.starts_with("GET /api/v1/health HTTP/1.1\r\n"));
        assert!(head.contains(&format!("Host: 127.0.0.1:{port}\r\n")));
        assert!(head.contains(&format!("Authorization: Bearer {token}\r\n")));
    }

    #[test]
    fn reads_idle_from_a_chunked_body() {
        let (port, server) = serve_once(
            "HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n6\r\n{\"busy\r\n9\r\n\": false}\r\n0\r\n\r\n",
        );
        assert_eq!(probe(port, "xxx"), Health::Idle);
        server.join().unwrap();
    }

    #[test]
    fn unknown_on_401_bad_json_or_no_server() {
        let (port, server) = serve_once("HTTP/1.1 401 Unauthorized\r\ncontent-length: 2\r\n\r\n{}");
        assert_eq!(probe(port, "xxx"), Health::Unknown("HTTP 401".into()));
        server.join().unwrap();
        assert!(matches!(
            interpret(Ok(Response {
                status: 200,
                body: b"nope".to_vec()
            })),
            Health::Unknown(_)
        ));
        assert!(matches!(
            interpret(Ok(Response {
                status: 200,
                body: b"{\"busy\": 1}".to_vec()
            })),
            Health::Unknown(_)
        ));
        let free = TcpListener::bind("127.0.0.1:0")
            .unwrap()
            .local_addr()
            .unwrap()
            .port();
        assert!(matches!(probe(free, "xxx"), Health::Unknown(_)));
    }

    #[test]
    fn parse_response_errors() {
        assert!(parse_response(b"garbage").is_err());
        assert!(parse_response(b"SPDY/3 200 OK\r\n\r\n").is_err());
        assert!(parse_response(b"HTTP/1.1 200 OK\r\ncontent-length: 10\r\n\r\nshort").is_err());
        let r = parse_response(b"HTTP/1.0 204 No Content\r\n\r\n").unwrap();
        assert_eq!((r.status, r.body.len()), (204, 0));
    }
}
