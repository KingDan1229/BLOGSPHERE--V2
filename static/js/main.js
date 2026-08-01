/* ====================================================================
   main.js
   Shared site-wide UI behavior: the hamburger menu toggle and the
   profile avatar dropdown. Runs on every page (included from
   base.html) so this logic no longer needs to be duplicated per page.

   NOTE: the logged-in user's identity now comes from the server
   (Flask session, rendered directly into the template), not from
   localStorage as in the original prototype - localStorage could be
   edited by anyone in devtools to fake a login.
   ==================================================================== */

document.addEventListener('DOMContentLoaded', function () {

    // ---------------------------------------------------------------
    // Hamburger menu toggle
    // ---------------------------------------------------------------
    const menuToggle = document.getElementById('menuToggle');
    const mainNav = document.getElementById('mainNav');

    if (menuToggle && mainNav) {
        menuToggle.addEventListener('click', function (e) {
            e.stopPropagation();
            const isOpen = mainNav.classList.toggle('open');
            menuToggle.classList.toggle('open', isOpen);
            menuToggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
        });

        document.addEventListener('click', function (e) {
            if (!mainNav.contains(e.target) && !menuToggle.contains(e.target)) {
                mainNav.classList.remove('open');
                menuToggle.classList.remove('open');
                menuToggle.setAttribute('aria-expanded', 'false');
            }
        });
    }

    // ---------------------------------------------------------------
    // Profile avatar dropdown
    // ---------------------------------------------------------------
    const profileWrap = document.getElementById('profileWrap');
    const profileAvatar = document.getElementById('profileAvatar');
    const profileDropdown = document.getElementById('profileDropdown');

    if (profileAvatar && profileDropdown) {
        profileAvatar.addEventListener('click', function (e) {
            e.preventDefault();
            e.stopPropagation();
            profileDropdown.classList.toggle('open');
        });

        document.addEventListener('click', function (e) {
            if (profileWrap && !profileWrap.contains(e.target)) {
                profileDropdown.classList.remove('open');
            }
        });
    }
});
