// Cargo.toml:
// [dependencies]
// eframe = "0.22"
// nalgebra = "0.32"
// rand = "0.8"
use eframe::{egui, App, Frame};
use nalgebra::Vector2;

const G: f64 = 6.67430e-11;
const M_0: f64 = 1.9891e30; // masse du soleil
const R_0: f64 = 696340.0e3; // rayon du soleil

#[derive(Clone)]  // permet de faire une copie d'un objet avec .clone()
pub struct Body {
    pub pos: Vector2<f64>,
    pub vel: Vector2<f64>,
    pub mass: f64,
    pub force: Vector2<f64>,
}

impl Body {
    pub fn new(x: f64, y: f64, vx: f64, vy: f64, mass: f64) -> Self {
        Body { pos: Vector2::new(x, y), vel: Vector2::new(vx, vy), mass, force: Vector2::zeros() }
    }
    pub fn reset_force(&mut self) { 
        self.force.x = 0.0;
        self.force.y = 0.0;
     }

    pub fn rayon(&mut self) -> f64 {
        // formule du rayon en fonction de la masse , masse du soleil et rayon du soleil 
        let rayon = (self.mass / M_0).powf(0.8) * R_0 ;
        rayon 
    }

    pub fn update_leapfrog(&mut self, dt: f64) {
        // 1. Accélération actuelle
        let mut acc = self.force / self.mass;

        // 2. Demi pas en vitesse
        self.vel += 0.5 * acc * dt;

        // 3. Mise à jour de la position avec la vitesse intermédiaire
        self.pos += self.vel * dt;
        
    }
    pub fn final_leapfrog(&mut self, dt: f64) {
        let mut acc = self.force / self.mass;
        self.vel += 0.5 * acc * dt;
    }
    
}

#[derive(Clone)]
pub struct Quad {
    pub center: Vector2<f64>,
    pub length: f64,
}

impl Quad {
    pub fn new(x: f64, y: f64, length: f64) -> Self { Quad { center: Vector2::new(x, y), length } }
    pub fn contains(&self, p: Vector2<f64>) -> bool {
        let half = self.length / 2.0;
        (p.x - self.center.x).abs() <= half && (p.y - self.center.y).abs() <= half
    }
    pub fn nw(&self) -> Self { let h = self.length/2.0; Quad::new(self.center.x - h/2.0, self.center.y + h/2.0, h) }
    pub fn ne(&self) -> Self { let h = self.length/2.0; Quad::new(self.center.x + h/2.0, self.center.y + h/2.0, h) }
    pub fn sw(&self) -> Self { let h = self.length/2.0; Quad::new(self.center.x - h/2.0, self.center.y - h/2.0, h) }
    pub fn se(&self) -> Self { let h = self.length/2.0; Quad::new(self.center.x + h/2.0, self.center.y - h/2.0, h) }
}

pub struct BarnesHut {
    quad: Quad,
    body: Option<Body>,
    mass: f64,
    com: Vector2<f64>,
    nw: Option<Box<BarnesHut>>, 
    ne: Option<Box<BarnesHut>>,
    sw: Option<Box<BarnesHut>>,
    se: Option<Box<BarnesHut>>,
}

impl BarnesHut {
    pub fn new(quad: Quad) -> Self {
        BarnesHut { quad, body: None, mass: 0.0, com: Vector2::zeros(), nw: None, ne: None, sw: None, se: None }
    }

    pub fn insert(&mut self, b: Body) {
        
        if self.body.is_none() && self.mass == 0.0 {
            self.mass = b.mass;
            self.com = b.pos;
            self.body = Some(b);
        } else {
            let total = self.mass + b.mass;
            self.com = (self.com * self.mass + b.pos * b.mass) / total;
            self.mass = total;


            if self.nw.is_none() {
                self.nw = Some(Box::new(BarnesHut::new(self.quad.nw())));
                self.ne = Some(Box::new(BarnesHut::new(self.quad.ne())));
                self.sw = Some(Box::new(BarnesHut::new(self.quad.sw())));
                self.se = Some(Box::new(BarnesHut::new(self.quad.se())));
                if let Some(old) = self.body.take() {
                    self.place(old); // place l'ancien corps dans le bon sous-noeud
                }
            }
            self.place(b);
        }
    }

    fn place(&mut self, b: Body) {
        let p = b.pos;
        if self.quad.nw().contains(p) { self.nw.as_mut().unwrap().insert(b); }
        else if self.quad.ne().contains(p) { self.ne.as_mut().unwrap().insert(b); }
        else if self.quad.sw().contains(p) { self.sw.as_mut().unwrap().insert(b); }
        else if self.quad.se().contains(p) { self.se.as_mut().unwrap().insert(b); }
    }

