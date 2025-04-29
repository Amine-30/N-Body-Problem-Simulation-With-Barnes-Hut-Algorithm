import numpy as np
import matplotlib.pyplot as plt
import time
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

def euler_step(positions, velocities, masses, dt):
    """Implémente l'algorithme d'intégration d'Euler explicite."""
    accelerations = compute_accelerations(positions, masses)
    new_velocities = velocities + accelerations * dt
    new_positions = positions + velocities * dt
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
            potential -= G * masses[i] * masses[j] / r
    
    return kinetic + potential

def compare_methods_static(n_steps=1000, dt=0.01):
    """Génère des graphiques statiques comparant les méthodes."""
    # Configuration initiale
    positions_euler = np.array([
        [0.0, 0.0],  # Corps 1
        [1.0, 0.0]   # Corps 2
    ])
    
    velocities_euler = np.array([
        [0.0, 0.5],  # Corps 1
        [0.0, -0.5]  # Corps 2
    ])
    
    positions_leapfrog = positions_euler.copy()
    velocities_leapfrog = velocities_euler.copy()
    
    masses = np.array([1.0, 1.0])
    
    # Historiques
    pos_history_euler = [positions_euler.copy()]
    energy_history_euler = [calculate_energy(positions_euler, velocities_euler, masses)]
    
    pos_history_leapfrog = [positions_leapfrog.copy()]
    energy_history_leapfrog = [calculate_energy(positions_leapfrog, velocities_leapfrog, masses)]
    
    # Mesurer le temps d'exécution
    start_time_euler = time.time()
    for _ in range(n_steps):
        positions_euler, velocities_euler = euler_step(positions_euler, velocities_euler, masses, dt)
        pos_history_euler.append(positions_euler.copy())
        energy_history_euler.append(calculate_energy(positions_euler, velocities_euler, masses))
    euler_time = time.time() - start_time_euler
    
    start_time_leapfrog = time.time()
    for _ in range(n_steps):
        positions_leapfrog, velocities_leapfrog = leapfrog_step(positions_leapfrog, velocities_leapfrog, masses, dt)
        pos_history_leapfrog.append(positions_leapfrog.copy())
        energy_history_leapfrog.append(calculate_energy(positions_leapfrog, velocities_leapfrog, masses))
    leapfrog_time = time.time() - start_time_leapfrog
    
    # Conversion en tableaux numpy
    pos_history_euler = np.array(pos_history_euler)
    pos_history_leapfrog = np.array(pos_history_leapfrog)
    
    # Calcul des déviations d'énergie
    energy_deviation_euler = [(e - energy_history_euler[0])/energy_history_euler[0] for e in energy_history_euler]
    energy_deviation_leapfrog = [(e - energy_history_leapfrog[0])/energy_history_leapfrog[0] for e in energy_history_leapfrog]
    
    # Création des graphiques
    plt.figure(figsize=(15, 10))
    
    # Trajectoires du premier corps
    plt.subplot(2, 2, 1)
    plt.plot(pos_history_euler[:, 0, 0], pos_history_euler[:, 0, 1], 'r-', label='Euler')
    plt.plot(pos_history_leapfrog[:, 0, 0], pos_history_leapfrog[:, 0, 1], 'b-', label='Leapfrog')
    plt.title('Trajectoire du Corps 1')
    plt.xlabel('Position x')
    plt.ylabel('Position y')
    plt.legend()
    plt.grid(True)
    
    # Trajectoires du deuxième corps
    plt.subplot(2, 2, 2)
    plt.plot(pos_history_euler[:, 1, 0], pos_history_euler[:, 1, 1], 'r-', label='Euler')
    plt.plot(pos_history_leapfrog[:, 1, 0], pos_history_leapfrog[:, 1, 1], 'b-', label='Leapfrog')
    plt.title('Trajectoire du Corps 2')
    plt.xlabel('Position x')
    plt.ylabel('Position y')
    plt.legend()
    plt.grid(True)
    
    # Conservation de l'énergie
    plt.subplot(2, 1, 2)
    plt.plot(energy_deviation_euler, 'r-', label=f'Euler (Temps: {euler_time:.6f}s)')
    plt.plot(energy_deviation_leapfrog, 'b-', label=f'Leapfrog (Temps: {leapfrog_time:.6f}s)')
    plt.title('Conservation de l\'énergie')
    plt.xlabel('Pas de temps')
    plt.ylabel('Variation relative d\'énergie (ΔE/E₀)')
    plt.legend()
    plt.grid(True)
    
    plt.tight_layout()
    plt.savefig('two_body_comparison.png')
    plt.show()
    
    print(f"Temps d'exécution Euler: {euler_time:.6f} secondes")
    print(f"Temps d'exécution Leapfrog: {leapfrog_time:.6f} secondes")
    print(f"Déviation d'énergie finale Euler: {energy_deviation_euler[-1]:.8f}")
    print(f"Déviation d'énergie finale Leapfrog: {energy_deviation_leapfrog[-1]:.8f}")
    
    # Retourner les historiques de position pour une utilisation ultérieure
    return pos_history_euler, pos_history_leapfrog

