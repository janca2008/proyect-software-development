// Menú hamburguesa (móvil) y botón para cerrar notificaciones de Bulma
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.navbar-burger').forEach(burger => {
    burger.addEventListener('click', () => {
      const menu = document.getElementById(burger.dataset.target);
      const open = burger.classList.toggle('is-active');
      if (menu) menu.classList.toggle('is-active', open);
      burger.setAttribute('aria-expanded', open);
    });
  });

  document.querySelectorAll('.notification .delete').forEach(btn => {
    btn.addEventListener('click', () => btn.parentNode.remove());
  });

  // Quita ?ok=... de la URL para que el mensaje no reaparezca al recargar
  const url = new URL(window.location);
  if (url.searchParams.has('ok')) {
    url.searchParams.delete('ok');
    window.history.replaceState(null, '', url);
  }
});
