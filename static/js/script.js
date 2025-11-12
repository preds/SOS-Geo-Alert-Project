// --- GESTIONNAIRE GLOBAL DES COULEURS ---
class GlobalColorManager {
    constructor() {
        this.initialized = false;
        this.init();
    }

    init() {
        if (this.initialized) return;
        
        this.applySavedColors();
        this.setupGlobalEventListeners();
        this.setupMutationObserver();
        this.initialized = true;
    }

    // Appliquer les couleurs sauvegardées
    applySavedColors() {
        const savedPrimary = localStorage.getItem('primaryColor');
        const savedSecondary = localStorage.getItem('secondaryColor');

        if (savedPrimary) {
            this.applyPrimaryColor(savedPrimary, false);
        }

        if (savedSecondary) {
            this.applySecondaryColor(savedSecondary, false);
        } else {
            // Appliquer la couleur secondaire par défaut
            this.applySecondaryColor('#a53860', false);
        }

        // Mettre à jour tous les éléments de la page
        this.updateAllElements();
    }

    // Appliquer la couleur primaire
    applyPrimaryColor(color, save = true) {
        document.documentElement.style.setProperty('--blue-dark', color);
        document.documentElement.style.setProperty('--title-color', color);
        
        if (save) {
            localStorage.setItem('primaryColor', color);
        }
        
        // Mettre à jour la couleur du titre
        this.updateTitleColor();
        
        // Mettre à jour les éléments spécifiques
        this.updatePrimaryElements();
    }

    // Appliquer la couleur secondaire
    applySecondaryColor(color, save = true) {
        // Mettre à jour les variables CSS
        document.documentElement.style.setProperty('--secondary-color', color);
        document.documentElement.style.setProperty('--turquoise', color);
        
        // Calculer et mettre à jour la version RGB
        const rgb = this.hexToRgb(color);
        if (rgb) {
            const rgbString = `${rgb.r}, ${rgb.g}, ${rgb.b}`;
            document.documentElement.style.setProperty('--secondary-color-rgb', rgbString);
        }
        
        if (save) {
            localStorage.setItem('secondaryColor', color);
        }
        
        // Mettre à jour tous les éléments qui utilisent cette couleur
        this.updateAllElements();
        
        // Forcer une mise à jour visuelle
        this.forceVisualUpdate();
    }

    // Mettre à jour la couleur du titre
    updateTitleColor() {
        const titleElement = document.getElementById('page-title');
        if (titleElement) {
            const titleColor = getComputedStyle(document.documentElement).getPropertyValue('--title-color').trim();
            titleElement.style.color = titleColor;
        }
    }

    // Mettre à jour tous les éléments qui utilisent la couleur primaire
    updatePrimaryElements() {
        // Éléments avec la couleur primaire (titres, en-têtes, etc.)
        const primaryElements = document.querySelectorAll('[class*="primary"], [class*="title"]');
        primaryElements.forEach(el => {
            el.style.color = getComputedStyle(document.documentElement).getPropertyValue('--blue-dark').trim();
        });
    }

