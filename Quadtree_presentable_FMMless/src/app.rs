use eframe::egui;
use crate::particle::Particle;
use crate::force::calcul_force;
use crate::fmm::QuadTree;
use nalgebra::Vector2;

pub struct ParticleApp {
    particles: Vec<Particle>,
}

const DT: f32 = 160.16; // Temps utilisé pour mettre à jour les positions des particules

impl ParticleApp {
    pub fn new(num_particles: usize) -> Self {
        let particles = (0..num_particles).map(|_| Particle::new()).collect();
        Self { particles }
    }

}

impl eframe::App for ParticleApp {
    fn update(&mut self, ctx: &egui::Context, _frame: &mut eframe::Frame) {
        // Définir les limites du cadre pour la simulation
        let bounds = (Vector2::new(0.0, 0.0), Vector2::new(800.0, 600.0));

        // Supprimer les particules en dehors des limites du cadre
        self.particles.retain(|particle| particle.is_within_bounds(bounds));

        // Mettre à jour les vitesses des particules avec un calcul direct des forces
        for i in 0..self.particles.len() {
            for j in i + 1..self.particles.len() {
                let (particle_i, particle_j) = self.particles.split_at_mut(j);
                calcul_force(&mut particle_i[i], &mut particle_j[0], DT);
            }
        }

        // Création du quadtree
        let mut quadtree = QuadTree::new(0, bounds);
        for particle in &self.particles {
            quadtree.insert(particle.clone());
        }

        // Mettre à jour des positions des particules
        for particle in &mut self.particles {
            particle.update(DT);
        }

        egui::CentralPanel::default().show(ctx, |ui| {
            ui.heading("Simulation de particules");

            let painter = ui.painter();

            // Dessiner les particules en fonction de leur masse
            for particle in &self.particles {
                if particle.mass > 70000.0 {
                    painter.circle_filled(
                        egui::pos2(particle.position.x, particle.position.y),
                        2.0,
                        egui::Color32::RED,
                    );
                } else {
                    painter.circle_filled(
                        egui::pos2(particle.position.x, particle.position.y),
                        1.0,
                        egui::Color32::WHITE,
                    );
                }
            }

            // Dessiner les subdivisions du quadtree
            quadtree.display_bounds(painter, 0);
        });

        ctx.request_repaint(); // Demander une nouvelle mise à jour
    }
}