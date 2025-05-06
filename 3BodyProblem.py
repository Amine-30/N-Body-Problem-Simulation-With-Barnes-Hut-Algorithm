import numpy as np
import pygame
import sys

# Constante gravitationnelle (simplifiée)
G = 1.0

def compute_accelerations(positions, masses):
    """Calcule les accélérations gravitationnelles pour chaque corps."""
    n = len(positions)
    accelerations = np.zeros_like(positions)
    
    for i in range(n):
        for j in range(n):
            if i != j:
                r = positions[j] - positions[i]
                r_mag = np.linalg.norm(r)
                if r_mag < 1e-10:  # Éviter la division par zéro
                    continue
                accelerations[i] += G * masses[j] * r / r_mag**3
    
    return accelerations

def leapfrog_step(positions, velocities, masses, dt):
    """Implémente l'algorithme d'intégration Leapfrog (Verlet vitesse)."""
    # Demi-étape de vitesse
    accelerations = compute_accelerations(positions, masses)
    half_step_velocities = velocities + 0.5 * accelerations * dt
    
    # Mise à jour des positions
    new_positions = positions + half_step_velocities * dt
    
    # Nouveau calcul des accélérations
    new_accelerations = compute_accelerations(new_positions, masses)
    
    # Demi-étape de vitesse finale
    new_velocities = half_step_velocities + 0.5 * new_accelerations * dt
    
    return new_positions, new_velocities

def calculate_energy(positions, velocities, masses):
    """Calcule l'énergie totale du système."""
    n = len(positions)
    
    # Énergie cinétique
    kinetic = 0.5 * sum(masses[i] * np.sum(velocities[i]**2) for i in range(n))
    
    # Énergie potentielle
    potential = 0.0
    for i in range(n):
        for j in range(i+1, n):
            r = np.linalg.norm(positions[i] - positions[j])
            if r < 1e-10:  # Éviter la division par zéro
                continue
            potential -= G * masses[i] * masses[j] / r
    
    return kinetic + potential

def get_solution_data(sol_num):
    """
    Retourne les conditions initiales et la période pour une solution donnée.
    """
    if sol_num == 1:
        # Triple rings lined up (anciennement 1)
        inits = np.array([-0.0347, 1.1856, 0.2693, -1.0020, -0.2328, -0.5978, 
                           0.2495, -0.1076, 0.2059, -0.9396, -0.4553, 1.0471])
        period = 2.9623
        description = "Triple rings lined up"
        
    elif sol_num == 2:
        # Flower in circle (anciennement 2)
        inits = np.array([-0.602885898116520, 0.059162128863347, 0.252709795391000, 
                           0.058254872224370, -0.355389016941814, 0.038323764315145,
                           0.122913546623784, 0.747443868604908, -0.019325586404545,
                           1.369241993562101, -0.103587960218793, -2.116685862168820])
        period = 2.246101255307486
        description = "Flower in circle"
        
    elif sol_num == 3:
        # Montgomery 8 (anciennement 3)
        inits = np.array([-0.97000436, 0.24308753, 0.97000436, -0.24308753, 0, 0,
                           -0.5*0.93240737, -0.5*0.86473146, -0.5*0.93240737, -0.5*0.86473146,
                           0.93240737, 0.86473146])
        period = 5.0
        description = "Montgomery Figure 8"
        
    elif sol_num == 4:
        # Two ovals (anciennement 6)
        inits = np.array([0.486657678894505, 0.755041888583519, -0.681737994414464,
                           0.293660233197210, -0.022596327468640, -0.612645601255358,
                           -0.182709864466916, 0.363013287999004, -0.579074922540872,
                           -0.748157481446087, 0.761784787007641, 0.385144193447218])
        period = 4.012156415940929
        description = "Two ovals (2 on one, 1 on other)"
        
    elif sol_num == 5:
        # 3 lined up ovals (anciennement 8)
        inits = np.array([0.517216786720872, 0.556100331579180, 0.002573889407142,
                           0.116484954113653, -0.202555349022110, -0.731794952123173,
                           0.107632564012758, 0.681725256843756, -0.534918980283418,
                           -0.854885322576851, 0.427286416269208, 0.173160065733631])
        period = 5.179484537709100
        description = "3 lined-up ovals with extra phase"
        
    else:
        # Par défaut, Montgomery 8
        inits = np.array([-0.97000436, 0.24308753, 0.97000436, -0.24308753, 0, 0,
                           -0.5*0.93240737, -0.5*0.86473146, -0.5*0.93240737, -0.5*0.86473146,
                           0.93240737, 0.86473146])
        period = 5.0
        description = "Montgomery Figure 8 (Default)"
    
    return inits, period, description