    // Mettre à jour tous les éléments qui utilisent la couleur secondaire
    updateSecondaryElements() {
        const secondaryColor = getComputedStyle(document.documentElement).getPropertyValue('--secondary-color').trim();
        const rgbColor = getComputedStyle(document.documentElement).getPropertyValue('--secondary-color-rgb').trim();

        // 1. Boutons primaires
        document.querySelectorAll('.btn-primary').forEach(btn => {
            btn.style.backgroundColor = secondaryColor;
            btn.style.borderColor = secondaryColor;
        });

        // 2. Badges et statuts
        document.querySelectorAll('.status-in-progress, .status-badge.status-in-progress').forEach(badge => {
            badge.style.backgroundColor = `rgba(${rgbColor}, 0.1)`;
            badge.style.color = secondaryColor;
        });

        // 3. Onglets actifs
        document.querySelectorAll('.tab-button.active').forEach(tab => {
            tab.style.color = secondaryColor;
            tab.style.borderBottomColor = secondaryColor;
            tab.style.background = `rgba(${rgbColor}, 0.1)`;
        });

        // 4. Cartes de statistiques
        document.querySelectorAll('.stat-card').forEach(card => {
            card.style.borderLeftColor = secondaryColor;
        });

        document.querySelectorAll('.stat-value').forEach(value => {
            value.style.color = secondaryColor;
        });

        // 5. Icônes d'alerte danger
        document.querySelectorAll('.alert-icon.danger').forEach(icon => {
            icon.style.color = secondaryColor;
        });

        // 6. Boutons d'action au survol
        document.querySelectorAll('.btn-action').forEach(btn => {
            btn.addEventListener('mouseenter', function() {
                this.style.color = secondaryColor;
            });
            btn.addEventListener('mouseleave', function() {
                this.style.color = '#6b7280';
            });
        });

        // 7. Pagination active
        document.querySelectorAll('.page-item.active .page-link').forEach(link => {
            link.style.backgroundColor = secondaryColor;
            link.style.borderColor = secondaryColor;
        });

        // 8. Boutons secondaires
        document.querySelectorAll('.btn-secondary').forEach(btn => {
            btn.style.borderColor = secondaryColor;
            btn.style.color = secondaryColor;
        });

        // 9. Éléments de formulaire focus
        document.querySelectorAll('input:focus, select:focus, textarea:focus').forEach(input => {
            input.style.borderColor = secondaryColor;
            input.style.boxShadow = `0 0 0 3px rgba(${rgbColor}, 0.1)`;
        });

        // 10. Dropdown export
        document.querySelectorAll('.export-option').forEach(option => {
            option.addEventListener('mouseenter', function() {
                this.style.color = secondaryColor;
            });
            option.addEventListener('mouseleave', function() {
                this.style.color = 'var(--text-primary)';
            });
        });
    }

    // Mettre à jour tous les éléments
    updateAllElements() {
        this.updateTitleColor();
        this.updatePrimaryElements();
        this.updateSecondaryElements();
    }

    // Forcer une mise à jour visuelle
    forceVisualUpdate() {
        // Technique pour forcer le repaint
        document.body.style.display = 'none';
        document.body.offsetHeight; // Trigger reflow
        document.body.style.display = '';
    }

    // Convertir hex en RGB
    hexToRgb(hex) {
        hex = hex.replace('#', '');
        
        if (hex.length === 3) {
            hex = hex[0] + hex[0] + hex[1] + hex[1] + hex[2] + hex[2];
        }
        
        const r = parseInt(hex.substring(0, 2), 16);
        const g = parseInt(hex.substring(2, 4), 16);
        const b = parseInt(hex.substring(4, 6), 16);
        
        return { r, g, b };
    }

    // Configurer les écouteurs d'événements globaux
    setupGlobalEventListeners() {
        // Écouter les changements de couleur depuis le customiseur
        document.addEventListener('themeColorChanged', (e) => {
            if (e.detail.type === 'primary') {
                this.applyPrimaryColor(e.detail.color);
            } else if (e.detail.type === 'secondary') {
                this.applySecondaryColor(e.detail.color);
            }
            
            // Mettre à jour tous les éléments
            setTimeout(() => this.updateAllElements(), 50);
        });

        // Écouter les changements de thème
        document.addEventListener('themeChanged', () => {
            setTimeout(() => this.updateAllElements(), 100);
        });
    }

    // Observer les changements du DOM pour les nouvelles pages
    setupMutationObserver() {
        const observer = new MutationObserver((mutations) => {
            mutations.forEach((mutation) => {
                if (mutation.type === 'childList' && mutation.addedNodes.length > 0) {
                    // Vérifier si de nouveaux éléments pertinents ont été ajoutés
                    setTimeout(() => this.updateAllElements(), 100);
                }
            });
        });

        observer.observe(document.body, {
            childList: true,
            subtree: true
        });
    }
}

// Initialiser le gestionnaire global des couleurs
const globalColorManager = new GlobalColorManager();

// --- FONCTIONS UTILITAIRES ---

