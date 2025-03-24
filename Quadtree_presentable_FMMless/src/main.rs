mod app;
mod particle;
mod force;
mod fmm;

fn main() -> Result<(), eframe::Error> {
    let options = eframe::NativeOptions {
        ..Default::default()
    };
    eframe::run_native(
        "Simulation de particules",
        options,
        Box::new(|_cc| Box::new(app::ParticleApp::new(300))),
    )
}