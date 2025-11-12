// static/js/table-manager.js
// static/js/table-manager.js - Version corrigée pour les clients

class TableManager {
    constructor(tableId, options = {}) {
        this.tableId = tableId;
        this.options = {
            rowsPerPage: 5,
            searchInputId: 'searchInput',
            sortable: true,
            filterable: true,
            pagination: true,
            ...options
        };
        
        this.currentPage = 1;
        this.filteredRows = [];
        this.sortState = { column: null, direction: 'asc' };
        
        this.init();
    }
    
    init() {
        this.table = document.getElementById(this.tableId);
        if (!this.table) {
            console.error(`Table with id '${this.tableId}' not found`);
            return;
        }
        
        this.rows = Array.from(this.table.querySelectorAll('tbody tr'));
        this.filteredRows = [...this.rows];
        
        console.log(`Initialized TableManager with ${this.rows.length} rows`);
        
        if (this.options.sortable) {
            this.initSorting();
        }
        
        if (this.options.filterable) {
            this.initFilters();
        }
        
        if (this.options.pagination) {
            this.initPagination();
        }
        
        this.updateDisplay();
    }
    
    initSorting() {
        const headers = this.table.querySelectorAll('thead th[data-sort]');
        
        headers.forEach(header => {
            header.style.cursor = 'pointer';
            header.addEventListener('click', (e) => {
                e.preventDefault();
                const column = header.getAttribute('data-sort');
                this.sortTable(column);
            });
        });
    }
    
    initFilters() {
        const searchInput = document.getElementById(this.options.searchInputId);
        if (searchInput) {
            searchInput.addEventListener('input', this.debounce(() => {
                this.filterTable();
            }, 300));
        }
        
        // Écouter les changements sur tous les selects de filtre
        document.querySelectorAll('.filter-select').forEach(select => {
            select.addEventListener('change', () => this.filterTable());
        });
    }
    
    initPagination() {
        const prevBtn = document.getElementById('prevPage');
        const nextBtn = document.getElementById('nextPage');
        
        if (prevBtn) {
            prevBtn.addEventListener('click', (e) => {
                e.preventDefault();
                this.previousPage();
            });
        }
        
        if (nextBtn) {
            nextBtn.addEventListener('click', (e) => {
                e.preventDefault();
                this.nextPage();
            });
        }
        
        const resetBtn = document.getElementById('resetFilters');
        if (resetBtn) {
            resetBtn.addEventListener('click', (e) => {
                e.preventDefault();
                this.resetFilters();
            });
        }
    }
    
    filterTable() {
        const searchTerm = document.getElementById(this.options.searchInputId)?.value.toLowerCase() || '';
        
        // Récupérer les valeurs des filtres spécifiques aux clients
        const deviceFilter = document.getElementById('deviceFilter')?.value || '';
        const countryFilter = document.getElementById('countryFilter')?.value || '';
        
        console.log(`Filtering - Search: "${searchTerm}", Device: "${deviceFilter}", Country: "${countryFilter}"`);
        
        this.filteredRows = this.rows.filter(row => {
            // Filtre de recherche - recherche dans tout le texte de la ligne
            const rowText = row.textContent.toLowerCase();
            const matchesSearch = !searchTerm || rowText.includes(searchTerm);
            
            // Filtres par attributs data spécifiques aux clients
            const rowDevice = row.getAttribute('data-device');
            const rowCountry = row.getAttribute('data-country');
            
            const matchesDevice = !deviceFilter || rowDevice === deviceFilter;
            const matchesCountry = !countryFilter || rowCountry === countryFilter;
            
            const shouldShow = matchesSearch && matchesDevice && matchesCountry;
            
            if (!shouldShow) {
                console.log(`Hiding row:`, {
                    rowText: rowText.substring(0, 50),
                    matchesSearch,
                    matchesDevice,
                    matchesCountry
                });
            }
            
            return shouldShow;
        });
        
        console.log(`Filter result: ${this.filteredRows.length} rows visible`);
        
        this.currentPage = 1;
        this.updateDisplay();
    }
    