// Fonction pour mettre à jour les cartes de statistiques
function updateStatsCards() {
    const statCards = document.querySelectorAll('.stat-card');
    const statValues = document.querySelectorAll('.stat-value');
    const exportButtons = document.querySelectorAll('.header-actions .btn-secondary');
    
    const secondaryColor = getComputedStyle(document.documentElement).getPropertyValue('--secondary-color').trim();
    const rgbColor = getComputedStyle(document.documentElement).getPropertyValue('--secondary-color-rgb').trim();
    
    // Mettre à jour les cartes de statistiques
    statCards.forEach(card => {
        card.style.borderLeftColor = secondaryColor;
    });
    
    // Mettre à jour les valeurs
    statValues.forEach(value => {
        value.style.color = secondaryColor;
    });
    
    // Mettre à jour les boutons d'export
    exportButtons.forEach(btn => {
        btn.style.borderColor = secondaryColor;
        btn.style.color = secondaryColor;
    });
}

// --- TOGGLE DE LA SIDEBAR ---
function initSidebarToggle() {
    const menuToggle = document.getElementById('menu-toggle');
    const sidebar = document.getElementById('sidebar');
    
    if (!menuToggle || !sidebar) return;
    
    let overlay = document.getElementById('sidebar-overlay');
    if (!overlay) {
        overlay = document.createElement('div');
        overlay.id = 'sidebar-overlay';
        document.body.appendChild(overlay);
        
        overlay.addEventListener('click', function() {
            sidebar.classList.remove('open');
            overlay.classList.remove('active');
        });
    }
    
    menuToggle.addEventListener('click', function(e) {
        e.stopPropagation();
        sidebar.classList.toggle('open');
        overlay.classList.toggle('active');
    });
    
    window.addEventListener('resize', function() {
        const isMobile = window.matchMedia('(max-width: 992px)').matches;
        
        if (!isMobile) {
            sidebar.classList.remove('open');
            overlay.classList.remove('active');
        }
    });
}

// --- INITIALISATION DU MENU UTILISATEUR ---
function initUserMenu() {
    const userMenu = document.getElementById('user-menu');
    const dropdownMenu = document.getElementById('user-dropdown-menu');
    
    if (userMenu && dropdownMenu) {
        userMenu.addEventListener('click', function(e) {
            e.stopPropagation();
            dropdownMenu.classList.toggle('show');
        });
        
        document.addEventListener('click', function() {
            dropdownMenu.classList.remove('show');
        });
        
        dropdownMenu.addEventListener('click', function(e) {
            e.stopPropagation();
        });
    }
}

// --- GESTION DU THÈME ---
function initTheme() {
    const themeToggle = document.getElementById('theme-toggle');
    if (!themeToggle) return;

    const currentTheme = localStorage.getItem('theme') || 'light';
    document.body.setAttribute('data-theme', currentTheme);
    themeToggle.checked = currentTheme === 'dark';

    // Mettre à jour les couleurs
    globalColorManager.updateAllElements();

    themeToggle.addEventListener('change', (e) => {
        const theme = e.target.checked ? 'dark' : 'light';
        document.body.setAttribute('data-theme', theme);
        localStorage.setItem('theme', theme);
        
        // Mettre à jour les couleurs
        globalColorManager.updateAllElements();

        // Déclencher l'événement de changement de thème
        document.dispatchEvent(new CustomEvent('themeChanged'));

        // Mettre à jour les cartes Mapbox
        if (typeof updateMapStylesOnThemeChange === 'function') {
            setTimeout(updateMapStylesOnThemeChange, 100);
        }
    });
}

