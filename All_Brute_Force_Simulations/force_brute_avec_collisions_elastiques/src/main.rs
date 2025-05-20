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

    pub fn rayon (&mut self) -> f64 {
        let radius = (self.mass / M_0).powf(0.8) * R_0 ;
        radius
    }

    pub fn update_leapfrog(&mut self, dt: f64) {
        // 1. Accélération actuelle
        let mut acc = self.force / self.mass;
        // si norme de l'accélération trop grande, on la divise par 5
        let acc_norm = acc.norm();
        if acc_norm  > 100.0 {
            acc /= 10.0;
        }

        // 2. Demi pas en vitesse
        self.vel += 0.5 * acc * dt;

        // 3. Mise à jour de la position avec la vitesse intermédiaire
        self.pos += self.vel * dt;
        
    }
    pub fn finalize_leapfrog(&mut self, dt: f64) {
        let mut acc = self.force / self.mass;
        // si norme de l'accélération trop grande, on la divise par 5
        let acc_norm = acc.norm();
        if acc_norm  > 100.0 {
            acc /= 10.0;
        }
        self.vel += 0.5 * acc * dt;
    }
    
}

pub struct NBodyApp {
    bodies: Vec<Body>,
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
        //bodies.push(Body::new(0.0, 0.0, 5000.0, 0.0, 3.0e30)); // Terre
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

        let n = 300;
        let a = 1.0e10;      // spiral tightness offset
        let b = 2.0e9;       // spiral spacing
        let central_mass = 2.0e31;  // same as your “sun”
        for i in 0..n {
            let θ = i as f64 * 0.2;          // angle step
            let r = a + b * θ;               // Archimedean spiral: r = a + b θ
            let x = r * θ.cos();
            let y = r * θ.sin();

            // Circular orbit speed ≈ sqrt(G M / r)
            let v = (G * central_mass / r).sqrt();
            // Velocity perpendicular to radius:
            let vx = -v * θ.sin();
            let vy =  v * θ.cos();

            // Give each body a small mass too
            let m = 3.0e30 + (i as f64) * 5.0e27;
            bodies.push(Body::new(x, y, vx, vy, m));
        }

        // Finally add the central mass
        bodies.push(Body::new(0.0, 0.0, 0.0, 0.0, central_mass));
        


        // Exemple: 50 corps aléatoires
        /* 
        for _ in 0..100 {
            let x = rand::random::<f64>() * 8.0e11 - 4.0e11;
            let y = rand::random::<f64>() * 8.0e11 - 4.0e11;
            let vx = rand::random::<f64>() * 1.0e3 - 5.0e2;
            let vy = rand::random::<f64>() * 5.0e4 - 5.0e2;
            let mass = rand::random::<f64>() * 1.0e31 + 1.0e26;
            bodies.push(Body::new(x, y, vx, vy, mass));
        } 
        
        // Ajouter Corps massif au milieu  
        bodies.push(Body::new(0.0, 0.0, 0.0, 0.0, 0.4e32)); // Soleil
        */
        
        Self {
            bodies,
            dt: 1.0e3,
            scale: 1.0e-9_f32,
        }
    }
}

impl App for NBodyApp {

