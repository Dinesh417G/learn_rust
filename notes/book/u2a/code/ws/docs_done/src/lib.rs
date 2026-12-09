//! A pumpkin is a large, round squash with a thick orange rind and a hollow middle full of seeds.
//! Farmers grow it on long vines; cooks turn it into soup and pie, and at the end of October many
//! are carved into lanterns.
//! (In the video: the first paragraph of Wikipedia's Pumpkin page. Here: the teacher's own words.)
//!
//! ![pumpkin image](https://upload.wikimedia.org/wikipedia/commons/thumb/5/5c/FrenchMarketPumpkinsB.jpg/700px-FrenchMarketPumpkinsB.jpg)

/// Big orange thing
///
/// # Recipes
///
/// Recipes will most assuredly be coming very, very soon.
pub struct Pumpkin {
    /// `roundness` is a percentage
    pub roundness: f32,
    /// `orangeness` is a number from 8 to 27
    pub orangeness: i32,
}

impl Pumpkin {
    /// If you smash the pumpkin, it will be gone. Then it can't be used for pie. 😭
    pub fn smash(self) {}
}

/// `BURNT_ORANGE` is for the `orangeness` field in the [Pumpkin] struct.
pub const BURNT_ORANGE: i32 = 13;

/// For internal use only. In fact, this documentation is so private that it won't be generated.
/// At least not by default. But if you pass the correct option in, it will magically appear!
#[allow(dead_code)] // to silence the warning
enum PrivateEnum {
    /// For Halloween. To be lit by candlelight.
    JackOLantern,
    /// For dessert during North American winter holidays.
    PumpkinPie,
}