    fn update_force(&self, body: &mut Body, theta: f64) {
        let mut stack = vec![self];
    
        while let Some(node) = stack.pop() {
            if let Some(b) = &node.body {
                if b.pos != body.pos {
                    let dx = node.com.x - body.pos.x;
                    let dy = node.com.y - body.pos.y;
                    let dist = (dx * dx + dy * dy).sqrt() ;
                    let force = G * (body.mass * node.mass) / (dist * dist);
                    body.force.x += force * dx / dist; // le cosinus de l'angle est dx/dist
                    body.force.y += force * dy / dist;
                }
            } else if let Some(nw) = &node.nw {
                let dx = node.com.x - body.pos.x;
                let dy = node.com.y - body.pos.y;
                let dist = (dx * dx + dy * dy).sqrt() ;
                let size = node.quad.length;
    
                if size / dist < theta {
                    let force = G * (body.mass * node.mass) / (dist * dist); //
                    body.force.x += force * dx / dist;
                    body.force.y += force * dy / dist;
                } else {
                    // Ajouter les sous-noeuds à visiter
                    stack.push(nw);
                    if let Some(ne) = &node.ne { stack.push(ne); }
                    if let Some(sw) = &node.sw { stack.push(sw); }
                    if let Some(se) = &node.se { stack.push(se); }
                }
            }
        }
    }
    
}

pub struct NBodyApp {
    bodies: Vec<Body>,
    bounds: Quad,
    theta: f64,
    dt: f64,
    scale: f32,
}

impl Default for NBodyApp {
    fn default() -> Self {
        let mut bodies = Vec::new();
        // Exemple: deux corps en orbite 
        //bodies.push(Body::new(-9.0e10,   0.0, 00.0, 60000.0, 3.0e30));
        //bodies.push(Body::new( 1.0e11,   -3.0e9, 000.0,-60000.0, 1e30));
        //bodies.push(Body::new( 0.0,   0.0, 50000.0,0.0, 1e31));

        //exemple : terre et lune
        //bodies.push(Body::new(1.0e11, 0.0, 0.0, 5000.0, 3.0e30)); // Terre
        //bodies.push(Body::new(-1.0e11, 0.0, 0.0, -30220.0, 1.0e30)); // Lune
        
        /*  Exemple: 10 corps en orbite avec masse réelle des planètes et vitesse d'apogée
        bodies.push(Body::new(0.0, 0.0, 0.0, 0.0, 1.989e30)); // Soleil
        bodies.push(Body::new(108.2e6, 0.0, 0.0, 35020.0, 4.867e24)); // Venus
        bodies.push(Body::new(149.6e6, 0.0, 0.0, 29780.0, 5.972e24)); // Terre
        bodies.push(Body::new(227.9e6, 0.0, 0.0, 24077.0, 6.4171e23)); // Mars
        bodies.push(Body::new(779.0e6, 0.0, 0.0, 13070.0, 1.898e27)); // Jupiter
        bodies.push(Body::new(1434.0e6, 0.0, 0.0, 9690.0, 5.683e26)); // Saturn
        bodies.push(Body::new(2871.0e6, 0.0, 0.0, 6810.0, 8.681e25)); // Uranus
        bodies.push(Body::new(4495.0e6, 0.0, 0.0, 5430.0, 1.024e26)); // Neptune
        */

        // Exemple :  planète en orbite autour d'une étoile(pas forcément réélle) 
        //bodies.push(Body::new(0.0, 0.0, 500.0, 0.0, 1.989e30)); // Soleil
        //bodies.push(Body::new(1.0e11, 0.0, 0.0, 29780.0, 5.972e24)); // Terre
        //ajouter lune
        //bodies.push(Body::new(1.0e11 + 0.001e11, 0.0, 0.0, 25022.0, 7.34767309e22)); // Lune
        
        //Exemple : 3 corps identiques en triangle equilatéral 
        /*
        bodies.push(Body::new(0.0, 0.0, -5000.0, -8500.0, 1.0e30)); // Soleil
        bodies.push(Body::new(1.0e11, 0.0, 5000.0, -8050.0, 1.0e30)); // Terre
        bodies.push(Body::new(0.5e11, 0.866e11, 0.0, 10000.0, 1.0e30)); // Terre
        */

        /* 
        // Spiral galaxy initial state
        let n = 500;
        let a = 1.0e10;      // spiral tightness offset
        let b = 2.0e9;       // spiral spacing
        let central_mass = 1.0e31;  // same as your “sun”
        for i in 0..n {
            let θ = i as f64 * 0.15;          // angle step
            let r = a + b * θ;               // Archimedean spiral: r = a + b θ
            let x = r * θ.cos();
            let y = r * θ.sin();

            // Circular orbit speed ≈ sqrt(G M / r)
            let v = (G * central_mass / r).sqrt();
            // Velocity perpendicular to radius:
            let vx = -v * θ.sin();
            let vy =  v * θ.cos();

            // Give each body a small mass too
            let m = 1.0e30 + (i as f64) * 1.0e27;
            bodies.push(Body::new(x, y, vx, vy, m));
        }

        // Finally add the central mass
        bodies.push(Body::new(0.0, 0.0, 0.0, 0.0, central_mass));
        */

        // Exemple: 50 corps aléatoires
        
        for _ in 0..100 {
            let x = rand::random::<f64>() * 8.0e11 - 4.0e11;
            let y = rand::random::<f64>() * 8.0e11 - 4.0e11;
            let vx = rand::random::<f64>() * 1.0e3 - 5.0e2;
            let vy = rand::random::<f64>() * 5.0e4 - 5.0e2;
            let mass = rand::random::<f64>() * 1.0e31 + 1.0e26;
            bodies.push(Body::new(x, y, vx, vy, mass));
        } 
        
        // Ajouter Corps massif au milieu  
        //bodies.push(Body::new(0.0e11, 0.0, 0.0, 0.0, 0.4e32)); // Soleil
        
        
        Self {
            bodies,
            bounds: Quad::new(0.0, 0.0, 8.0e11), 
            theta: 0.5,
            dt: 1.0e2,
            scale: 1.0e-9_f32,
        }
    }
}

