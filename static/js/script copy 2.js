// Correction pour les icônes Leaflet manquantes
if (typeof L !== 'undefined') {
    delete L.Icon.Default.prototype._getIconUrl;
    L.Icon.Default.mergeOptions({
        iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
        iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
        shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
    });
}

// --- TOGGLE DE LA SIDEBAR ---
function initSidebarToggle() {
    const menuToggle = document.getElementById('menu-toggle');
    const sidebar = document.getElementById('sidebar');
    
    if (!menuToggle || !sidebar) return;
    
    // Créer l'overlay s'il n'existe pas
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
    
    // Ajouter l'écouteur d'événements au bouton
    menuToggle.addEventListener('click', function(e) {
        e.stopPropagation();
        sidebar.classList.toggle('open');
        overlay.classList.toggle('active');
    });
    
    // Gérer le redimensionnement de la fenêtre
    window.addEventListener('resize', function() {
        const isMobile = window.matchMedia('(max-width: 992px)').matches;
        
        if (!isMobile) {
            // En mode desktop, fermer la sidebar et l'overlay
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
        
        // Fermer le dropdown en cliquant ailleurs
        document.addEventListener('click', function() {
            dropdownMenu.classList.remove('show');
        });
        
        // Empêcher la fermeture quand on clique dans le dropdown
        dropdownMenu.addEventListener('click', function(e) {
            e.stopPropagation();
        });
    }
}

// --- MISE À JOUR DE LA COULEUR DU TITRE ---
function updateTitleColor() {
    const titleElement = document.getElementById('page-title');
    if (titleElement) {
        // Récupérer la couleur du titre depuis les variables CSS
        const titleColor = getComputedStyle(document.documentElement).getPropertyValue('--title-color').trim();
        titleElement.style.color = titleColor;
    }
}

// --- GESTION DU THÈME ---
function initTheme() {
    const themeToggle = document.getElementById('theme-toggle');
    if (!themeToggle) return;

    const currentTheme = localStorage.getItem('theme') || 'light';
    document.body.setAttribute('data-theme', currentTheme);
    themeToggle.checked = currentTheme === 'dark';

    // Mettre à jour la couleur du titre
    updateTitleColor();

    themeToggle.addEventListener('change', (e) => {
        const theme = e.target.checked ? 'dark' : 'light';
        document.body.setAttribute('data-theme', theme);
        localStorage.setItem('theme', theme);
        // Mettre à jour la couleur du titre
        updateTitleColor();

        // Mettre à jour les cartes avec le nouveau thème
        if (typeof updateMapStylesOnThemeChange === 'function') {
            setTimeout(updateMapStylesOnThemeChange, 100);
        }
    });
}

// --- THEME CUSTOMIZER ---
// --- THEME CUSTOMIZER ---
function initThemeCustomizer() {
    const customizerToggle = document.getElementById('theme-customizer-toggle');
    const customizerPanel = document.getElementById('theme-customizer-panel');
    const customizerCloseBtn = document.getElementById('customizer-close-btn');
    const resetColorsBtn = document.getElementById('reset-colors-btn');
    const primaryColorSwatches = document.getElementById('primary-color-swatches');
    const secondaryColorSwatches = document.getElementById('secondary-color-swatches');

    if (!customizerToggle || !customizerPanel) {
        console.log('Theme customizer elements not found');
        return;
    }

    console.log('Initialisation du customiseur de thème');

    // Fonction utilitaire pour convertir hex en RGB
    function hexToRgb(hex) {
        // Supprimer le # s'il existe
        hex = hex.replace('#', '');
        
        // Convertir en RGB
        const r = parseInt(hex.substring(0, 2), 16);
        const g = parseInt(hex.substring(2, 4), 16);
        const b = parseInt(hex.substring(4, 6), 16);
        
        return { r, g, b };
    }

    // Fonction pour appliquer la couleur secondaire
    function applySecondaryColor(color) {
        console.log('🔄 Application de la couleur secondaire:', color);
        
        // Mettre à jour les variables CSS
        document.documentElement.style.setProperty('--secondary-color', color);
        document.documentElement.style.setProperty('--turquoise', color);
        
        // Calculer et mettre à jour la version RGB
        const rgb = hexToRgb(color);
        if (rgb) {
            const rgbString = `${rgb.r}, ${rgb.g}, ${rgb.b}`;
            document.documentElement.style.setProperty('--secondary-color-rgb', rgbString);
            console.log('✅ RGB appliqué:', rgbString);
        }
        
        localStorage.setItem('secondaryColor', color);
        
        // Forcer une mise à jour visuelle
        document.body.style.display = 'none';
        document.body.offsetHeight; // Trigger reflow
        document.body.style.display = '';
        
        console.log('✅ Couleur secondaire appliquée avec succès');
    }

    // Fonction pour appliquer la couleur primaire
    function applyPrimaryColor(color) {
        console.log('🔄 Application de la couleur primaire:', color);
        document.documentElement.style.setProperty('--blue-dark', color);
        document.documentElement.style.setProperty('--title-color', color);
        localStorage.setItem('primaryColor', color);
        updateTitleColor();
    }

    // Fonction pour réinitialiser les couleurs
    function resetColors() {
        console.log('🔄 Réinitialisation des couleurs');
        
        // Réinitialiser les couleurs primaires
        document.documentElement.style.removeProperty('--blue-dark');
        
        // Réinitialiser les couleurs secondaires
        document.documentElement.style.removeProperty('--turquoise');
        document.documentElement.style.removeProperty('--secondary-color');
        document.documentElement.style.removeProperty('--secondary-color-rgb');
        
        // Appliquer les valeurs par défaut
        const defaultPrimary = '#2D6EEF';
        const defaultSecondary = '#a53860';
        
        applyPrimaryColor(defaultPrimary);
        applySecondaryColor(defaultSecondary);
        
        localStorage.removeItem('primaryColor');
        localStorage.removeItem('secondaryColor');
        
        // Réinitialiser la sélection
        document.querySelectorAll('.swatch').forEach(swatch => {
            swatch.classList.remove('active');
        });

        console.log('✅ Couleurs réinitialisées');
    }

    // Ouvrir/fermer le panneau de customisation
    customizerToggle.addEventListener('click', () => {
        customizerPanel.classList.toggle('open');
        console.log('🎨 Panneau customiseur:', customizerPanel.classList.contains('open') ? 'ouvert' : 'fermé');
    });

    customizerCloseBtn.addEventListener('click', () => {
        customizerPanel.classList.remove('open');
    });

    // Gestion des couleurs primaires
    if (primaryColorSwatches) {
        primaryColorSwatches.addEventListener('click', (e) => {
            if (e.target.classList.contains('swatch')) {
                const color = e.target.getAttribute('data-color');
                console.log('🎨 Couleur primaire sélectionnée:', color);
                
                applyPrimaryColor(color);

                // Mettre à jour la sélection
                document.querySelectorAll('#primary-color-swatches .swatch').forEach(swatch => {
                    swatch.classList.remove('active');
                });
                e.target.classList.add('active');

                document.dispatchEvent(new CustomEvent('themeColorChanged', {
                    detail: { type: 'primary', color: color }
                }));
            }
        });
    }

    // Gestion des couleurs secondaires - C'EST ICI LE PROBLÈME PRINCIPAL
    if (secondaryColorSwatches) {
        secondaryColorSwatches.addEventListener('click', (e) => {
            if (e.target.classList.contains('swatch')) {
                const color = e.target.getAttribute('data-color');
                console.log('🎨 Couleur secondaire sélectionnée:', color);
                
                applySecondaryColor(color);

                // Mettre à jour la sélection
                document.querySelectorAll('#secondary-color-swatches .swatch').forEach(swatch => {
                    swatch.classList.remove('active');
                });
                e.target.classList.add('active');

                // Déclencher l'événement de changement
                document.dispatchEvent(new CustomEvent('themeColorChanged', {
                    detail: { 
                        type: 'secondary', 
                        color: color,
                        timestamp: new Date().toISOString()
                    }
                }));

                console.log('✅ Événement themeColorChanged déclenché');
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

        console.log('📥 Chargement des couleurs sauvegardées:', {
            primary: savedPrimaryColor,
            secondary: savedSecondaryColor
        });

        if (savedPrimaryColor) {
            applyPrimaryColor(savedPrimaryColor);
            
            // Activer le swatch correspondant
            document.querySelectorAll('#primary-color-swatches .swatch').forEach(swatch => {
                if (swatch.getAttribute('data-color') === savedPrimaryColor) {
                    swatch.classList.add('active');
                }
            });
        }

        if (savedSecondaryColor) {
            console.log('📥 Chargement de la couleur secondaire sauvegardée:', savedSecondaryColor);
            applySecondaryColor(savedSecondaryColor);
            
            // Activer le swatch correspondant
            document.querySelectorAll('#secondary-color-swatches .swatch').forEach(swatch => {
                if (swatch.getAttribute('data-color') === savedSecondaryColor) {
                    swatch.classList.add('active');
                }
            });
        } else {
            // Appliquer la couleur par défaut si aucune sauvegardée
            console.log('⚙️ Application de la couleur secondaire par défaut');
            applySecondaryColor('#a53860');
        }
    }

    // Charger les couleurs au démarrage
    loadSavedColors();
}

// Fonction de débogage pour vérifier l'état de la carte
// Fonction de débogage pour vérifier l'état de la carte
function debugMap() {
    console.log("=== DÉBOGAGE CARTE ===");
    console.log("Thème actuel:", document.body.getAttribute('data-theme'));
    
    // Vérifier si la fonction getTileLayerUrl existe avant de l'appeler
    if (typeof getTileLayerUrl === 'function') {
        console.log("URL des tuiles:", getTileLayerUrl());
    } else {
        console.log("getTileLayerUrl: non définie (c'est normal si pas sur une page de carte)");
    }
    
    if (typeof mainMapInstance !== 'undefined' && mainMapInstance) {
        console.log("Carte principale:", mainMapInstance);
        console.log("Zoom:", mainMapInstance.getZoom());
        console.log("Centre:", mainMapInstance.getCenter());
    } else {
        console.log("Carte principale: non initialisée (normal si pas sur une page de carte)");
    }
    
    if (typeof miniMapInstance !== 'undefined' && miniMapInstance) {
        console.log("Mini carte:", miniMapInstance);
    } else {
        console.log("Mini carte: non initialisée (normal si pas sur une page de carte)");
    }
}

// Initialisation globale au chargement du document
document.addEventListener('DOMContentLoaded', function() {
    if (typeof feather !== 'undefined') {
        feather.replace();
    }
    
    // Initialiser le toggle de la sidebar
    initSidebarToggle();
    
    // Initialiser le menu utilisateur
    initUserMenu();

    // Initialiser le thème
    initTheme();
    initThemeCustomizer();
    
    // Mettre à jour la couleur du titre après le chargement
    setTimeout(updateTitleColor, 100);
});

// Exécuter le débogage après le chargement
setTimeout(debugMap, 1000);

// Ajouter un bouton de débogage en développement
if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
    const debugBtn = document.createElement('button');
    debugBtn.textContent = 'Debug Map';
    debugBtn.style.position = 'fixed';
    debugBtn.style.bottom = '100px';
    debugBtn.style.right = '20px';
    debugBtn.style.zIndex = '10000';
    debugBtn.addEventListener('click', debugMap);
    document.body.appendChild(debugBtn);
}