def simulate_with_pygame(method, n_steps=5000, dt=0.01):
    """
    Simule le système à deux corps avec pygame pour visualisation en temps réel.
    
    Arguments:
        method: 'euler' ou 'leapfrog'
        n_steps: nombre maximal de pas de simulation
        dt: pas de temps
    """
    # Initialisation de pygame
    pygame.init()
    
    # Dimensions de la fenêtre
    WIDTH, HEIGHT = 800, 600
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(f"Simulation N-Corps - Méthode {method}")
    
    # Couleurs
    WHITE = (255, 255, 255)
    RED = (255, 0, 0)
    BLUE = (0, 0, 255)
    BLACK = (0, 0, 0)
    
    # Facteur d'échelle pour la visualisation
    scale = 200  # Convertit les unités de simulation en pixels
    
    # Position du centre de l'écran
    center_x, center_y = WIDTH // 2, HEIGHT // 2
    
    # Conditions initiales
    positions = np.array([
        [0.0, 0.0],  # Corps 1
        [1.0, 0.0]   # Corps 2
    ])
    
    velocities = np.array([
        [0.0, 0.5],  # Corps 1
        [0.0, -0.5]  # Corps 2
    ])
    
    masses = np.array([1.0, 1.0])
    
    # Historique des positions pour tracer les trajectoires
    trail_length = 500
    trails = [[] for _ in range(len(positions))]
    
    # Énergie initiale
    initial_energy = calculate_energy(positions, velocities, masses)
    
    # Police pour le texte
    font = pygame.font.SysFont('Arial', 16)
    
    # Horloge pour contrôler la vitesse d'affichage
    clock = pygame.time.Clock()
    
    # Variable pour le pas de simulation actuel
    step = 0
    
    # Boucle principale
    running = True
    paused = False
    while running and step < n_steps:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_ESCAPE:
                    running = False
        
        # Effacer l'écran
        screen.fill(BLACK)
        
        # Si la simulation n'est pas en pause, calculer le pas suivant
        if not paused:
            # Sélection de la méthode d'intégration
            if method == 'euler':
                positions, velocities = euler_step(positions, velocities, masses, dt)
            elif method == 'leapfrog':
                positions, velocities = leapfrog_step(positions, velocities, masses, dt)
            
            # Ajouter les positions actuelles aux trajectoires
            for i, pos in enumerate(positions):
                trails[i].append(pos.copy())
                # Limiter la longueur des trajectoires
                if len(trails[i]) > trail_length:
                    trails[i].pop(0)
            
            step += 1
        
        # Calculer l'énergie actuelle et sa déviation
        current_energy = calculate_energy(positions, velocities, masses)
        energy_deviation = (current_energy - initial_energy) / initial_energy
        
        # Tracer les trajectoires
        for i, trail in enumerate(trails):
            color = RED if i == 0 else BLUE
            if len(trail) > 1:
                points = [(center_x + int(pos[0] * scale), center_y - int(pos[1] * scale)) for pos in trail]
                pygame.draw.lines(screen, color, False, points, 1)
        
        # Dessiner les corps
        for i, pos in enumerate(positions):
            color = RED if i == 0 else BLUE
            x = center_x + int(pos[0] * scale)
            y = center_y - int(pos[1] * scale)
            radius = 8  # Taille des corps
            pygame.draw.circle(screen, color, (x, y), radius)
            
            # Étiquette pour chaque corps
            label = font.render(f"Corps {i+1}", True, WHITE)
            screen.blit(label, (x + 10, y - 10))
        
        # Afficher les informations sur l'écran
        info_text = [
            f"Méthode: {method}",
            f"Pas: {step}/{n_steps}",
            f"Temps: {step * dt:.2f}",
            f"Déviation d'énergie: {energy_deviation:.8f}",
            "Espace: Pause/Reprendre",
            "Échap: Quitter"
        ]
        
        for i, text in enumerate(info_text):
            surface = font.render(text, True, WHITE)
            screen.blit(surface, (10, 10 + i * 20))
        
        # Mettre à jour l'affichage
        pygame.display.flip()
        
        # Limiter la vitesse d'affichage
        clock.tick(60)
    
    pygame.quit()

