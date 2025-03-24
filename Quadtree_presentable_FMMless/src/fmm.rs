use crate::particle::Particle;
use nalgebra::Vector2;
use eframe::egui;

#[derive(Debug)]
pub struct QuadTree {
    level: usize,
    bounds: (Vector2<f32>, Vector2<f32>), // Les limites du noeud (coin supérieur gauche et coin inférieur droit)
    particles: Vec<Particle>,            // Les particules contenues dans ce noeud
    children: Option<[Box<QuadTree>; 4]>, // Les enfants du noeud (None si c'est une feuille)
}

impl QuadTree {
    pub fn new(level: usize, bounds: (Vector2<f32>, Vector2<f32>)) -> Self {
        QuadTree {
            level,
            bounds,
            particles: Vec::new(),
            children: None,
        }
    }

    pub fn insert(&mut self, particle: Particle) {
        // Calculer l'indice du quadrant avant d'emprunter `self.children`
        let index = if let Some(_) = self.children {
            self.get_quadrant(&particle.position)
        } else {
            0 // Valeur par défaut si `children` est `None`
        };

        // Si ce noeud a des enfants, déléguer l'insertion à l'enfant approprié
        if let Some(children) = &mut self.children {
            children[index].insert(particle);
            return;
        }

        // Ajouter la particule à ce noeud
        self.particles.push(particle);

        // Si le nombre de particules dépasse une limite, subdiviser ce noeud
        if self.particles.len() > 4 {
            self.subdivide();
        }
    }

    fn subdivide(&mut self) {
        let (min, max) = self.bounds;
        let mid = (min + max) / 2.0;

        self.children = Some([
            Box::new(QuadTree::new(self.level + 1, (min, mid))),
            Box::new(QuadTree::new(self.level + 1, (Vector2::new(mid.x, min.y), Vector2::new(max.x, mid.y)))),
            Box::new(QuadTree::new(self.level + 1, (Vector2::new(min.x, mid.y), Vector2::new(mid.x, max.y)))),
            Box::new(QuadTree::new(self.level + 1, (mid, max))),
        ]);

        // Répartir les particules existantes dans les enfants
        let particles = std::mem::take(&mut self.particles);
        for particle in particles {
            let index = self.get_quadrant(&particle.position);
            self.children.as_mut().unwrap()[index].insert(particle);
        }
    }

    fn get_quadrant(&self, position: &Vector2<f32>) -> usize {
        let (min, max) = self.bounds;
        let mid = (min + max) / 2.0;

        if position.x < mid.x {
            if position.y < mid.y {
                0 // Haut gauche
            } else {
                2 // Bas gauche
            }
        } else {
            if position.y < mid.y {
                1 // Haut droit
            } else {
                3 // Bas droit
            }
        }
    }


    pub fn display_bounds(&self, painter: &egui::Painter, depth: usize) {
        // Dessiner les limites du nœud actuel
        let color = match depth {
            0 => egui::Color32::BLUE,
            1 => egui::Color32::GREEN,
            2 => egui::Color32::YELLOW,
            _ => egui::Color32::WHITE,
        };

        let rect = egui::Rect::from_min_max(
            egui::pos2(self.bounds.0.x, self.bounds.0.y),
            egui::pos2(self.bounds.1.x, self.bounds.1.y),
        );

        painter.rect_stroke(rect, 0.0, egui::Stroke::new(1.0, color));

        // Appeler récursivement pour les enfants
        if let Some(children) = &self.children {
            for child in children {
                child.display_bounds(painter, depth + 1);
            }
        }
    }
}

