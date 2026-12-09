// 2.4: three "clever" libraries, three ideas of where you are, and one plain facade.

mod lidar {
    /// Degrees, latitude first.
    pub struct Point { pub lat: f64, pub lon: f64 }
}
mod transform {
    /// Radians, LONGITUDE first.
    pub struct Coord(pub f64, pub f64);
}
mod distance {
    /// Whole micro-degrees, latitude first.
    pub struct Fix { pub lat_ude: i64, pub lon_ude: i64 }
    pub fn great_circle_km(a: &Fix, b: &Fix) -> f64 {
        let (la1, lo1) = ((a.lat_ude as f64 / 1e6).to_radians(), (a.lon_ude as f64 / 1e6).to_radians());
        let (la2, lo2) = ((b.lat_ude as f64 / 1e6).to_radians(), (b.lon_ude as f64 / 1e6).to_radians());
        let h = ((la2 - la1) / 2.0).sin().powi(2) + la1.cos() * la2.cos() * ((lo2 - lo1) / 2.0).sin().powi(2);
        2.0 * 6371.0 * h.sqrt().asin()
    }
}

/// The facade: one place type, conversions to and from every library in one file.
#[derive(Debug, Clone, Copy)]
pub struct Place { pub lat_deg: f64, pub lon_deg: f64 }

impl From<&lidar::Point> for Place {
    fn from(p: &lidar::Point) -> Self { Place { lat_deg: p.lat, lon_deg: p.lon } }
}
impl From<&transform::Coord> for Place {
    fn from(c: &transform::Coord) -> Self { Place { lat_deg: c.1.to_degrees(), lon_deg: c.0.to_degrees() } }
}
impl From<Place> for distance::Fix {
    fn from(p: Place) -> Self {
        distance::Fix { lat_ude: (p.lat_deg * 1e6).round() as i64, lon_ude: (p.lon_deg * 1e6).round() as i64 }
    }
}

/// Plain to use: two places in, kilometres out.
pub fn km_between(a: Place, b: Place) -> f64 {
    distance::great_circle_km(&a.into(), &b.into())
}

fn main() {
    let chennai = lidar::Point { lat: 13.0827, lon: 80.2707 };
    let bengaluru = transform::Coord(77.5946_f64.to_radians(), 12.9716_f64.to_radians());

    // The trap without a facade: feed the transform library's pair to the lidar type as it stands.
    let wrong = lidar::Point { lat: bengaluru.0, lon: bengaluru.1 };
    println!("raw pair read as degrees: lat {:.4} lon {:.4}", wrong.lat, wrong.lon);

    let a = Place::from(&chennai);
    let b = Place::from(&bengaluru);
    println!("facade: {:?} -> {:?}", a, b);
    println!("great circle: {:.1} km", km_between(a, b));
}