// --- THEME CUSTOMIZER ---
function initThemeCustomizer() {
    const customizerToggle = document.getElementById('theme-customizer-toggle');
    const customizerPanel = document.getElementById('theme-customizer-panel');
    const customizerCloseBtn = document.getElementById('customizer-close-btn');
    const resetColorsBtn = document.getElementById('reset-colors-btn');
    const primaryColorSwatches = document.getElementById('primary-color-swatches');
    const secondaryColorSwatches = document.getElementById('secondary-color-swatches');

    if (!customizerToggle || !customizerPanel) return;

    // Fonction pour réinitialiser les couleurs
    function resetColors() {
        const defaultPrimary = '#2D6EEF';
        const defaultSecondary = '#a53860';
        
        globalColorManager.applyPrimaryColor(defaultPrimary);
        globalColorManager.applySecondaryColor(defaultSecondary);
        
        localStorage.removeItem('primaryColor');
        localStorage.removeItem('secondaryColor');
        
        // Réinitialiser la sélection
        document.querySelectorAll('.swatch').forEach(swatch => {
            swatch.classList.remove('active');
        });
    }

    // Ouvrir/fermer le panneau de customisation
    customizerToggle.addEventListener('click', () => {
        customizerPanel.classList.toggle('open');
    });

    customizerCloseBtn.addEventListener('click', () => {
        customizerPanel.classList.remove('open');
    });

    // Gestion des couleurs primaires
    if (primaryColorSwatches) {
        primaryColorSwatches.addEventListener('click', (e) => {
            if (e.target.classList.contains('swatch')) {
                const color = e.target.getAttribute('data-color');
                
                // Utiliser le gestionnaire global
                globalColorManager.applyPrimaryColor(color);

                // Mettre à jour la sélection
                document.querySelectorAll('#primary-color-swatches .swatch').forEach(swatch => {
                    swatch.classList.remove('active');
                });
                e.target.classList.add('active');

                // Déclencher l'événement
                document.dispatchEvent(new CustomEvent('themeColorChanged', {
                    detail: { type: 'primary', color: color }
                }));
            }
        });
    }

    // Gestion des couleurs secondaires
    if (secondaryColorSwatches) {
        secondaryColorSwatches.addEventListener('click', (e) => {
            if (e.target.classList.contains('swatch')) {
                const color = e.target.getAttribute('data-color');
                
                // Utiliser le gestionnaire global
                globalColorManager.applySecondaryColor(color);

                // Mettre à jour la sélection
                document.querySelectorAll('#secondary-color-swatches .swatch').forEach(swatch => {
                    swatch.classList.remove('active');
                });
                e.target.classList.add('active');

                // Déclencher l'événement
                document.dispatchEvent(new CustomEvent('themeColorChanged', {
                    detail: { 
                        type: 'secondary', 
                        color: color
                    }
                }));
            }
        });
    }

    // Réinitialiser les couleurs
    if (resetColorsBtn) {
        resetColorsBtn.addEventListener('click', resetColors);
    }

    // Charger les couleurs sauvegardées au démarrage
    function loadSavedColors() {
        const savedPrimaryColor = localStorage.getItem('primaryColor');
        const savedSecondaryColor = localStorage.getItem('secondaryColor');

        if (savedPrimaryColor) {
            // Activer le swatch correspondant
            document.querySelectorAll('#primary-color-swatches .swatch').forEach(swatch => {
                if (swatch.getAttribute('data-color') === savedPrimaryColor) {
                    swatch.classList.add('active');
                }
            });
        }

        if (savedSecondaryColor) {
            // Activer le swatch correspondant
            document.querySelectorAll('#secondary-color-swatches .swatch').forEach(swatch => {
                if (swatch.getAttribute('data-color') === savedSecondaryColor) {
                    swatch.classList.add('active');
                }
            });
        }
    }

    // Charger les sélections au démarrage
    loadSavedColors();
}

// --- INITIALISATION GLOBALE ---
document.addEventListener('DOMContentLoaded', function() {
    if (typeof feather !== 'undefined') {
        feather.replace();
    }
    
    // Initialiser les composants
    initSidebarToggle();
    initUserMenu();
    initTheme();
    initThemeCustomizer();
    
    // S'assurer que les couleurs sont appliquées après le chargement
    setTimeout(() => {
        globalColorManager.updateAllElements();
        updateStatsCards();
    }, 200);
});

// Écouter les changements de couleur
document.addEventListener('themeColorChanged', (e) => {
    if (e.detail.type === 'secondary') {
        setTimeout(() => {
            updateStatsCards();
            globalColorManager.updateSecondaryElements();
        }, 100);
    }
});