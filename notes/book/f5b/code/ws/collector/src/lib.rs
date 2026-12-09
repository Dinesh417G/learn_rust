//! 2.5.3 + 2.5.6: the reading thread (it now carries the collector's id) and the id itself.
use shared_data::CollectorCommandV1;
use std::sync::mpsc::Sender;
use std::time::Instant;

pub fn collect_data(collector_id: u128, tx: Sender<CollectorCommandV1>) {
    // sysinfo works on differences: take a first reading, wait, then every reading is fresh
    let mut sys = sysinfo::System::new_all();
    sys.refresh_memory();
    sys.refresh_cpu_all();
    std::thread::sleep(std::time::Duration::from_secs_f32(1.0));

    loop {
        let now = Instant::now();
        sys.refresh_memory();
        sys.refresh_cpu_all();

        let total_memory = sys.total_memory();
        let used_memory = sys.used_memory();
        let num_cpus = sys.cpus().len();
        let total_cpu_usage = sys.cpus().iter().map(|cpu| cpu.cpu_usage()).sum::<f32>();
        let average_cpu_usage = total_cpu_usage / num_cpus as f32;

        let send_result = tx.send(CollectorCommandV1::SubmitData {
            collector_id, // the field has the variable's name: no `collector_id: collector_id`
            total_memory,
            used_memory,
            average_cpu_usage,
        });
        if let Err(e) = send_result {
            println!("Error sending data: {e:?}");
        }

        // keep the cadence: sleep only what is left of the second
        let elapsed_seconds = now.elapsed().as_secs_f32();
        if elapsed_seconds < 1.0 {
            std::thread::sleep(std::time::Duration::from_secs_f32(1.0 - elapsed_seconds));
        } else {
            // running behind: we just go round again
            std::thread::sleep(std::time::Duration::from_secs_f32(1.0));
        }
    }
}

/// 2.5.6: the collector's id. Read it from the file `uuid` if it exists; otherwise make a random one (UUID v4)
/// and save it, so the same collector keeps the same id after a restart.
pub fn get_uuid() -> u128 {
    let path = std::path::Path::new("uuid");
    if path.exists() {
        let contents = std::fs::read_to_string(path).unwrap();
        contents.parse::<u128>().unwrap()
    } else {
        let uuid = uuid::Uuid::new_v4().as_u128();
        std::fs::write(path, uuid.to_string()).unwrap();
        uuid
    }
}