impl App for NBodyApp {

    fn update(&mut self, ctx: &egui::Context, _frame: &mut Frame) {
        ctx.set_visuals(egui::Visuals::dark());

        // 1) Reset forces
        for b in &mut self.bodies { b.reset_force(); }
        // 2) Build tree
        let mut tree = BarnesHut::new(self.bounds.clone());
        for b in self.bodies.clone() { tree.insert(b); }

        // 3) Compute forces
        for b in &mut self.bodies { tree.update_force(b, self.theta); }

        // 4. Leapfrog - PREMIÈRE PHASE
        for b in &mut self.bodies {
            b.update_leapfrog(self.dt);
            // s'il sort du cadre, on le remet dans le cadre de l'autre côté
            if b.pos.x > self.bounds.center.x + self.bounds.length / 2.0 {
                b.pos.x -= self.bounds.length;
            } else if b.pos.x < self.bounds.center.x - self.bounds.length / 2.0 {
                b.pos.x += self.bounds.length;
            }
            if b.pos.y > self.bounds.center.y + self.bounds.length / 2.0 {
                b.pos.y -= self.bounds.length;
            } else if b.pos.y < self.bounds.center.y - self.bounds.length / 2.0 {
                b.pos.y += self.bounds.length;
            }
        }

        //  Recalculer les forces à la nouvelle position
        for b in &mut self.bodies {
            b.reset_force();
        }
        let mut tree = BarnesHut::new(self.bounds.clone());
        for b in self.bodies.clone() {
            tree.insert(b);
        }
        for b in &mut self.bodies {
            tree.update_force(b, self.theta);
        }

        // 5. Leapfrog - DEUXIÈME PHASE
        for b in &mut self.bodies {
            b.final_leapfrog(self.dt);
        }

        // Draw
        
        egui::CentralPanel::default()
            .frame(egui::Frame::dark_canvas(&ctx.style()))
            .show(ctx, |ui| {
                // 5) récupère le rectangle dispo et son centre
                let rect = ui.max_rect();
                let center = rect.center();
                let painter = ui.painter();

                // **DEBUG**: petit cercle rouge au centre de la fenêtre
                painter.circle_filled(center, 1.0, egui::Color32::RED);

                // 6) dessine le cadre
                painter.rect_stroke(
                    egui::Rect::from_center_size(
                        center,
                        egui::vec2(
                            self.bounds.length as f32 * self.scale,
                            self.bounds.length as f32 * self.scale,
                        ),
                    ),
                    egui::Rounding::none(),
                    egui::Stroke::new(1.0, egui::Color32::WHITE),
                );

                // 6) dessine chaque corps en blanc
                for b in &self.bodies {
                    let x = (b.pos.x as f32) * self.scale + center.x;
                    let y = -(b.pos.y as f32) * self.scale + center.y;


                    // formule du rayon en fonction de la masse , masse du soleil et rayon du soleil 
                    let radius = ((b.mass / M_0).powf(0.8) * R_0) as f32 * self.scale;



                    //let radius = (b.mass as f32).log(10.0) * 0.2;
                    painter.circle_filled(egui::Pos2::new(x, y), radius, egui::Color32::WHITE);
                }
            });
    
        ctx.request_repaint();
    }
}


fn main() {
    let app = NBodyApp::default();

      // 1) Récupère les options par défaut
      let mut native_options = eframe::NativeOptions::default();

      // 2) Sur le viewport, demande une taille intérieure de 1200×800 px
      native_options.viewport = egui::viewport::ViewportBuilder::default()
          .with_inner_size(egui::Vec2::new(800.0, 800.0));

    let _ = eframe::run_native("n_body_problem_BarnesHut",native_options,Box::new(|_cc| Box::new(app)));
}