    sortTable(column) {
        if (this.sortState.column === column) {
            this.sortState.direction = this.sortState.direction === 'asc' ? 'desc' : 'asc';
        } else {
            this.sortState.column = column;
            this.sortState.direction = 'asc';
        }
        
        console.log(`Sorting by ${column} (${this.sortState.direction})`);
        
        this.filteredRows.sort((a, b) => {
            const aValue = this.getCellValue(a, column);
            const bValue = this.getCellValue(b, column);
            
            // Gestion des valeurs vides
            if (aValue === '' && bValue !== '') return 1;
            if (bValue === '' && aValue !== '') return -1;
            if (aValue === '' && bValue === '') return 0;
            
            let comparison = 0;
            if (aValue < bValue) comparison = -1;
            if (aValue > bValue) comparison = 1;
            
            return this.sortState.direction === 'asc' ? comparison : -comparison;
        });
        
        this.updateSortUI(column);
        this.updateDisplay();
    }
    
    getCellValue(row, column) {
        const cellIndex = this.getColumnIndex(column);
        if (cellIndex === -1) {
            console.warn(`Column '${column}' not found`);
            return '';
        }
        
        const cell = row.cells[cellIndex];
        if (!cell) return '';
        
        // Pour les colonnes spécifiques aux clients
        if (column === 'name') {
            // Récupérer le nom du client
            const nameElement = cell.querySelector('strong');
            return nameElement ? nameElement.textContent.trim().toLowerCase() : cell.textContent.trim().toLowerCase();
        }
        
        if (column === 'device') {
            // Récupérer le nom des appareils
            const deviceNames = Array.from(cell.querySelectorAll('strong')).map(el => el.textContent.trim());
            return deviceNames.join(' ').toLowerCase();
        }
        
        // Pour les autres colonnes, on récupère le texte visible
        return cell.textContent.trim().toLowerCase();
    }
        
    getColumnIndex(column) {
        const headers = this.table.querySelectorAll('thead th');
        for (let i = 0; i < headers.length; i++) {
            if (headers[i].getAttribute('data-sort') === column) {
                return i;
            }
        }
        return -1;
    }
    
    updateSortUI(column) {
        // Reset all headers
        this.table.querySelectorAll('thead th').forEach(header => {
            header.classList.remove('sorted-asc', 'sorted-desc');
            const icon = header.querySelector('.sort-icon');
            if (icon) {
                icon.style.transform = 'rotate(0deg)';
                icon.style.opacity = '0.5';
            }
        });
        
        // Update current sorted header
        const currentHeader = this.table.querySelector(`th[data-sort="${column}"]`);
        if (currentHeader) {
            currentHeader.classList.add(`sorted-${this.sortState.direction}`);
            const icon = currentHeader.querySelector('.sort-icon');
            if (icon) {
                icon.style.transform = this.sortState.direction === 'asc' ? 'rotate(0deg)' : 'rotate(180deg)';
                icon.style.opacity = '1';
            }
        }
    }
    
    updateDisplay() {
        const totalRows = this.filteredRows.length;
        const totalPages = Math.ceil(totalRows / this.options.rowsPerPage);
        
        console.log(`Updating display: Page ${this.currentPage} of ${totalPages}, ${totalRows} rows`);
        
        // Hide all rows first
        this.rows.forEach(row => {
            row.style.display = 'none';
            row.classList.remove('visible');
        });
        
        // Show rows for current page
        const startIndex = (this.currentPage - 1) * this.options.rowsPerPage;
        const endIndex = startIndex + this.options.rowsPerPage;
        
        this.filteredRows.forEach((row, index) => {
            if (index >= startIndex && index < endIndex) {
                row.style.display = '';
                row.classList.add('visible');
            } else {
                row.style.display = 'none';
            }
        });
        
        this.updatePaginationUI(totalRows, totalPages);
        this.updateEmptyState(totalRows);
    }
    
