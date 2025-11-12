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
function initThemeCustomizer() {
    const customizerToggle = document.getElementById('theme-customizer-toggle');
    const customizerPanel = document.getElementById('theme-customizer-panel');
    const customizerCloseBtn = document.getElementById('customizer-close-btn');
    const resetColorsBtn = document.getElementById('reset-colors-btn');
    const primaryColorSwatches = document.getElementById('primary-color-swatches');
    const secondaryColorSwatches = document.getElementById('secondary-color-swatches');

    if (!customizerToggle || !customizerPanel) return;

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
                document.documentElement.style.setProperty('--blue-dark', color);
                document.documentElement.style.setProperty('--title-color', color); // Mettre à jour la couleur du titre
                localStorage.setItem('primaryColor', color);
                
                // Mettre à jour la couleur du titre
                updateTitleColor();

                // Mettre à jour la sélection
                document.querySelectorAll('#primary-color-swatches .swatch').forEach(swatch => {
                    swatch.classList.remove('active');
                });
                e.target.classList.add('active');
            }
        });
    }

    // Gestion des couleurs secondaires
    if (secondaryColorSwatches) {
        secondaryColorSwatches.addEventListener('click', (e) => {
            if (e.target.classList.contains('swatch')) {
                const color = e.target.getAttribute('data-color');
                document.documentElement.style.setProperty('--turquoise', color);
                localStorage.setItem('secondaryColor', color);
                
                // Mettre à jour la couleur du titre
                updateTitleColor();

                // Mettre à jour la sélection
                document.querySelectorAll('#secondary-color-swatches .swatch').forEach(swatch => {
                    swatch.classList.remove('active');
                });
                e.target.classList.add('active');
            }
        });
    }

    // Réinitialiser les couleurs
    if (resetColorsBtn) {
        resetColorsBtn.addEventListener('click', () => {
            document.documentElement.style.removeProperty('--blue-dark');
            document.documentElement.style.removeProperty('--turquoise');
            
            // Réinitialiser la couleur du titre selon le thème actuel
            const currentTheme = document.body.getAttribute('data-theme') || 'light';
            if (currentTheme === 'dark') {
                document.documentElement.style.setProperty('--title-color', '#ffffff');
            } else {
                document.documentElement.style.setProperty('--title-color', '#03045e'); // Valeur par défaut
            }
            
            localStorage.removeItem('primaryColor');
            localStorage.removeItem('secondaryColor');
            
            // Mettre à jour la couleur du titre
            updateTitleColor();

            // Réinitialiser la sélection
            document.querySelectorAll('.swatch').forEach(swatch => {
                swatch.classList.remove('active');
            });
        });
    }

    // Charger les couleurs sauvegardées
    const savedPrimaryColor = localStorage.getItem('primaryColor');
    const savedSecondaryColor = localStorage.getItem('secondaryColor');

    if (savedPrimaryColor) {
        document.documentElement.style.setProperty('--blue-dark', savedPrimaryColor);
        document.documentElement.style.setProperty('--title-color', savedPrimaryColor); // Appliquer au titre
        
        // Mettre à jour la couleur du titre
        updateTitleColor();
        // Activer le swatch correspondant
        document.querySelectorAll('#primary-color-swatches .swatch').forEach(swatch => {
            if (swatch.getAttribute('data-color') === savedPrimaryColor) {
                swatch.classList.add('active');
            }
        });
    }

    if (savedSecondaryColor) {
        document.documentElement.style.setProperty('--turquoise', savedSecondaryColor);

        // Mettre à jour la couleur du titre
        updateTitleColor();
        // Activer le swatch correspondant
        document.querySelectorAll('#secondary-color-swatches .swatch').forEach(swatch => {
            if (swatch.getAttribute('data-color') === savedSecondaryColor) {
                swatch.classList.add('active');
            }
        });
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


// Fonction de débogage pour vérifier l'état de la carte
function debugMap() {
    console.log("=== DÉBOGAGE CARTE ===");
    console.log("Thème actuel:", document.body.getAttribute('data-theme'));
    console.log("URL des tuiles:", getTileLayerUrl());
    
    if (mainMapInstance) {
        console.log("Carte principale:", mainMapInstance);
        console.log("Zoom:", mainMapInstance.getZoom());
        console.log("Centre:", mainMapInstance.getCenter());
        console.log("Couches:", mainMapInstance._layers);
    } else {
        console.log("Carte principale: non initialisée");
    }
    
    if (miniMapInstance) {
        console.log("Mini carte:", miniMapInstance);
    } else {
        console.log("Mini carte: non initialisée");
    }
}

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