    fn update(&mut self, ctx: &egui::Context, _frame: &mut Frame) {
        ctx.set_visuals(egui::Visuals::dark());
        // 1) Reset forces
        for b in &mut self.bodies { b.reset_force(); }
        // 2) Calculer les forces en appelant la fonction calcul_forces
        for i in 0..self.bodies.len() {
            for j in (i+1)..self.bodies.len() {
                let dx = self.bodies[i].pos.x - self.bodies[j].pos.x;
                let dy = self.bodies[i].pos.y - self.bodies[j].pos.y;
                let dist2 = dx * dx + dy * dy;
                let dist = dist2.sqrt();

                let ri = self.bodies[i].rayon();
                let rj = self.bodies[j].rayon();

                if dist < (ri+rj) {
                // ─── COLLISION ÉLASTIQUE ───
                let normal_x = dx / dist;
                let normal_y = dy / dist;

                let rel_vel_x = self.bodies[i].vel.x - self.bodies[j].vel.x;
                let rel_vel_y = self.bodies[i].vel.y - self.bodies[j].vel.y;

                let v_norm = rel_vel_x * normal_x + rel_vel_y * normal_y; // produit scalaire
                // on ne recalcule que si ils se rapprochent
                if v_norm < 0.0 {
                    let m1 = self.bodies[i].mass;
                    let m2 = self.bodies[j].mass;
                    let impulse = (2.0 * v_norm) / (m1 + m2);

                self.bodies[i].vel.x -= impulse * m2 * normal_x;
                self.bodies[i].vel.y -= impulse * m2 * normal_y;
                self.bodies[j].vel.x += impulse * m1 * normal_x;
                self.bodies[j].vel.y += impulse * m1 * normal_y;
            }
            } else {
                // ─── gravité normale ───
                    let force = G * (self.bodies[i].mass * self.bodies[j].mass) / (dist * dist);
                    self.bodies[i].force.x -= force * dx / dist; // le cosinus de l'angle est dx/dist
                    self.bodies[i].force.y -= force * dy / dist;
                    self.bodies[j].force.x += force * dx / dist; // le cosinus de l'angle est dx/dist
                    self.bodies[j].force.y += force * dy / dist;
            }
            }
        }
        // 4. Leapfrog - PREMIÈRE PHASE
        for b in &mut self.bodies {
            b.update_leapfrog(self.dt);// s'il sort du cadre, on le remet dans le cadre de l'autre côté
            if b.pos.x > 4.0e11 {
                b.pos.x -= 8.0e11;
            } else if b.pos.x < -4.0e11 {
                b.pos.x += 8.0e11;
            }
            if b.pos.y > 4.0e11 {
                b.pos.y -= 8.0e11;
            } else if b.pos.y < -4.0e11 {
                b.pos.y += 8.0e11;
            }

        }

        //  Recalculer les forces à la nouvelle position
        for b in &mut self.bodies {
            b.reset_force();
        }
        for i in 0..self.bodies.len() {
            for j in (i+1)..self.bodies.len() {
                let dx = self.bodies[i].pos.x - self.bodies[j].pos.x;
                let dy = self.bodies[i].pos.y - self.bodies[j].pos.y;
                let dist2 = dx * dx + dy * dy;
                let dist = dist2.sqrt();

                let ri = self.bodies[i].rayon();
                let rj = self.bodies[j].rayon();

                if dist < (ri+rj)  {
                // ─── COLLISION ÉLASTIQUE ───
                let normal_x = dx / dist;
                let normal_y = dy / dist;

                let rel_vel_x = self.bodies[i].vel.x - self.bodies[j].vel.x;
                let rel_vel_y = self.bodies[i].vel.y - self.bodies[j].vel.y;

                let v_norm = rel_vel_x * normal_x + rel_vel_y * normal_y;
                // on ne recalcule que si ils se rapprochent
                if v_norm < 0.0 {
                    let m1 = self.bodies[i].mass;
                    let m2 = self.bodies[j].mass;
                    let impulse = (2.0 * v_norm) / (m1 + m2);

                self.bodies[i].vel.x -= impulse * m2 * normal_x;
                self.bodies[i].vel.y -= impulse * m2 * normal_y;
                self.bodies[j].vel.x += impulse * m1 * normal_x;
                self.bodies[j].vel.y += impulse * m1 * normal_y;
            }
            } else {
                // ─── gravité normale ───
                    let force = G * (self.bodies[i].mass * self.bodies[j].mass) / (dist * dist);
                    self.bodies[i].force.x -= force * dx / dist; // le cosinus de l'angle est dx/dist
                    self.bodies[i].force.y -= force * dy / dist;
                    self.bodies[j].force.x += force * dx / dist; // le cosinus de l'angle est dx/dist
                    self.bodies[j].force.y += force * dy / dist;
            }
            }
        }

        // 5. Leapfrog - DEUXIÈME PHASE
        for b in &mut self.bodies {
            b.finalize_leapfrog(self.dt);
        }
        
        // print acc maximale entre les trois corps en norme
        //let max_acc = self.bodies.iter().map(|b| b.force.norm()/b.mass ).fold(0.0, f64::max);
        //println!("max acc: {}", max_acc);
        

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
                            8.0e11 as f32 * self.scale,
                            8.0e11 as f32 * self.scale,
                        ),
                    ),
                    egui::Rounding::none(),
                    egui::Stroke::new(1.0, egui::Color32::WHITE),
                );

                // 6) dessine chaque corps en blanc
                for b in &self.bodies {
                    let x = (b.pos.x as f32) * self.scale + center.x;
                    let y = -(b.pos.y as f32) * self.scale + center.y;


                    // radius dépend de la masse radius = b.mass/masse_maximale  * 10.0 
                    //let radius = 7.00* (b.mass / max_mass) as f32 + 4.0;

                    // formule connue du rayon en fct de la masse , rayon du soleil et masse du soleil
                    let radius = ((b.mass / M_0).powf(0.8) * R_0) as f32 * self.scale;



                    //let radius = (b.mass as f32).log(10.0) * 0.2;
                    painter.circle_filled(egui::Pos2::new(x, y), radius , egui::Color32::WHITE);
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

    let _ = eframe::run_native("n_body_problem_force_brute",native_options,Box::new(|_cc| Box::new(app)));
}