def simulate_comparison_pygame(n_steps=5000, dt=0.01):
    """
    Compare les deux méthodes côte à côte avec Pygame.
    """
    # Initialisation de pygame
    pygame.init()
    
    # Dimensions de la fenêtre
    WIDTH, HEIGHT = 1200, 600
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Comparaison Euler vs Leapfrog")
    
    # Couleurs
    WHITE = (255, 255, 255)
    RED = (255, 0, 0)
    BLUE = (0, 0, 255)
    BLACK = (0, 0, 0)
    GRAY = (50, 50, 50)
    
    # Facteur d'échelle pour la visualisation
    scale = 150  # Convertit les unités de simulation en pixels
    
    # Position des centres de chaque moitié d'écran
    center_x_euler = WIDTH // 4
    center_x_leapfrog = 3 * WIDTH // 4
    center_y = HEIGHT // 2
    
    # Conditions initiales identiques pour les deux méthodes
    positions_euler = np.array([
        [0.0, 0.0],  # Corps 1
        [1.0, 0.0]   # Corps 2
    ])
    
    velocities_euler = np.array([
        [0.0, 0.5],  # Corps 1
        [0.0, -0.5]  # Corps 2
    ])
    
    positions_leapfrog = positions_euler.copy()
    velocities_leapfrog = velocities_euler.copy()
    
    masses = np.array([1.0, 1.0])
    
    # Historique des positions pour tracer les trajectoires
    trail_length = 500
    trails_euler = [[] for _ in range(len(positions_euler))]
    trails_leapfrog = [[] for _ in range(len(positions_leapfrog))]
    
    # Énergie initiale
    initial_energy_euler = calculate_energy(positions_euler, velocities_euler, masses)
    initial_energy_leapfrog = calculate_energy(positions_leapfrog, velocities_leapfrog, masses)
    
    # Police pour le texte
    font = pygame.font.SysFont('Arial', 16)
    
    # Horloge pour contrôler la vitesse d'affichage
    clock = pygame.time.Clock()
    
    # Variable pour le pas de simulation actuel
    step = 0
    
    # Boucle principale
    running = True
    paused = False
    while running and step < n_steps:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_ESCAPE:
                    running = False
        
        # Effacer l'écran
        screen.fill(BLACK)
        
        # Tracer une ligne de séparation au milieu
        pygame.draw.line(screen, GRAY, (WIDTH // 2, 0), (WIDTH // 2, HEIGHT), 2)
        
        # Si la simulation n'est pas en pause, calculer le pas suivant
        if not paused:
            # Méthode d'Euler
            positions_euler, velocities_euler = euler_step(positions_euler, velocities_euler, masses, dt)
            
            # Méthode Leapfrog
            positions_leapfrog, velocities_leapfrog = leapfrog_step(positions_leapfrog, velocities_leapfrog, masses, dt)
            
            # Ajouter les positions actuelles aux trajectoires
            for i, pos in enumerate(positions_euler):
                trails_euler[i].append(pos.copy())
                if len(trails_euler[i]) > trail_length:
                    trails_euler[i].pop(0)
            
            for i, pos in enumerate(positions_leapfrog):
                trails_leapfrog[i].append(pos.copy())
                if len(trails_leapfrog[i]) > trail_length:
                    trails_leapfrog[i].pop(0)
            
            step += 1
        
        # Calculer les déviations d'énergie
        energy_euler = calculate_energy(positions_euler, velocities_euler, masses)
        energy_deviation_euler = (energy_euler - initial_energy_euler) / initial_energy_euler
        
        energy_leapfrog = calculate_energy(positions_leapfrog, velocities_leapfrog, masses)
        energy_deviation_leapfrog = (energy_leapfrog - initial_energy_leapfrog) / initial_energy_leapfrog
        
        # Titres des deux méthodes
        euler_title = font.render("Méthode d'Euler", True, WHITE)
        leapfrog_title = font.render("Méthode Leapfrog", True, WHITE)
        screen.blit(euler_title, (center_x_euler - 50, 10))
        screen.blit(leapfrog_title, (center_x_leapfrog - 50, 10))
        
        # Tracer les trajectoires pour Euler
        for i, trail in enumerate(trails_euler):
            color = RED if i == 0 else BLUE
            if len(trail) > 1:
                points = [(center_x_euler + int(pos[0] * scale), center_y - int(pos[1] * scale)) for pos in trail]
                pygame.draw.lines(screen, color, False, points, 1)
        
        # Tracer les trajectoires pour Leapfrog
        for i, trail in enumerate(trails_leapfrog):
            color = RED if i == 0 else BLUE
            if len(trail) > 1:
                points = [(center_x_leapfrog + int(pos[0] * scale), center_y - int(pos[1] * scale)) for pos in trail]
                pygame.draw.lines(screen, color, False, points, 1)
        
        # Dessiner les corps pour Euler
        for i, pos in enumerate(positions_euler):
            color = RED if i == 0 else BLUE
            x = center_x_euler + int(pos[0] * scale)
            y = center_y - int(pos[1] * scale)
            pygame.draw.circle(screen, color, (x, y), 8)
        
        # Dessiner les corps pour Leapfrog
        for i, pos in enumerate(positions_leapfrog):
            color = RED if i == 0 else BLUE
            x = center_x_leapfrog + int(pos[0] * scale)
            y = center_y - int(pos[1] * scale)
            pygame.draw.circle(screen, color, (x, y), 8)
        
        # Informations sur l'écran pour chaque méthode
        euler_info = [
            f"Pas: {step}/{n_steps}",
            f"Temps: {step * dt:.2f}",
            f"Déviation d'énergie: {energy_deviation_euler:.8f}"
        ]
        
        leapfrog_info = [
            f"Pas: {step}/{n_steps}",
            f"Temps: {step * dt:.2f}",
            f"Déviation d'énergie: {energy_deviation_leapfrog:.8f}"
        ]
        
        # Afficher les informations pour Euler
        for i, text in enumerate(euler_info):
            surface = font.render(text, True, WHITE)
            screen.blit(surface, (10, 40 + i * 20))
        
        # Afficher les informations pour Leapfrog
        for i, text in enumerate(leapfrog_info):
            surface = font.render(text, True, WHITE)
            screen.blit(surface, (WIDTH // 2 + 10, 40 + i * 20))
        
        # Instructions en bas de l'écran
        instructions = font.render("Espace: Pause/Reprendre  |  Échap: Quitter", True, WHITE)
        screen.blit(instructions, (WIDTH // 2 - 150, HEIGHT - 30))
        
        # Mettre à jour l'affichage
        pygame.display.flip()
        
        # Limiter la vitesse d'affichage
        clock.tick(60)
    
    pygame.quit()

def main():
    """
    Menu principal permettant de choisir le type de simulation.
    """
    print("\n=== SIMULATION DU PROBLÈME À DEUX CORPS ===")
    print("1. Graphiques statiques comparant Euler et Leapfrog")
    print("2. Animation interactive avec la méthode d'Euler")
    print("3. Animation interactive avec la méthode Leapfrog")
    print("4. Comparaison côte à côte des deux méthodes (animation)")
    print("5. Quitter")
    
    while True:
        choice = input("\nEntrez votre choix (1-5): ")
        
        if choice == '1':
            # Graphiques statiques
            compare_methods_static(n_steps=1000, dt=0.01)
        elif choice == '2':
            # Animation Euler
            simulate_with_pygame('euler', n_steps=5000, dt=0.01)
        elif choice == '3':
            # Animation Leapfrog
            simulate_with_pygame('leapfrog', n_steps=5000, dt=0.01)
        elif choice == '4':
            # Comparaison côte à côte
            simulate_comparison_pygame(n_steps=5000, dt=0.01)
        elif choice == '5':
            # Quitter
            print("Au revoir!")
            break
        else:
            print("Choix invalide. Veuillez entrer un nombre entre 1 et 5.")

if __name__ == "__main__":
    main()