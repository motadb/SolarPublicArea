/**
 * Sidebar.js - Gerenciar painel lateral
 * 
 * Este arquivo é principalmente para setup inicial.
 * A lógica principal está em map.js que atualiza dinamicamente.
 */

document.addEventListener('DOMContentLoaded', () => {
    // Setup inicial do painel
    initSidebar();
});

/**
 * Inicializar painel lateral
 */
function initSidebar() {
    // Verificar se o painel tem scroll e mostrar indicador se necessário
    const buildingsList = document.getElementById('buildings-list');
    
    if (buildingsList) {
        buildingsList.addEventListener('scroll', handleSidebarScroll);
    }
    
    console.log('✅ Sidebar inicializado');
}

/**
 * Gerenciar scroll do painel
 */
function handleSidebarScroll(event) {
    const element = event.target;
    
    // Você pode adicionar indicadores de scroll aqui se necessário
    // Por exemplo, mostrar/esconder sombras de topo/fundo
    
    if (element.scrollTop > 0) {
        // Há conteúdo acima
    }
}

/**
 * Funções auxiliares que podem ser chamadas de outros scripts
 */

/**
 * Scroll para um edifício específico na lista
 */
function scrollToBuildingInList(buildingId) {
    const item = document.querySelector(`[data-id="${buildingId}"]`);
    
    if (item) {
        item.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        
        // Adicionar um flash visual
        item.classList.add('flash');
        setTimeout(() => item.classList.remove('flash'), 1000);
    }
}

/**
 * Mostrar/esconder painel em modo mobile
 */
function toggleSidebarMobile() {
    const sidebar = document.querySelector('.sidebar');
    
    if (window.innerWidth < 768) {
        sidebar.classList.toggle('mobile-expanded');
    }
}

// Export para uso global
window.scrollToBuildingInList = scrollToBuildingInList;
window.toggleSidebarMobile = toggleSidebarMobile;