    updatePaginationUI(totalRows, totalPages) {
        const prevBtn = document.getElementById('prevPage');
        const nextBtn = document.getElementById('nextPage');
        const currentPageSpan = document.getElementById('currentPage');
        const visibleCount = document.getElementById('visibleCount');
        
        if (currentPageSpan) {
            currentPageSpan.textContent = this.currentPage;
        }
        
        if (visibleCount) {
            visibleCount.textContent = totalRows;
        }
        
        if (prevBtn) {
            prevBtn.disabled = this.currentPage <= 1;
            prevBtn.style.opacity = this.currentPage <= 1 ? '0.5' : '1';
        }
        
        if (nextBtn) {
            nextBtn.disabled = this.currentPage >= totalPages || totalPages === 0;
            nextBtn.style.opacity = (this.currentPage >= totalPages || totalPages === 0) ? '0.5' : '1';
        }
        
        // Hide pagination if not needed
        const paginationContainer = document.querySelector('.pagination-container');
        if (paginationContainer) {
            paginationContainer.style.display = totalRows <= this.options.rowsPerPage ? 'none' : 'flex';
        }
    }
    
    updateEmptyState(totalRows) {
        const tableContainer = this.table.closest('.table-responsive-container');
        if (!tableContainer) return;
        
        const existingEmptyState = tableContainer.querySelector('.empty-state.filtered-empty');
        const hasData = this.rows.length > 0;
        
        if (totalRows === 0 && hasData) {
            if (!existingEmptyState) {
                this.showEmptyState();
            }
        } else if (existingEmptyState) {
            existingEmptyState.remove();
        }
    }
    
    showEmptyState() {
        const tableContainer = this.table.closest('.table-responsive-container');
        const tableWrapper = tableContainer.querySelector('.table-wrapper');
        
        const emptyState = document.createElement('div');
        emptyState.className = 'empty-state filtered-empty';
        emptyState.innerHTML = `
            <div class="empty-icon">
                <i data-feather="search"></i>
            </div>
            <h4>Aucun résultat trouvé</h4>
            <p>Aucun client ne correspond à vos critères de recherche.</p>
            <button class="btn btn-outline" id="resetFiltersBtn">
                <i data-feather="refresh-cw"></i>Réinitialiser les filtres
            </button>
        `;
        
        if (tableWrapper) {
            tableWrapper.insertAdjacentElement('afterend', emptyState);
        } else {
            tableContainer.appendChild(emptyState);
        }
        
        // Re-initialize Feather icons
        if (typeof feather !== 'undefined') {
            feather.replace();
        }
        
        document.getElementById('resetFiltersBtn').addEventListener('click', (e) => {
            e.preventDefault();
            this.resetFilters();
        });
    }
    
    resetFilters() {
        console.log('Resetting filters');
        
        // Reset search input
        const searchInput = document.getElementById(this.options.searchInputId);
        if (searchInput) {
            searchInput.value = '';
        }
        
        // Reset all filter selects
        document.querySelectorAll('.filter-select').forEach(select => {
            select.value = '';
        });
        
        this.currentPage = 1;
        this.sortState = { column: null, direction: 'asc' };
        this.filteredRows = [...this.rows];
        this.updateDisplay();
        
        // Reset sort UI
        this.updateSortUI(null);
        
        // Remove empty state if exists
        const emptyState = document.querySelector('.empty-state.filtered-empty');
        if (emptyState) {
            emptyState.remove();
        }
    }
    
    previousPage() {
        if (this.currentPage > 1) {
            this.currentPage--;
            this.updateDisplay();
        }
    }
    
    nextPage() {
        const totalPages = Math.ceil(this.filteredRows.length / this.options.rowsPerPage);
        if (this.currentPage < totalPages) {
            this.currentPage++;
            this.updateDisplay();
        }
    }
    
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }
}

// Fonction d'initialisation globale
function initializeTableManager(tableId, options = {}) {
    // Attendre que le DOM soit chargé
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', function() {
            initializeTableManagerNow(tableId, options);
        });
    } else {
        initializeTableManagerNow(tableId, options);
    }
}

function initializeTableManagerNow(tableId, options) {
    // Initialize Feather Icons
    if (typeof feather !== 'undefined') {
        feather.replace();
    }
    
    // Initialize table manager
    try {
        new TableManager(tableId, options);
        console.log(`TableManager initialized successfully for table: ${tableId}`);
    } catch (error) {
        console.error(`Error initializing TableManager for table ${tableId}:`, error);
    }
}

// Export pour utilisation globale
window.TableManager = TableManager;
window.initializeTableManager = initializeTableManager;