use crate::particle::Particle;
use nalgebra::Vector2;

const G: f32 = 6.67430e-11; // Constante gravitationnelle

/// Met à jour les vitesses des particules en fonction des forces gravitationnelles
pub fn calcul_force(particle1: &mut Particle, particle2: &mut Particle, dt :f32) {
    let distance = particle2.position - particle1.position;
    let distance_norm = distance.norm();
    let force_norm = G * particle1.mass * particle2.mass / (distance_norm * distance_norm);
    let force = force_norm * distance / distance_norm;

    let acceleration1 = force / particle1.mass;
    let acceleration2 = -force / particle2.mass;

    particle1.velocity += acceleration1 *dt;
    particle2.velocity += acceleration2 *dt;
}

// Calcul du centre de masse d'un ensemble de particules
pub fn centre_de_masse(particles: &Vec<Particle>) -> (Vector2<f32>, f32) {
    let mut total_mass = 0.0;
    let mut center_of_mass = Vector2::new(0.0, 0.0);

    for particle in particles {
        total_mass += particle.mass;
        center_of_mass += particle.mass * particle.position;
    }

    center_of_mass /= total_mass;
    (center_of_mass, total_mass)
}