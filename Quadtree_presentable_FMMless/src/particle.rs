use nalgebra::Vector2;
use rand::Rng;

#[derive(Clone, Debug)]
pub struct Particle {
    pub mass: f32,
    pub position: Vector2<f32>,
    pub velocity: Vector2<f32>,
}

impl Particle {
    pub fn new() -> Self {
        let mut rng = rand::thread_rng();
        Self {
            mass: rng.gen_range(10000.0..100000.0),
            position: Vector2::new(rng.gen_range(0.0..800.0), rng.gen_range(0.0..600.0)),
            velocity: Vector2::new(0.0, 0.0),
        }
    }

    pub fn update(&mut self, dt: f32) {
        self.position += self.velocity * dt;
    }

    pub fn is_within_bounds(&self, bounds: (Vector2<f32>, Vector2<f32>)) -> bool {
        let (min, max) = bounds;
        self.position.x >= min.x && self.position.x <= max.x &&
        self.position.y >= min.y && self.position.y <= max.y
    }
}