def simulate_with_pygame(sol_num):
    """
    Simule le problème à trois corps avec pygame en utilisant les conditions initiales
    correspondant au numéro de solution fourni.
    """
    # Obtenir les données de la solution
    inits, period, description = get_solution_data(sol_num)
    
    # Extraire les positions et vitesses initiales
    positions = np.zeros((3, 2))
    velocities = np.zeros((3, 2))
    
    # Formatage des données selon le modèle MATLAB
    for i in range(3):
        positions[i, 0] = inits[i*2]
        positions[i, 1] = inits[i*2 + 1]
        velocities[i, 0] = inits[6 + i*2]
        velocities[i, 1] = inits[7 + i*2]
    
    # Masses égales pour tous les corps
    masses = np.array([1.0, 1.0, 1.0])
    
    # Initialisation de pygame
    pygame.init()
    
    # Dimensions de la fenêtre
    WIDTH, HEIGHT = 1000, 800
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(f"Problème à Trois Corps - {description}")
    
    # Couleurs
    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)
    COLORS = [(255, 0, 0), (0, 0, 255), (0, 255, 0)]  # Rouge, Bleu, Vert
    DARK_GRAY = (30, 30, 30)
    LIGHT_GRAY = (100, 100, 100)
    
    # Position du centre de l'écran
    center_x, center_y = WIDTH // 2, HEIGHT // 2
    
    # Facteur d'échelle pour la visualisation
    scale = 200
    
    # Historique des positions pour tracer les trajectoires
    trail_length = 2000
    trails = [[] for _ in range(len(positions))]
    
    # Pas de temps pour la simulation
    dt = 0.001  # Pas de temps plus petit pour les solutions complexes
    
    # Énergie initiale
    initial_energy = calculate_energy(positions, velocities, masses)
    
    # Polices pour le texte
    font = pygame.font.SysFont('Arial', 16)
    title_font = pygame.font.SysFont('Arial', 24, bold=True)
    
    # Horloge pour contrôler la vitesse d'affichage
    clock = pygame.time.Clock()
    
    # Variables pour la simulation
    pos = positions.copy()
    vel = velocities.copy()
    time_elapsed = 0
    
    # Options d'affichage
    show_trails = True
    show_info = True
    simulation_speed = 1.0  # Facteur de vitesse
    auto_scale = False      # Ajustement automatique de l'échelle
    
    # Boucle principale
    running = True
    paused = False
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    # Réinitialiser
                    pos = positions.copy()
                    vel = velocities.copy()
                    trails = [[] for _ in range(len(positions))]
                    time_elapsed = 0
                elif event.key == pygame.K_t:
                    # Activer/désactiver les trajectoires
                    show_trails = not show_trails
                elif event.key == pygame.K_i:
                    # Activer/désactiver les informations
                    show_info = not show_info
                elif event.key == pygame.K_a:
                    # Activer/désactiver l'échelle automatique
                    auto_scale = not auto_scale
                elif event.key == pygame.K_UP:
                    # Augmenter la vitesse
                    simulation_speed *= 1.5
                elif event.key == pygame.K_DOWN:
                    # Diminuer la vitesse
                    simulation_speed /= 1.5
                elif event.key == pygame.K_PLUS or event.key == pygame.K_KP_PLUS:
                    # Zoomer
                    scale *= 1.1
                elif event.key == pygame.K_MINUS or event.key == pygame.K_KP_MINUS:
                    # Dézoomer
                    scale /= 1.1
        
        # Effacer l'écran
        screen.fill(BLACK)
        
        # Dessiner une grille de fond
        grid_spacing = 50
        for x in range(0, WIDTH, grid_spacing):
            pygame.draw.line(screen, DARK_GRAY, (x, 0), (x, HEIGHT), 1)
        for y in range(0, HEIGHT, grid_spacing):
            pygame.draw.line(screen, DARK_GRAY, (0, y), (WIDTH, y), 1)
        
        # Dessiner les axes
        pygame.draw.line(screen, LIGHT_GRAY, (0, center_y), (WIDTH, center_y), 1)
        pygame.draw.line(screen, LIGHT_GRAY, (center_x, 0), (center_x, HEIGHT), 1)
        
        # Si la simulation n'est pas en pause, calculer le pas suivant
        if not paused:
            # Effectuer plusieurs pas selon la vitesse de simulation
            steps = max(1, int(simulation_speed))
            effective_dt = dt * simulation_speed / steps
            
            for _ in range(steps):
                pos, vel = leapfrog_step(pos, vel, masses, effective_dt)
                time_elapsed += effective_dt
                
                # Ajouter les positions actuelles aux trajectoires
                for i, p in enumerate(pos):
                    trails[i].append(p.copy())
                    # Limiter la longueur des trajectoires
                    if len(trails[i]) > trail_length:
                        trails[i].pop(0)
        
        # Ajuster l'échelle automatiquement si activé
        if auto_scale and trails[0]:
            max_pos = 0
            for trail in trails:
                if trail:
                    trail_max = max(np.max(np.abs(trail)), 0.1)
                    max_pos = max(max_pos, trail_max)
            target_scale = min(WIDTH, HEIGHT) * 0.4 / max_pos
            # Ajustement progressif de l'échelle
            scale = 0.95 * scale + 0.05 * target_scale
        
        # Calculer l'énergie actuelle et sa déviation
        current_energy = calculate_energy(pos, vel, masses)
        energy_deviation = (current_energy - initial_energy) / abs(initial_energy) if initial_energy != 0 else 0
        
        # Tracer les trajectoires si activé
        if show_trails:
            for i, trail in enumerate(trails):
                if len(trail) > 1:
                    points = [(center_x + int(p[0] * scale), center_y - int(p[1] * scale)) for p in trail]
                    if len(points) > 1:  # S'assurer qu'il y a au moins 2 points
                        pygame.draw.lines(screen, COLORS[i], False, points, 2)
        
        # Dessiner les corps
        for i, p in enumerate(pos):
            x = center_x + int(p[0] * scale)
            y = center_y - int(p[1] * scale)
            
            # Taille proportionnelle à la masse
            radius = 6
            
            # Dessiner un cercle rempli pour chaque corps
            pygame.draw.circle(screen, COLORS[i], (x, y), radius)
            
            # Ajouter un cercle blanc extérieur pour mieux voir les corps
            pygame.draw.circle(screen, WHITE, (x, y), radius + 1, 1)
            
            # Étiquette pour chaque corps si les informations sont activées
            if show_info:
                label = font.render(f"Corps {i+1}", True, WHITE)
                screen.blit(label, (x + 10, y - 10))
        
        # Afficher le titre
        title_surface = title_font.render(description, True, WHITE)
        screen.blit(title_surface, (center_x - title_surface.get_width() // 2, 20))
        
        # Afficher les informations si activées
        if show_info:
            info_text = [
                f"Temps: {time_elapsed:.3f} (Période: {period:.3f})",
                f"Phase: {(time_elapsed % period) / period:.2f} de la période",
                f"Échelle: {scale:.1f}" + (" (Auto)" if auto_scale else ""),
                f"Vitesse: {simulation_speed:.1f}x",
                f"Déviation d'énergie: {energy_deviation:.8e}",
                "Contrôles:",
                "Espace: Pause/Reprendre",
                "R: Réinitialiser",
                "T: Afficher/Masquer trajectoires",
                "I: Afficher/Masquer infos",
                "A: Échelle automatique",
                "↑/↓: Augmenter/Diminuer vitesse",
                "+/-: Zoomer/Dézoomer",
                "Échap: Quitter"
            ]
            
            # Créer une surface semi-transparente pour le panneau d'information
            info_panel = pygame.Surface((250, 360), pygame.SRCALPHA)
            info_panel.fill((0, 0, 0, 180))  # Noir semi-transparent
            screen.blit(info_panel, (10, 10))
            
            # Afficher les textes d'information
            for i, text in enumerate(info_text):
                surface = font.render(text, True, WHITE)
                screen.blit(surface, (20, 20 + i * 24))
        
        # Mettre à jour l'affichage
        pygame.display.flip()
        
        # Limiter la vitesse d'affichage
        clock.tick(60)
    
    pygame.quit()
    return True

def main():
    """
    Menu principal pour choisir la configuration à simuler.
    """
    print("\n===== SIMULATION DU PROBLÈME À TROIS CORPS =====")
    print("Sélectionnez une configuration périodique à simuler:")
    print("1. Triple rings lined up")
    print("2. Flower in circle")
    print("3. Montgomery Figure 8")
    print("4. Two ovals (2 on one, 1 on other)")
    print("5. 3 lined-up ovals with extra phase")
    print("0. Quitter")
    
    valid_choices = [1, 2, 3, 4, 5]
    
    while True:
        try:
            choice = int(input("\nEntrez votre choix (0-5): "))
            
            if choice == 0:
                print("Au revoir!")
                break
            elif choice in valid_choices:
                simulate_with_pygame(choice)
                
                # Après la simulation, demander si l'utilisateur veut essayer une autre configuration
                again = input("\nVoulez-vous essayer une autre configuration? (o/n): ")
                if again.lower() != 'o':
                    print("Au revoir!")
                    break
            else:
                print("Choix invalide. Veuillez entrer un nombre entre 0 et 5.")
        except ValueError:
            print("Entrée invalide. Veuillez entrer un nombre.")

if __name__ == "__main__":
    main()