// 3.2: say plainly what you cannot do, and know what a call across a boundary costs.
use std::io::{Read, Write};
use std::net::{TcpListener, TcpStream};
use std::sync::mpsc;
use std::time::Instant;

#[derive(Debug)]
enum JobError {
    LayerTooThin { asked_um: u32, min_um: u32 },
    PartTooTall { asked_mm: u32, max_mm: u32 },
}

impl std::fmt::Display for JobError {
    fn fmt(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result {
        match self {
            JobError::LayerTooThin { asked_um, min_um } => write!(
                f,
                "layer of {asked_um} um refused: the recoater cannot spread powder thinner than {min_um} um"
            ),
            JobError::PartTooTall { asked_mm, max_mm } => {
                write!(f, "part of {asked_mm} mm refused: the build plate travels {max_mm} mm at most")
            }
        }
    }
}

/// Number of layers for a part.
///
/// # Errors
/// `LayerTooThin` below 20 um (the recoater's limit), `PartTooTall` above 200 mm (Z travel).
fn layers_for(height_mm: u32, layer_um: u32) -> Result<u32, JobError> {
    if layer_um < 20 {
        return Err(JobError::LayerTooThin { asked_um: layer_um, min_um: 20 });
    }
    if height_mm > 200 {
        return Err(JobError::PartTooTall { asked_mm: height_mm, max_mm: 200 });
    }
    Ok(height_mm * 1000 / layer_um)
}

#[inline(never)]
fn add_one(x: u64) -> u64 {
    x + 1
}

fn main() {
    for (h, l) in [(200, 40), (200, 10), (250, 40)] {
        match layers_for(h, l) {
            Ok(n) => println!("{h} mm at {l} um: {n} layers"),
            Err(e) => println!("{h} mm at {l} um: {e}"),
        }
    }

    const N: u32 = 1000;
    // 1. a plain function call
    let now = Instant::now();
    let mut x = 0;
    for _ in 0..N {
        x = std::hint::black_box(add_one(std::hint::black_box(x)));
    }
    let call = now.elapsed().as_nanos() as f64 / N as f64;

    // 2. a round trip to a worker thread over channels
    let (to_worker, worker_in) = mpsc::channel::<u64>();
    let (worker_out, from_worker) = mpsc::channel::<u64>();
    let worker = std::thread::spawn(move || {
        for v in worker_in {
            worker_out.send(v + 1).unwrap();
        }
    });
    let now = Instant::now();
    let mut y = 0;
    for _ in 0..N {
        to_worker.send(y).unwrap();
        y = from_worker.recv().unwrap();
    }
    let thread_rt = now.elapsed().as_nanos() as f64 / N as f64;
    drop(to_worker);
    worker.join().unwrap();

    // 3. a new localhost TCP connection per request
    let listener = TcpListener::bind("127.0.0.1:0").unwrap();
    let addr = listener.local_addr().unwrap();
    let server = std::thread::spawn(move || {
        for stream in listener.incoming().take(N as usize) {
            let mut s = stream.unwrap();
            let mut b = [0u8; 8];
            s.read_exact(&mut b).unwrap();
            let v = u64::from_le_bytes(b) + 1;
            s.write_all(&v.to_le_bytes()).unwrap();
        }
    });
    let now = Instant::now();
    let mut z = 0u64;
    for _ in 0..N {
        let mut s = TcpStream::connect(addr).unwrap();
        s.write_all(&z.to_le_bytes()).unwrap();
        let mut b = [0u8; 8];
        s.read_exact(&mut b).unwrap();
        z = u64::from_le_bytes(b);
    }
    let tcp_rt = now.elapsed().as_nanos() as f64 / N as f64;
    server.join().unwrap();

    println!("{N} requests each: x={x} y={y} z={z}");
    println!("function call        {:>10.0} ns", call);
    println!("thread round trip    {:>10.0} ns  ({:.0}x the call)", thread_rt, thread_rt / call);
    println!("localhost TCP + new  {:>10.0} ns  ({:.0}x the call)", tcp_rt, tcp_rt / call);
}
