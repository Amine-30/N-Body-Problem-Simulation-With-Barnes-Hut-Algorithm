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

def rk2_step(positions, velocities, masses, dt):
    """
    Implémente l'algorithme d'intégration Runge-Kutta d'ordre 2 (méthode du point milieu).
    
    Arguments:
        positions: Positions actuelles
        velocities: Vitesses actuelles
        masses: Masses des corps
        dt: Pas de temps
    
    Retourne:
        new_positions, new_velocities: Nouvelles positions et vitesses
    """
    # Calculer les accélérations initiales
    accelerations = compute_accelerations(positions, masses)
    
    # Calculer les positions et vitesses intermédiaires (à mi-pas)
    mid_velocities = velocities + 0.5 * accelerations * dt
    mid_positions = positions + 0.5 * velocities * dt
    
    # Calculer les accélérations au point milieu
    mid_accelerations = compute_accelerations(mid_positions, masses)
    
    # Calculer les positions et vitesses finales en utilisant les dérivées au point milieu
    new_positions = positions + mid_velocities * dt
    new_velocities = velocities + mid_accelerations * dt
    
    return new_positions, new_velocities

def rk4_step(positions, velocities, masses, dt):
    """
    Implémente l'algorithme d'intégration Runge-Kutta d'ordre 4.
    
    Arguments:
        positions: Positions actuelles
        velocities: Vitesses actuelles
        masses: Masses des corps
        dt: Pas de temps
    
    Retourne:
        new_positions, new_velocities: Nouvelles positions et vitesses
    """
    # Étape 1: Calculer k1 (dérivées au point initial)
    k1_v = compute_accelerations(positions, masses)
    k1_x = velocities
    
    # Étape 2: Calculer k2 (dérivées au point t + dt/2 en utilisant k1)
    pos_k2 = positions + 0.5 * k1_x * dt
    k2_v = compute_accelerations(pos_k2, masses)
    k2_x = velocities + 0.5 * k1_v * dt
    
    # Étape 3: Calculer k3 (dérivées au point t + dt/2 en utilisant k2)
    pos_k3 = positions + 0.5 * k2_x * dt
    k3_v = compute_accelerations(pos_k3, masses)
    k3_x = velocities + 0.5 * k2_v * dt
    
    # Étape 4: Calculer k4 (dérivées au point t + dt en utilisant k3)
    pos_k4 = positions + k3_x * dt
    k4_v = compute_accelerations(pos_k4, masses)
    k4_x = velocities + k3_v * dt
    
    # Calculer les positions et vitesses finales en combinant les 4 estimations
    new_positions = positions + (dt/6.0) * (k1_x + 2*k2_x + 2*k3_x + k4_x)
    new_velocities = velocities + (dt/6.0) * (k1_v + 2*k2_v + 2*k3_v + k4_v)
    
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
    """Génère des graphiques statiques comparant les méthodes avec des points définis manuellement."""
    # Configuration initiale
    positions_euler = np.array([
        [0.0, 0.0],  # Corps 1
        [1.0, 0.0]   # Corps 2
    ])
    
    velocities_euler = np.array([
        [0.0, 0.5],  # Corps 1
        [0.0, -0.5]  # Corps 2
    ])
    
    # Copier les conditions initiales pour toutes les méthodes
    positions_leapfrog = positions_euler.copy()
    positions_rk2 = positions_euler.copy()
    positions_rk4 = positions_euler.copy()
    
    velocities_leapfrog = velocities_euler.copy()
    velocities_rk2 = velocities_euler.copy()
    velocities_rk4 = velocities_euler.copy()
    
    masses = np.array([1.0, 1.0])
    
    # Historiques pour chaque méthode
    pos_history_euler = [positions_euler.copy()]
    pos_history_leapfrog = [positions_leapfrog.copy()]
    pos_history_rk2 = [positions_rk2.copy()]
    pos_history_rk4 = [positions_rk4.copy()]
    
    energy_history_euler = [calculate_energy(positions_euler, velocities_euler, masses)]
    energy_history_leapfrog = [calculate_energy(positions_leapfrog, velocities_leapfrog, masses)]
    energy_history_rk2 = [calculate_energy(positions_rk2, velocities_rk2, masses)]
    energy_history_rk4 = [calculate_energy(positions_rk4, velocities_rk4, masses)]
    
    # Mesurer le temps d'exécution et simuler chaque méthode
    print("Simulation avec Euler...")
    start_time_euler = time.time()
    for _ in range(n_steps):
        positions_euler, velocities_euler = euler_step(positions_euler, velocities_euler, masses, dt)
        pos_history_euler.append(positions_euler.copy())
        energy_history_euler.append(calculate_energy(positions_euler, velocities_euler, masses))
    euler_time = time.time() - start_time_euler
    
    print("Simulation avec Leapfrog...")
    start_time_leapfrog = time.time()
    for _ in range(n_steps):
        positions_leapfrog, velocities_leapfrog = leapfrog_step(positions_leapfrog, velocities_leapfrog, masses, dt)
        pos_history_leapfrog.append(positions_leapfrog.copy())
        energy_history_leapfrog.append(calculate_energy(positions_leapfrog, velocities_leapfrog, masses))
    leapfrog_time = time.time() - start_time_leapfrog
    
    print("Simulation avec Runge-Kutta ordre 2...")
    start_time_rk2 = time.time()
    for _ in range(n_steps):
        positions_rk2, velocities_rk2 = rk2_step(positions_rk2, velocities_rk2, masses, dt)
        pos_history_rk2.append(positions_rk2.copy())
        energy_history_rk2.append(calculate_energy(positions_rk2, velocities_rk2, masses))
    rk2_time = time.time() - start_time_rk2
    
    print("Simulation avec Runge-Kutta ordre 4...")
    start_time_rk4 = time.time()
    for _ in range(n_steps):
        positions_rk4, velocities_rk4 = rk4_step(positions_rk4, velocities_rk4, masses, dt)
        pos_history_rk4.append(positions_rk4.copy())
        energy_history_rk4.append(calculate_energy(positions_rk4, velocities_rk4, masses))
    rk4_time = time.time() - start_time_rk4
    
    # Conversion en tableaux numpy
    pos_history_euler = np.array(pos_history_euler)
    pos_history_leapfrog = np.array(pos_history_leapfrog)
    pos_history_rk2 = np.array(pos_history_rk2)
    pos_history_rk4 = np.array(pos_history_rk4)
    
    # Calculer les déviations d'énergie relative pour chaque méthode
    energy_deviation_euler = [(e - energy_history_euler[0])/energy_history_euler[0] for e in energy_history_euler]
    energy_deviation_leapfrog = [(e - energy_history_leapfrog[0])/energy_history_leapfrog[0] for e in energy_history_leapfrog]
    energy_deviation_rk2 = [(e - energy_history_rk2[0])/energy_history_rk2[0] for e in energy_history_rk2]
    energy_deviation_rk4 = [(e - energy_history_rk4[0])/energy_history_rk4[0] for e in energy_history_rk4]
    
    # Définir MANUELLEMENT les indices où les chutes d'énergie se produisent
    drop_indices = [150, 800]  # Ajustez ces valeurs selon vos observations
    
    # Création des graphiques
    plt.figure(figsize=(20, 15))
    
    # 1. Trajectoires du premier corps
    plt.subplot(2, 2, 1)
    plt.plot(pos_history_euler[:, 0, 0], pos_history_euler[:, 0, 1], 'r-', label='Euler')
    plt.plot(pos_history_leapfrog[:, 0, 0], pos_history_leapfrog[:, 0, 1], 'b-', label='Leapfrog')
    plt.plot(pos_history_rk2[:, 0, 0], pos_history_rk2[:, 0, 1], 'g-', label='RK2')
    plt.plot(pos_history_rk4[:, 0, 0], pos_history_rk4[:, 0, 1], 'm-', label='RK4')
    
    # Marquer les points de chute d'énergie très visiblement
    for i, idx in enumerate(drop_indices):
        # Utiliser un marqueur très grand et coloré
        plt.scatter(pos_history_euler[idx, 0, 0], pos_history_euler[idx, 0, 1], 
                   s=300, marker='*', color='yellow', edgecolor='black', linewidth=2,
                   zorder=10, label=f"Chute d'énergie #{i+1}" if i == 0 else "")

    
    plt.title('Trajectoire du Corps 1', fontsize=14)
    plt.xlabel('Position x', fontsize=12)
    plt.ylabel('Position y', fontsize=12)
    plt.legend(fontsize=10)
    plt.grid(True)
    
    # 2. Trajectoires du deuxième corps
    plt.subplot(2, 2, 2)
    plt.plot(pos_history_euler[:, 1, 0], pos_history_euler[:, 1, 1], 'r-', label='Euler')
    plt.plot(pos_history_leapfrog[:, 1, 0], pos_history_leapfrog[:, 1, 1], 'b-', label='Leapfrog')
    plt.plot(pos_history_rk2[:, 1, 0], pos_history_rk2[:, 1, 1], 'g-', label='RK2')
    plt.plot(pos_history_rk4[:, 1, 0], pos_history_rk4[:, 1, 1], 'm-', label='RK4')
    
    # Marquer les points de chute d'énergie
    for i, idx in enumerate(drop_indices):
        plt.scatter(pos_history_euler[idx, 1, 0], pos_history_euler[idx, 1, 1], 
                   s=300, marker='*', color='yellow', edgecolor='black', linewidth=2,
                   zorder=10, label=f"Chute d'énergie #{i+1}" if i == 0 else "")

    
    plt.title('Trajectoire du Corps 2', fontsize=14)
    plt.xlabel('Position x', fontsize=12)
    plt.ylabel('Position y', fontsize=12)
    plt.legend(fontsize=10)
    plt.grid(True)
    
    # 3. Conservation de l'énergie
    plt.subplot(2, 2, 3)
    plt.plot(np.arange(len(energy_deviation_euler))*dt, energy_deviation_euler, 'r-', label=f'Euler (Temps: {euler_time:.6f}s)')
    plt.plot(np.arange(len(energy_deviation_leapfrog))*dt, energy_deviation_leapfrog, 'b-', label=f'Leapfrog (Temps: {leapfrog_time:.6f}s)')
    plt.plot(np.arange(len(energy_deviation_rk2))*dt, energy_deviation_rk2, 'g-', label=f'RK2 (Temps: {rk2_time:.6f}s)')
    plt.plot(np.arange(len(energy_deviation_rk4))*dt, energy_deviation_rk4, 'm-', label=f'RK4 (Temps: {rk4_time:.6f}s)')
    
    # Marquer les points de chute d'énergie
    for i, idx in enumerate(drop_indices):
        plt.scatter(idx*dt, energy_deviation_euler[idx], 
                   s=300, marker='*', color='yellow', edgecolor='black', linewidth=2, zorder=10)

    
    plt.title('Conservation de l\'énergie', fontsize=14)
    plt.xlabel('Temps (s)', fontsize=12)
    plt.ylabel('Variation relative d\'énergie (ΔE/E₀)', fontsize=12)
    plt.legend(fontsize=10)
    plt.grid(True)
    
    # 4. Conservation de l'énergie (échelle logarithmique)
    plt.subplot(2, 2, 4)
    plt.semilogy(np.arange(len(energy_deviation_euler))*dt, np.abs(energy_deviation_euler), 'r-', label='Euler')
    plt.semilogy(np.arange(len(energy_deviation_leapfrog))*dt, np.abs(energy_deviation_leapfrog), 'b-', label='Leapfrog')
    plt.semilogy(np.arange(len(energy_deviation_rk2))*dt, np.abs(energy_deviation_rk2), 'g-', label='RK2')
    plt.semilogy(np.arange(len(energy_deviation_rk4))*dt, np.abs(energy_deviation_rk4), 'm-', label='RK4')
    
    # Marquer les points de chute d'énergie
    for i, idx in enumerate(drop_indices):
        plt.scatter(idx*dt, np.abs(energy_deviation_euler[idx]), 
                   s=300, marker='*', color='yellow', edgecolor='black', linewidth=2, zorder=10)

    
    plt.title('Conservation de l\'énergie (échelle log)', fontsize=14)
    plt.xlabel('Temps (s)', fontsize=12)
    plt.ylabel('|ΔE/E₀| (échelle log)', fontsize=12)
    plt.legend(fontsize=10)
    plt.grid(True)
    
    # Ajouter un titre global plus explicitif
    plt.suptitle('Comparaison des méthodes d\'intégration numérique\n' +
                'Les étoiles jaunes ★ indiquent les chutes importantes d\'énergie dans la méthode d\'Euler', 
                 fontsize=16, y=0.98)
    
    plt.tight_layout(rect=[0, 0, 1, 0.95])  # Ajuster pour laisser de la place au titre global
    
    plt.savefig('four_methods_comparison_with_markers.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Afficher les résultats dans la console
    print("\nRésultats de la comparaison:")
    print(f"Temps d'exécution Euler: {euler_time:.6f} secondes")
    print(f"Temps d'exécution Leapfrog: {leapfrog_time:.6f} secondes")
    print(f"Temps d'exécution RK2: {rk2_time:.6f} secondes")
    print(f"Temps d'exécution RK4: {rk4_time:.6f} secondes")
    print(f"Déviation d'énergie finale Euler: {energy_deviation_euler[-1]:.8e}")
    print(f"Déviation d'énergie finale Leapfrog: {energy_deviation_leapfrog[-1]:.8e}")
    print(f"Déviation d'énergie finale RK2: {energy_deviation_rk2[-1]:.8e}")
    print(f"Déviation d'énergie finale RK4: {energy_deviation_rk4[-1]:.8e}")
    
    # Afficher les informations sur les points de chute d'énergie
    print("\nPoints de chute d'énergie pour la méthode d'Euler:")
    for i, idx in enumerate(drop_indices):
        print(f"Chute #{i+1}: Pas {idx}, Temps {idx*dt:.2f}s, Déviation d'énergie: {energy_deviation_euler[idx]:.8f}")
    
    return pos_history_euler, pos_history_leapfrog, pos_history_rk2, pos_history_rk4

def simulate_with_pygame(method, n_steps=5000, dt=0.01):
    """
    Simule le système à deux corps avec pygame pour visualisation en temps réel.
    
    Arguments:
        method: 'euler', 'leapfrog', 'rk2' ou 'rk4'
        n_steps: nombre maximal de pas de simulation
        dt: pas de temps
    """
    # Initialisation de pygame
    pygame.init()
    
    # Dimensions de la fenêtre
    WIDTH, HEIGHT = 800, 600
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    
    # Titre avec la méthode utilisée
    method_names = {
        'euler': "Méthode d'Euler",
        'leapfrog': "Méthode Leapfrog",
        'rk2': "Méthode Runge-Kutta ordre 2",
        'rk4': "Méthode Runge-Kutta ordre 4"
    }
    title = method_names.get(method, f"Méthode {method}")
    pygame.display.set_caption(f"Simulation N-Corps - {title}")
    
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
    
    # Créer une fonction pour réinitialiser la simulation si les corps s'éloignent trop
    def reset_simulation():
        nonlocal positions, velocities, trails, step, initial_energy
        
        # Revenir aux conditions initiales
        positions = np.array([
            [0.0, 0.0],  # Corps 1
            [1.0, 0.0]   # Corps 2
        ])
        
        velocities = np.array([
            [0.0, 0.5],  # Corps 1
            [0.0, -0.5]  # Corps 2
        ])
        
        # Vider les trajectoires
        trails = [[] for _ in range(len(positions))]
        
        # Réinitialiser l'énergie initiale et le compteur de pas
        initial_energy = calculate_energy(positions, velocities, masses)
        step = 0
        print("Simulation réinitialisée - les corps s'étaient trop éloignés.")
    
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
                elif event.key == pygame.K_r:
                    # Réinitialiser la simulation avec la touche R
                    reset_simulation()
        
        # Effacer l'écran
        screen.fill(BLACK)
        
        # Si la simulation n'est pas en pause, calculer le pas suivant
        if not paused:
            # Sélection de la méthode d'intégration
            if method == 'euler':
                positions, velocities = euler_step(positions, velocities, masses, dt)
            elif method == 'leapfrog':
                positions, velocities = leapfrog_step(positions, velocities, masses, dt)
            elif method == 'rk2':
                positions, velocities = rk2_step(positions, velocities, masses, dt)
            elif method == 'rk4':
                positions, velocities = rk4_step(positions, velocities, masses, dt)
            
            # Vérifier si les corps sont trop loin et réinitialiser si nécessaire
            max_distance = 10.0  # Limite arbitraire
            if any(np.abs(pos).max() > max_distance for pos in positions):
                reset_simulation()
                continue  # Passer au prochain cycle de la boucle
            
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
            f"Méthode: {title}",
            f"Pas: {step}/{n_steps}",
            f"Temps: {step * dt:.2f}",
            f"Déviation d'énergie: {energy_deviation:.8e}",
            "Espace: Pause/Reprendre",
            "R: Réinitialiser",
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
    Compare les quatre méthodes d'intégration côte à côte avec Pygame.
    Affiche Euler, Leapfrog, RK2 et RK4 dans une grille 2×2.
    """
    # Initialisation de pygame
    pygame.init()
    
    # Dimensions de la fenêtre
    WIDTH, HEIGHT = 1200, 800
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Comparaison des méthodes d'intégration numérique")
    
    # Couleurs
    WHITE = (255, 255, 255)
    RED = (255, 0, 0)
    BLUE = (0, 0, 255)
    BLACK = (0, 0, 0)
    GRAY = (50, 50, 50)
    
    # Facteur d'échelle pour la visualisation
    scale = 150  # Convertit les unités de simulation en pixels
    
    # Position des centres de chaque quadrant
    center_x_1 = WIDTH // 4
    center_x_2 = 3 * WIDTH // 4
    center_y_1 = HEIGHT // 4
    center_y_2 = 3 * HEIGHT // 4
    
    # Positions des centres pour chaque méthode
    centers = {
        'euler': (center_x_1, center_y_1),    # En haut à gauche
        'leapfrog': (center_x_2, center_y_1), # En haut à droite
        'rk2': (center_x_1, center_y_2),      # En bas à gauche
        'rk4': (center_x_2, center_y_2)       # En bas à droite
    }
    
    # Titres des méthodes
    method_titles = {
        'euler': "Méthode d'Euler",
        'leapfrog': "Méthode Leapfrog",
        'rk2': "Runge-Kutta ordre 2",
        'rk4': "Runge-Kutta ordre 4"
    }
    
    # Conditions initiales identiques pour toutes les méthodes
    initial_positions = np.array([
        [0.0, 0.0],  # Corps 1
        [1.0, 0.0]   # Corps 2
    ])
    
    initial_velocities = np.array([
        [0.0, 0.5],  # Corps 1
        [0.0, -0.5]  # Corps 2
    ])
    
    masses = np.array([1.0, 1.0])
    
    # Dictionnaires pour suivre l'état de chaque méthode
    positions = {
        'euler': initial_positions.copy(),
        'leapfrog': initial_positions.copy(),
        'rk2': initial_positions.copy(),
        'rk4': initial_positions.copy()
    }
    
    velocities = {
        'euler': initial_velocities.copy(),
        'leapfrog': initial_velocities.copy(),
        'rk2': initial_velocities.copy(),
        'rk4': initial_velocities.copy()
    }
    
    # Historique des positions pour les trajectoires
    trail_length = 300  # Réduit pour éviter la surcharge visuelle
    trails = {
        method: [[] for _ in range(2)] for method in positions.keys()
    }
    
    # Énergie initiale pour chaque méthode
    initial_energy = {
        method: calculate_energy(positions[method], velocities[method], masses)
        for method in positions.keys()
    }
    
    # Police pour le texte
    font = pygame.font.SysFont('Arial', 16)
    title_font = pygame.font.SysFont('Arial', 20, bold=True)
    
    # Horloge pour contrôler la vitesse d'affichage
    clock = pygame.time.Clock()
    
    # Variable pour le pas de simulation actuel
    step = 0
    
    # Fonction pour réinitialiser une méthode spécifique
    def reset_method(method):
        positions[method] = initial_positions.copy()
        velocities[method] = initial_velocities.copy()
        trails[method] = [[] for _ in range(2)]
        initial_energy[method] = calculate_energy(positions[method], velocities[method], masses)
    
    # Fonction pour réinitialiser toutes les méthodes
    def reset_all():
        for method in positions.keys():
            reset_method(method)
        nonlocal step
        step = 0
        print("Toutes les simulations ont été réinitialisées.")
    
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
                elif event.key == pygame.K_r:
                    reset_all()
        
        # Effacer l'écran
        screen.fill(BLACK)
        
        # Tracer les lignes de séparation pour la grille 2×2
        pygame.draw.line(screen, GRAY, (WIDTH // 2, 0), (WIDTH // 2, HEIGHT), 2)
        pygame.draw.line(screen, GRAY, (0, HEIGHT // 2), (WIDTH, HEIGHT // 2), 2)
        
        # Si la simulation n'est pas en pause, calculer le pas suivant
        if not paused:
            # Mettre à jour chaque méthode
            step_functions = {
                'euler': euler_step,
                'leapfrog': leapfrog_step,
                'rk2': rk2_step,
                'rk4': rk4_step
            }
            
            # Booléen pour suivre si un reset a eu lieu
            any_reset = False
            
            for method, step_func in step_functions.items():
                # Vérifier d'abord si les corps ne sont pas trop loin
                max_distance = 5.0  # Limite pour éviter que les corps ne sortent trop de l'écran
                if any(np.abs(pos).max() > max_distance for pos in positions[method]):
                    reset_method(method)
                    any_reset = True
                    continue
                
                # Calculer le pas suivant pour cette méthode
                positions[method], velocities[method] = step_func(
                    positions[method], velocities[method], masses, dt
                )
                
                # Enregistrer les positions pour les trajectoires
                for i, pos in enumerate(positions[method]):
                    trails[method][i].append(pos.copy())
                    if len(trails[method][i]) > trail_length:
                        trails[method][i].pop(0)
            
            if not any_reset:
                step += 1
        
        # Pour chaque méthode, dessiner les trajectoires et les corps
        for method, (center_x, center_y) in centers.items():
            # Calculer la déviation d'énergie
            current_energy = calculate_energy(positions[method], velocities[method], masses)
            energy_deviation = (current_energy - initial_energy[method]) / initial_energy[method]
            
            # Dessiner le titre de la méthode
            title_surface = title_font.render(method_titles[method], True, WHITE)
            screen.blit(title_surface, (center_x - title_surface.get_width() // 2, center_y - 140))
            
            # Dessiner les trajectoires
            for i, trail in enumerate(trails[method]):
                color = RED if i == 0 else BLUE
                if len(trail) > 1:
                    points = [(center_x + int(pos[0] * scale), center_y - int(pos[1] * scale)) for pos in trail]
                    pygame.draw.lines(screen, color, False, points, 1)
            
            # Dessiner les corps
            for i, pos in enumerate(positions[method]):
                color = RED if i == 0 else BLUE
                x = center_x + int(pos[0] * scale)
                y = center_y - int(pos[1] * scale)
                pygame.draw.circle(screen, color, (x, y), 6)
            
            # Afficher la déviation d'énergie
            energy_text = font.render(f"ΔE/E₀: {energy_deviation:.2e}", True, WHITE)
            screen.blit(energy_text, (center_x - 70, center_y + 100))
        
        # Afficher les informations globales
        info_text = [
            f"Pas: {step}/{n_steps}",
            f"Temps: {step * dt:.2f}",
            "Espace: Pause/Reprendre",
            "R: Réinitialiser",
            "Échap: Quitter"
        ]
        
        # Dessiner un fond semi-transparent pour le texte
        info_surface = pygame.Surface((250, 100), pygame.SRCALPHA)
        info_surface.fill((0, 0, 0, 128))  # Noir semi-transparent
        screen.blit(info_surface, (10, 10))
        
        # Afficher le texte
        for i, text in enumerate(info_text):
            surface = font.render(text, True, WHITE)
            screen.blit(surface, (20, 20 + i * 20))
        
        # Ajouter une légende pour les corps
        legend_surface = pygame.Surface((150, 50), pygame.SRCALPHA)
        legend_surface.fill((0, 0, 0, 128))
        screen.blit(legend_surface, (WIDTH - 160, 10))
        
        # Dessiner les points de légende
        pygame.draw.circle(screen, RED, (WIDTH - 140, 25), 6)
        pygame.draw.circle(screen, BLUE, (WIDTH - 140, 45), 6)
        
        # Texte de légende
        body1_text = font.render("Corps 1", True, WHITE)
        body2_text = font.render("Corps 2", True, WHITE)
        screen.blit(body1_text, (WIDTH - 120, 20))
        screen.blit(body2_text, (WIDTH - 120, 40))
        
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
    print("1. Graphiques statiques comparant toutes les méthodes")
    print("2. Animation interactive avec la méthode d'Euler")
    print("3. Animation interactive avec la méthode Leapfrog")
    print("4. Animation interactive avec la méthode RK2 (Runge-Kutta ordre 2)")
    print("5. Animation interactive avec la méthode RK4 (Runge-Kutta ordre 4)")
    print("6. Comparaison côte à côte d'Euler et Leapfrog (animation)")
    print("7. Quitter")
    
    while True:
        choice = input("\nEntrez votre choix (1-7): ")
        
        if choice == '1':
            # Graphiques statiques de toutes les méthodes
            compare_methods_static(n_steps=1000, dt=0.01)
        elif choice == '2':
            # Animation Euler
            simulate_with_pygame('euler', n_steps=5000, dt=0.01)
        elif choice == '3':
            # Animation Leapfrog
            simulate_with_pygame('leapfrog', n_steps=5000, dt=0.01)
        elif choice == '4':
            # Animation RK2
            simulate_with_pygame('rk2', n_steps=5000, dt=0.01)
        elif choice == '5':
            # Animation RK4
            simulate_with_pygame('rk4', n_steps=5000, dt=0.01)
        elif choice == '6':
            # Comparaison côte à côte
            simulate_comparison_pygame(n_steps=5000, dt=0.01)
        elif choice == '7':
            # Quitter
            print("Au revoir!")
            break
        else:
            print("Choix invalide. Veuillez entrer un nombre entre 1 et 7.")

if __name__ == "__main__":
    main()